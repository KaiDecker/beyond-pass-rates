"""Recompute the public Table 2 audit statistics from the released score rows."""

import json
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent
METRICS = ("verbosity", "erosion")


def summarize(rows):
    result = {"n": len(rows)}
    for metric in METRICS:
        values = [row[metric] for row in rows]
        result[metric] = {"n": len(values), "mean": mean(values), "sd": stdev(values)}
    return result


def recompute(data):
    human, agent = data["human"], data["agent"]
    cohorts = {name: summarize(rows) for name, rows in (("human", human), ("agent", agent))}
    return {
        "cohorts": cohorts,
        "human_tiers": {
            tier: summarize([row for row in human if row["tier"] == tier])
            for tier in ("Hobby", "Niche", "Established", "Major")
        },
        "ratios": {metric: cohorts["agent"][metric]["mean"] / cohorts["human"][metric]["mean"]
                   for metric in METRICS},
    }


if __name__ == "__main__":
    data = json.loads((ROOT / "study_scores.json").read_text(encoding="utf-8"))
    print(json.dumps(recompute(data), indent=2))
