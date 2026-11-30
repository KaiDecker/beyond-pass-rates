# Third-party materials

| Material | Release treatment |
| --- | --- |
| Historical 137-rule SlopCodeBench bundle | The byte-identical YAML from commit `21dd1f58f408cd89b7acccdf5db969905aece51b` is included. The upstream MIT notice accompanies it. |
| scb-check 0.1.3 and its 197 rules | Installed from PyPI as an Apache-2.0 dependency. The release records hashes of the installed rule files. |
| AST-Grep, Gradio and other dependencies | Installed separately, under their upstream licenses. The source ZIP has no vendored dependency binaries. |
| SlopCodeBench paper and benchmark corpus | The paper, official tests, fixtures and task text are linked to their sources. Published test identifiers contain a function name and a fingerprint in place of raw parameter text. |
| Human and third-party agent snapshots | Source is accessed from upstream repositories at fixed revisions where available. The release contains measurements and provenance. These archives contain many independent licenses. The recovered Slopstop repository has no GitHub-detected license. |
| Third-party published scores, counterfactual changes and run logs | The release contains derived statistics, outcome labels and digests. Third-party scoring files, patch bodies and full logs stay with their original custodians where the rights or review status are unresolved. |
| Agent events | The released l2m stream preserves all event positions with a fixed metadata schema. Free-text messages, commands, outputs, errors, paths and embedded code are removed. |

The root MIT license applies to this project's first-party materials. Upstream terms remain attached to upstream material. [Historical rule license](metric_rules/UPSTREAM_LICENSE.txt) · [Historical rule source](https://github.com/SprocketLab/slop-code-bench/blob/21dd1f58f408cd89b7acccdf5db969905aece51b/configs/slop_rules.yaml) · [scb-check](https://github.com/gabeorlanski/scb-check) · [Benchmark corpus](https://github.com/gabeorlanski/scb-problems)
