# Beyond Pass Rates

## SlopCodeBench Table 2 reproduction audit

**Verdict: Inconclusive.** Agent code scored higher than the substitute human panel on both metrics. The observed differences were smaller than the paper reports. The paper’s original repository and checkpoint lists and the scoring configuration used for Table 2 remain unavailable.

| Metric | Paper Human | Paper Agent | Audit Human | Audit Agent | Audit Agent/Human |
| --- | ---: | ---: | ---: | ---: | ---: |
| Verbosity | 0.190 ± 0.110 | 0.440 ± 0.180 | 0.254 ± 0.122 | 0.436 ± 0.195 | 1.71× |
| Structural erosion | 0.340 ± 0.220 | 0.680 ± 0.200 | 0.428 ± 0.222 | 0.660 ± 0.211 | 1.54× |

Values are means and sample standard deviations. The paper reports 473 human repositories and 2,869 agent checkpoints. The audit includes 473 substitute human repositories drawn from the same four star tiers and 423 successfully rescored agent source snapshots from 100 trajectories. Two other recovered snapshots failed scoring. Equal weighting by trajectory gave ratios of 1.63× and 1.51×. A separate set of 646 published scores has incomplete provenance and possible overlap with the rescored snapshots. It has its own descriptive statistics in the evidence download. [Paper v2](https://arxiv.org/abs/2603.24755v2) · [Official claim](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/papers/raw/main/site/p/2603.24755.json)

## Scoring-rule sensitivity

We reran 12 human repositories and 13 agent snapshots with the same source, engine, and settings. With the 197 bundled rules from the competition-pinned engine, the agent-to-human verbosity ratio was **1.61×**. Changing only the AST-Grep rules to the historical 137-rule set lowered it to **1.12×**. Structural erosion was identical across the 25 pairs. These are estimates for the paired subset. The paper’s author confirmed that v2’s rule-count description should have said 214. The rule bundle actually used for the paper’s table remains unresolved. [Author clarification](https://github.com/SprocketLab/slop-code-bench/issues/19#issuecomment-5107213753)

## Checkpoint failures and patch interactions

In one GPT-6.2-Sol trajectory on the LaTeX-to-Markdown task, 50 tests initially failed and continued to fail through checkpoint 5. Minimal source interventions attributed these by primary mechanism to a removed leading newline (43), extra layout-boundary newlines (3), skipped nested commands (2), and extra newlines in empty Docusaurus blocks (2). Across the eight patch combinations tested, two newline patches each introduced the same four Suite 3 regressions on their own. The combination eliminated all four. The three-patch intervention recovered all 43 originally failing Suite 3 cases at each of checkpoints 3–5. The original scores and counterfactual outcomes are available as distinct data in the Space.

Three Markdown renderers agreed that 39 of the 43 failing Suite 3 output pairs produced identical HTML under their respective configurations. The exact text checks and the rendered outputs measure different properties of the task. These observations describe one trajectory and a fixed group of cases.

## Materials and run paths

The Space exposes the star-tier table, paired rule changes, the frozen test matrix, the case-level failure and patch results, and standalone live static scoring. Its [evidence export](evidence.json) records input hashes. See the [run instructions](README.md) for local verification and scoring. The original data collection and source rescoring use the separate environment documented in the research checkout.
