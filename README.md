# logbook — autoresearch & spelling corrector

Logbook of an autoresearch run on Norvig's spelling corrector, adapted from [karpathy/autoresearch](https://github.com/karpathy/autoresearch) — same loop, non-ML target.

- **[`TRAJECTORY_SUMMARY.md`](TRAJECTORY_SUMMARY.md)** — phase overview, defensible improvements, methodological issues
- **[`TRAJECTORY_REPORT.md`](TRAJECTORY_REPORT.md)** — per-experiment table and per-phase reasoning
- **[`results.tsv`](results.tsv)** — raw experiment log (one row per run)
- [`spell.py`](spell.py) — the corrector being optimized (the file the agent edited)
- [`harness.py`](harness.py) — read-only eval
- `big.txt`, `spell-testset1.txt`, `spell-testset2.txt` — corpus and tests
- [`program.md`](program.md) — the harness specification given to the agent

The branch is the trajectory: each commit is a kept experiment.
