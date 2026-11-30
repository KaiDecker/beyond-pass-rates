"""Compare two pinned AST-Grep bundles with the same scb-check engine."""

import argparse
from collections import Counter
from contextlib import redirect_stderr
from dataclasses import asdict
import hashlib
from importlib import metadata, resources as package_resources
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch


RULES = Path(__file__).with_name("metric_rules")
LEGACY_SHA256 = "20ae375c74d47bc31b3c170da5cc68e6fa2e84d29d39b4139d2faf91c5110599"
MAX_SNIPPET_BYTES = 64 * 1024
MAX_SNIPPET_LINES = 1200


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compare(root):
    """Statically score a local Python file or tree and return a JSON-ready report."""
    from scb_check import pipeline, resources
    from scb_check.config import Config
    from scb_check.logging import configure_logging
    from scb_check.reporting.score import compute_report
    from scb_check.walker import walk_python_files
    import yaml

    versions = {name: metadata.version(name) for name in ("scb-check", "ast-grep-cli")}
    if versions != {"scb-check": "0.1.3", "ast-grep-cli": "0.42.1"}:
        raise ValueError("Install the pinned dependencies in requirements.txt.")
    (sg, ast_grep) = (shutil.which(command) for command in ("sg", "ast-grep"))
    if not sg or not ast_grep or Path(sg).parent != Path(ast_grep).parent:
        raise ValueError("Activate the environment containing the pinned AST-Grep executables.")
    exact_version = subprocess.check_output([ast_grep, "--version"], text=True, timeout=5).strip()
    if exact_version != "ast-grep 0.42.1":
        raise ValueError(f"Unexpected AST-Grep executable version: {exact_version}")

    installed = package_resources.files("scb_check.resources").joinpath("slop_rules")
    current = {file.name: file.read_bytes() for file in installed.iterdir() if file.name.endswith(".yaml")}
    expected = dict(
        (name, sha) for sha, name in
        (line.split() for line in (RULES / "current.sha256").read_text(encoding="ascii").splitlines())
    )
    legacy = {"legacy.yaml": (RULES / "legacy.yaml").read_bytes()}
    if {name: digest(data) for name, data in current.items()} != expected:
        raise ValueError("The installed 197-rule bundle does not match its audit hashes.")
    if digest(legacy["legacy.yaml"]) != LEGACY_SHA256:
        raise ValueError("The historical 137-rule bundle failed its SHA-256 check.")

    root = Path(root).resolve(strict=True)
    base = root.parent if root.is_file() else root
    candidates = tuple(sorted(walk_python_files(root, Config(base_dir=base, exclude=[]))))
    manifest = {}
    with TemporaryDirectory(prefix="bpr-audit-") as folder:
        staging = Path(folder)
        for source in candidates:
            if not source.is_file():
                continue
            name = source.relative_to(base).as_posix()
            content = source.read_bytes()
            target = staging / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            manifest[name] = digest(content)
        if not manifest:
            raise ValueError("Choose a Python file or a directory with regular .py files.")
        runs = {}
        for label, bundle in (("current", current), ("legacy", legacy)):
            texts = [(name, data.decode("utf-8")) for name, data in sorted(bundle.items())]
            rule_ids = {rule["id"] for _, content in texts for rule in yaml.safe_load_all(content) if rule}
            captured = io.StringIO()
            with redirect_stderr(captured), patch.object(resources, "rule_texts", lambda: iter(texts)):
                configure_logging(0)
                flags = pipeline.analyze(staging, Config(base_dir=staging, exclude=[]), include_all=True).flags
            log = captured.getvalue()
            if any(message in log for message in ("failed to execute ast-grep", "ast-grep returned non-zero",
                                                   "ast-grep binary not found", "failed to parse ast-grep output")):
                raise ValueError("AST-Grep failed. Inspect the installed scorer and rule bundle.")
            report = asdict(compute_report(flags))
            if not report["total_loc"]:
                raise ValueError("The input has no measurable Python source lines.")
            relative = lambda path: path.relative_to(staging).as_posix()
            covered = {
                (relative(entry.file), number)
                for group in (flags.ast_sloc_lines_by_file, flags.clone_sloc_lines_by_file,
                              flags.trivial_wrapper_sloc_lines_by_file)
                for entry in group for number in entry.lines
            }
            if len(covered) != report["verbosity_flagged_loc"]:
                raise RuntimeError("The line union disagrees with scb-check.")
            hits = Counter((hit.rule_id, relative(hit.file), hit.line, hit.end_line, hit.col, hit.end_col)
                           for hit in flags.ast_grep_hits)
            runs[label] = {
                "rule_count": len(rule_ids),
                "rule_sha256": {name: digest(data) for name, data in sorted(bundle.items())},
                "score": report,
                "scored_files": sorted(relative(path) for path, _ in flags.total_loc_by_file),
                "counted_lines": sorted(covered),
                "hits": hits,
            }
    current_run, legacy_run = runs["current"], runs["legacy"]
    for key in ("erosion", "total_loc", "files_scanned", "clone_loc", "trivial_wrapper_loc"):
        if current_run["score"][key] != legacy_run["score"][key]:
            raise RuntimeError(f"Expected identical {key} across rule sets.")
    current_hits, legacy_hits = (run.pop("hits") for run in (current_run, legacy_run))
    line_diff = {}
    hit_diff = {}
    hit_totals = {}
    for label, own, other, hits, other_hits in (
        ("current", current_run, legacy_run, current_hits, legacy_hits),
        ("legacy", legacy_run, current_run, legacy_hits, current_hits),
    ):
        counted = set(other["counted_lines"])
        line_diff[label] = [line for line in own["counted_lines"] if line not in counted]
        hit_diff[label] = [[*location, count] for location, count in sorted((hits - other_hits).items())]
        totals = Counter()
        for (rule, *_), count in hits.items():
            totals[rule] += count
        hit_totals[label] = dict(sorted(totals.items()))
    return {
        "schema_version": 1,
        "engine": versions,
        "python": sys.version.split()[0],
        "configuration": {"include_all": True, "additional_excludes": [], "additional_rules": []},
        "input_sha256": manifest,
        "bundles": runs,
        "rule_hit_counts": hit_totals,
        "rule_hits_only_in": hit_diff,
        "counted_lines_only_in": line_diff,
    }


