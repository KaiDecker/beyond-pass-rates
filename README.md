---
title: Beyond Pass Rates
emoji: 📊
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 6.32.0
python_version: "3.13"
app_file: app.py
---

# Beyond Pass Rates

**Reproducible, root-cause-aware coding agent evaluation**

Beyond Pass Rates compares two scoring rule sets on the same Python source and lets researchers review the evidence behind the SlopCodeBench Table 2 audit. The reported verdict is **Inconclusive**. See the [research report](REPORT.md) for the study design, results, and limits.

The official paper is [SlopCodeBench: Benchmarking How Coding Agents Degrade Over Long-Horizon Iterative Tasks](https://arxiv.org/abs/2603.24755v2), arXiv 2603.24755 v2. The claim audited here is Table 2, page 8.

## Table 2 results · Inconclusive

| Metric | Paper human | Audit human (473 substitutes) | Paper agent | Audit agent (423 rescored) |
| --- | ---: | ---: | ---: | ---: |
| Verbosity | 0.190 ± 0.110 | 0.254 ± 0.122 | 0.440 ± 0.180 | 0.436 ± 0.195 |
| Structural erosion | 0.340 ± 0.220 | 0.428 ± 0.222 | 0.680 ± 0.200 | 0.660 ± 0.211 |

The human cohort is a substitute panel. The rescore covers 423 recovered agent snapshots, with two inputs that could not be scored. The original paper sample lists and scoring configuration could not be recovered, so this is not a full exact reproduction. The 646 published scores are summarized separately and may overlap with resampled agent sources. The verdict remains **Inconclusive**.

- **Metric reliability.** Run 137 and 197 AST-Grep rules through the same scoring engine and inspect the difference in counted lines.
- **Failure attribution.** Browse 1,345 test outcomes and 120 patch comparisons. Root-cause labels come from manually verified source interventions on one trajectory.
- **Reproducible evidence.** Recompute the published audit summaries from 896 per-sample scores and trace the results to fixed input hashes.

## Why I chose this concept

I chose verbosity because it is the part of AI code quality that gets excused most easily: "it is longer, but it works." Length alone is not a defect, since readability, naming and dead branches matter more than line count. What confused me was quantification - what counts as verbose, and where does defensive coding become bloat? I opened the Explainer myself and clicked through the rule switch, the interaction matrix and the side-by-side patches, which taught me that a line count is hard to interpret unless you know which structural rule produced the score. I want readers to leave able to separate functional correctness from code quality.

[Interactive Research Explainer](https://huggingface.co/spaces/KaiDecker/slopcodebench-reproduction)

## Run locally

From this directory, create and activate a Python 3.13 environment, then run:

```sh
python -m pip install -r requirements.txt
python verify_release.py
python app.py
```

## Audit your own code

Paste a short snippet in **Score Python** or pass a file or directory to the command line. The scorer reads Python as text and syntax trees. Both CLI runs use the same staged source bytes. The CLI skips the scorer's default excluded directories and records which inputs it could score.

```sh
python metric_audit.py example.py -o example-audit.json
python metric_audit.py /path/to/python-project -o repository-audit.json
```

The JSON contains per-bundle scores, per-file input hashes, rule hashes, rule-hit counts, hit locations unique to a bundle, and the physical source lines counted by each bundle. File line numbers are one-based. AST-Grep columns follow its zero-based convention. Several rules can flag the same line, and clones or wrapper findings can keep a line in the score after a rule stops flagging it.

## Reproduce the evidence

Run `python replay_scores.py` to recompute the overall and star-tier means, sample standard deviations, and Agent/Human ratios. The published 646-score cohort has separate source-level summaries. [Reproduction instructions](REPRODUCE.md) · [Provenance](provenance.json)

The release includes a redacted Codex event stream, result tables, and test identifiers with parameter values replaced by stable fingerprints. See [third-party notices](THIRD_PARTY.md) for the scope of the release and [security](SECURITY.md) for the web scorer's limits.
