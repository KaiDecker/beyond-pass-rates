# Reproduce the evidence

## Verify the released artifact

Use Python 3.13 and install the pinned dependencies. The core check scores the shipped example against both AST-Grep bundles and cross-checks the test matrix, persistent failures and patch interactions.

```sh
python -m pip install -r requirements.txt
python verify_release.py
python metric_audit.py example.py -o example-audit.json
python replay_scores.py
python app.py
```

The score replay uses 473 human repositories and 423 rescored agent snapshots. The two failed agent inputs are listed in the score record. The 646 independently published scores are represented by source-level summaries and file hashes. Their original records have separate provenance.

## Recover a public source snapshot

Choose a repository and full revision from the human rows in the score manifest. The retrieval script checks the original archive digest before saving it. A changed upstream gzip archive will fail the digest check.

```sh
python fetch_source.py albertolive/nowcast-cardedeu 91b7a0f950ba85e56ab64a80c5c71095c185878e sample.tar.gz
```

Use the manifest to find the upstream revision and expected digest. Use a fresh directory and inspect the archive before extracting a snapshot for local static scoring. The audit used Python 3.13.14, scb-check 0.1.3, AST-Grep 0.42.1 and Bubblewrap on Ubuntu. It extracted regular Python files from source archives and applied the scorer's built-in directory exclusions. The historical agent corpus mixes an upstream GitHub archive and a locally assembled archive recovered from prior commits. Upstream commits and the local archive digests are recorded in the release. The exact paper input list and original scoring configuration remain unavailable. [Score records](study_scores.json) · [Provenance manifest](provenance.json)

## Inspect the l2m intervention study

The evidence export records all 25 checkpoint and suite cells and the outcomes of the recorded patch combinations. Test IDs are stable across the data. The five local Codex checkpoints are indexed in the redacted event stream. The stream preserves 144 events plus five input digests. Each event marks omitted free-text fields. The raw messages and command transcripts require separate publication review. [Evidence](evidence.json) · [Event stream](agent-trace.jsonl) · [Research report](REPORT.md)

## Prepare a Hugging Face CPU Space

Upload the reviewed release tree to a Gradio Space configured for free CPU hardware. Keep the README metadata, `app.py`, the example, the evidence files, the requirements file, and `metric_rules/` together. The application boots and scores without credentials. Check the paper verdict, evidence download and **Score Python** tab after deployment.