def run_snippet(source):
    """Send one bounded Python snippet to the static scorer in a separate process."""
    payload = source.encode("utf-8")
    if not payload.strip():
        raise ValueError("Enter Python source to score.")
    if len(payload) > MAX_SNIPPET_BYTES or len(source.splitlines()) > MAX_SNIPPET_LINES:
        raise ValueError("Enter at most 64 KiB and 1,200 lines of Python.")
    with TemporaryDirectory(prefix="bpr-snippet-") as folder:
        target = Path(folder) / "snippet.py"
        target.write_bytes(payload)
        inherited = ("PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "LANG", "LC_ALL")
        environment = {key: os.environ[key] for key in inherited if key in os.environ}
        environment.update(RAYON_NUM_THREADS="2", NO_COLOR="1")
        process = subprocess.Popen(
            [sys.executable, "-I", "-X", "utf8", str(Path(__file__).resolve()), "--snippet", str(target)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
            env=environment, start_new_session=os.name == "posix",
        )
        with process:
            try:
                stdout, stderr = process.communicate(timeout=20)
            except subprocess.TimeoutExpired:
                if os.name == "posix":
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                else:
                    process.kill()
                raise
    if process.returncode:
        message = stderr.strip()
        if message == "The input has no measurable Python source lines.":
            raise ValueError(message)
        raise ValueError("The static scorer could not finish this input.")
    return json.loads(stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="A local Python file or source directory")
    parser.add_argument("-o", "--output", type=Path, help="Save the JSON report to a new file")
    parser.add_argument("--snippet", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if args.snippet and sys.platform == "linux":
            import resource
            for kind, limit in ((resource.RLIMIT_CPU, 15), (resource.RLIMIT_AS, 1024**3),
                                (resource.RLIMIT_FSIZE, 16 * 1024**2), (resource.RLIMIT_CORE, 0)):
                resource.setrlimit(kind, (limit, limit))
        scripts = Path(sys.executable).parent
        os.environ["PATH"] = str(scripts) + os.pathsep + os.environ.get("PATH", os.defpath)
        os.environ.pop("SCB_CHECK_EXTRA_SLOP_RULES", None)
        report = json.dumps(compare(args.source), indent=2) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as destination:
                destination.write(report)
        else:
            print(report, end="")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
