# autoresearch / spell

Autonomous research on Norvig's spelling corrector. Adapted from
[karpathy/autoresearch](https://github.com/karpathy/autoresearch) — same
loop, non-ML target.

## Setup

Work with the user to:

1. **Agree on a run tag** based on today's date (e.g. `may5`). Branch `autoresearch/<tag>` must not already exist.
2. **Create the branch**: `git checkout -b autoresearch/<tag>` from current main.
3. **Read the in-scope files**:
   - `harness.py` — read-only eval. **DO NOT MODIFY.**
   - `spell.py` — the file you edit. Norvig's 21-line corrector.
   - `big.txt` — corpus used to build the word-frequency table. You may add additional corpora; do not delete this file.
4. **Verify data**: `ls big.txt spell-testset1.txt spell-testset2.txt`.
5. **Initialize `results.tsv`** with the header row (see "Logging results").
6. **Confirm and go**.

## Experimentation

Each experiment runs the eval harness:

```
timeout 60s python harness.py > run.log 2>&1
```

**What you CAN do:**
- Modify `spell.py` — change the algorithm, candidate generator, scoring function, the corpus loaded, anything.
- Add helper files (additional corpora, lookup tables, precomputed indexes).

**What you CANNOT do:**
- Modify `harness.py`, `spell-testset1.txt`, or `spell-testset2.txt`.
- Read `spell-testset2.txt` for ideas. It is **held out**. Optimizing against it invalidates the run.
- Add dependencies outside Python stdlib.

## The metric

Primary signal: **`dev_accuracy`** on `spell-testset1.txt`.

**Hard floor:** `dev_wps >= 100`. Runs below this floor are **always discarded**, regardless of accuracy gains.

**Held out:** `final_accuracy` (testset2) is reported but never drives keep/discard.

**Time budget:** 60 seconds wall clock per experiment. Exceeding it counts as a crash.

**Simplicity:** All else equal, simpler is better. A 0.001 accuracy gain that adds 50 lines of hacky code is probably not worth keeping. A gain from deletion is a clear win.

**The first run** is the baseline — run the eval unmodified.

## Output format

Harness prints:

```
---
dev_accuracy:      0.748148
dev_wps:           150.2
dev_unknown_rate:  0.0556
dev_n:             270
final_accuracy:    0.675000  # held-out, do not optimize
final_wps:         130.4
eval_seconds:      4.95
total_seconds:     5.10
wps_floor:         100
meets_floor:       True
```

Extract key metrics: `grep "^dev_accuracy:\|^dev_wps:\|^final_accuracy:" run.log`.

## Logging results

Append to `results.tsv` (tab-separated). Header:

```
commit	dev_accuracy	dev_wps	final_accuracy	status	description
```

Columns:
1. short git hash (7 chars)
2. `dev_accuracy` (use `0.000000` for crashes)
3. `dev_wps` (use `0.0` for crashes)
4. `final_accuracy` (held-out reference; `0.000000` for crashes)
5. `status`: `keep`, `discard`, or `crash`
6. short description of what was tried

Do NOT commit `results.tsv` — leave it untracked.

## The experiment loop

LOOP FOREVER:

1. Look at git state.
2. Tune `spell.py` with an experimental idea.
3. `git commit -am "..."`.
4. `timeout 60s python harness.py > run.log 2>&1`.
5. `grep "^dev_accuracy:\|^dev_wps:\|^final_accuracy:" run.log`.
6. If grep is empty, run crashed. `tail -50 run.log` for the traceback. Fix or skip.
7. Decide:
   - **`dev_wps < 100`** → discard (`git reset --hard HEAD~1`).
   - **`dev_accuracy` did not improve** over current best → discard.
   - **`dev_accuracy` improved** → keep; advance the branch.
8. Append to `results.tsv`.

**NEVER STOP**: once started, run autonomously until manually interrupted.

If stuck, consider: weighted edit costs (transpositions cheaper than substitutions), Damerau–Levenshtein, larger edit distance with better pruning, n-gram or character-level language model context, smoothing of word frequencies, additional corpora, keyboard-distance scoring, common-typo lookup tables.
