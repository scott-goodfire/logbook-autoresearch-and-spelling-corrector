# Autoresearch Run — Norvig Spelling Corrector — Summary

**Branch:** `autoresearch/may5` · **Date:** 2026-05-05 · **Wall-clock:** ~45 minutes interactive · **Experiments:** 17 attempts logged + the baseline = 18 total runs (7 kept including baseline, 11 discarded)

**Result:** `dev_accuracy` 0.748148 → 0.825926 (+7.8 pts on the 270-pair `spell-testset1.txt`). Held-out `final_accuracy` 0.675000 → 0.755000 (+8.0 pts) — moved up roughly in lockstep with dev, which is the main reassurance against pure adaptive overfitting.

![Trajectory chart](trajectory.png)

The chart shows the kept-commit spine (green) climbing across the run, with discarded experiments as red ✗ points connected back to the spine value that was current when each was attempted. Phase shading and key-event annotations follow the same labels used below. The two visible "trenches" of red points are Phase 2 (four attempts at pooling `edits2`) and the trailing tail of Phase 5 (four parameter-tuning attempts past the local optimum).

This summary covers the phases of the run, the improvements that are defensible against run-to-run noise, and the methodological issues in the agent's loop. The full per-experiment table and reasoning live in [`TRAJECTORY_REPORT.md`](TRAJECTORY_REPORT.md).

---

## Phase overview

| Phase | dev_accuracy | Theme | Defensibly real? |
|-------|--------------|-------|------------------|
| 1 — Length-asymmetric scoring | 0.748 → 0.789 | Most typos drop letters → shorter candidates deserve a delete-penalty, longer ones an insert-bonus | Yes |
| 2 — Pooling edits2 | 0.789 (no movement) | Four attempts at letting d=2 candidates compete; all flooded the pool with noise | No (4 discards in a row) |
| 3 — Pool d=0 with d=1 | 0.789 → 0.793 | Let rare-correct-but-wrong inputs lose to common edits | Borderline (≈1 testset item) |
| 4 — Vocabulary expansion | 0.793 → 0.807 | `/usr/share/dict/words` as a *fallback* for OOV cases (mixing it in regressed) | Yes |
| 5 — Parameter tuning | 0.807 → 0.826 | Sweep `INSERT_BONUS` and `DELETE_PENALTY` at the new design | Partly real; tail is noise |

---

## Improvements with strong evidence

Three structural moves account for most of the defensible gain:

1. **Phase 1 (exp2) — `DELETE_PENALTY = 4.0` (Δ ≈ +0.026 dev, +0.017 final).**
   In Norvig's baseline, when `edits1` returns multiple in-dictionary candidates, the most frequent wins. Common deletions (`ther` → `the` instead of `there`, `ment` → `men` instead of `meant`) win because deleting a letter often produces a much more frequent shorter word. Penalizing candidates strictly shorter than input addressed roughly seven dev cases on the first try.

2. **Phase 1 (exp3) — `INSERT_BONUS = 1.5` (Δ ≈ +0.015 dev, +0.020 final).**
   Symmetric counterpart. Most testset typos are *missing-letter* errors, so the corrector should prefer length-increasing candidates (`futher` → `further`, `ther` → `there`) over same-length replacements when the frequency advantage is modest.

3. **Phase 4 (exp11) — `/usr/share/dict/words` as a fallback (Δ ≈ +0.014 dev, +0.025 final).**
   ~15 of the remaining errors had a ground-truth word that does not appear in `big.txt` at all (`minuscule`, `transportability`, `desiccate`). Adding the system word list directly to the main `WORDS` counter regressed dev (more low-frequency candidates competing in `edits1`), and a length-cut version still regressed; consulting it only when the primary `big.txt` pool is empty captured the OOV gain without disturbing in-dictionary cases.

The Phase-5 `INSERT_BONUS` walk (1.5 → 2.0 → 2.5) added another ≈0.018 dev. Both intermediate steps were kept; the further push to 3.0 over-rotated and was discarded. Held-out `final_accuracy` rose monotonically through the walk, which is mildly reassuring.

---

## Methodological issues

The same statistical issues that affect any single-sample autoresearch loop apply, scaled to a smaller and shorter run.

### Quantization-level decisions

The dev metric is quantized at `1/270 ≈ 0.0037` (one testset item). Several deltas in this run sit near or below that quantum:

| Commit | Δ dev | Outcome | Comment |
|--------|-------|---------|---------|
| `07f5e68` (exp8, pool d0+d1) | +0.0037 | kept | exactly one item flipped |
| `af6b2e1` (exp16, DELETE_PENALTY=3.0) | 0.0000 | discard (tie-break for simplicity) | exact dev tie with current best |
| `2701b98` (exp14, INSERT_BONUS=3.0) | -0.0037 | discard | one item flipped wrong |
| `ed4c646` (exp17, fallback rank by length) | -0.0037 | discard | one item flipped wrong |

There was no replication — the eval is deterministic, so a re-run produces the same number. The "noise" worth worrying about isn't run-to-run; it's *which-item* sensitivity: how many of the 270 items sit near the decision boundary of the scoring function. We didn't measure this. Any per-experiment delta of size ≤ 0.005 should be read with that caveat.

### Adaptive overfitting (mild)

The dev set drove 18 selection events. With only 270 items this is a small enough multiple-comparisons setup that the adaptive-overfitting risk is real but bounded. The held-out `final_accuracy` moved from 0.675 to 0.755 (+8.0 pts) — comparable to and slightly larger than the dev gain — which is consistent with the dev gains being mostly real. The warning sign would have been final *under*shooting dev; we observed the opposite, which is mild evidence against overfitting.

The one clear adaptive-overfitting near-miss is exp9 (full dict merge): dev *regressed* by 0.026 while final *improved* by 0.055. Discarded for dev regression, but the held-out signal said the change was actually helpful in expectation. The exp11 redesign captured both wins.

### Greedy hill-climbing — Phase 2 stuck spell

Phase 2 (exp4–exp7) is the clearest example of being stuck on a single axis: four consecutive discards trying to make `edits2` pooling work (full pool with `dist_penalty=1.0` then `=3.0`, then a length filter, then a first-letter filter). Each attempt regressed dev by 5–15 points despite plausible-sounding theoretical arguments. The agent should have pivoted away after the second discard rather than the fourth — three more failing variations of the same idea was wasted budget.

In contrast, Phase 4's vocabulary expansion was a clean three-experiment arc: a naïve merge regressed (exp9), a length-cut version still regressed (exp10), then the fallback-only redesign captured the gain (exp11). The difference is that each step *changed the integration strategy* in response to the previous failure, instead of tuning the same knob.

### No re-validation of kept commits

Once accepted, no kept commit was re-run. Determinism makes this less of a concern than for ML runs (no RNG draw to chase), but it does mean a sequence of small-delta keeps (like Phase 5) is built on top of unverified floors. If the exp8 keep (Δ +0.0037, one item) had been a near-miss artifact of parameter knife-edge rather than a robust improvement, the rest of the run would still have proceeded as if it were stable.

### No held-out-driven validation

`final_accuracy` is reported on every run but never used. This run benefited from that signal *post-hoc* — the joint dev+final movement is the main reason to trust the headline. A loop design that incorporated final as a sanity check (without optimizing it) would have caught exp9 as a possibly-good change worth redesigning, instead of relying on the agent to spontaneously try a third variation.

### Tuning past diminishing returns / no stop criterion

The last four attempts (exp14–exp17) were all discards: `INSERT_BONUS=3.0` over-rotated, `DELETE_PENALTY=5.0` regressed, `=3.0` tied exactly, and an `EXTRA`-fallback rewrite flipped one item the wrong way. By exp14 the parameter sweep around `INSERT_BONUS` had already found its knee; the agent kept tuning anyway. The user stopped the run, not the agent.

The loop has no notion of "this knob is exhausted, look elsewhere." Each individual experiment was reasonable in isolation; the *sequence* was four hits of the same wall in a row. This is the parameter-sweep analog of the Phase-2 stuck spell — different knob, same failure mode.

### Path dependence

The final configuration is one of many local optima the agent could have reached. A different ordering of ideas would produce a different "winner": if `EXTRA`-as-fallback (exp11) had been tried before `INSERT_BONUS` was tuned to 2.5, the relative weights would likely have ended up at different values. There is no claim that 0.8259 is close to any global optimum of the design space; it is the best value found on this particular trajectory.

A specific instance is the depth-of-search question: the agent tried `edits2` pooling (Phase 2) and `edits3` was never attempted. With `EXTRA` available as a vocab supplement and a sharper integration design, `edits3` for short inputs could plausibly have surfaced corrections the current design misses.

---

## Where the process held up

The agent identified the dominant axis (length-asymmetry of typos) within the first three experiments, by inspecting per-item errors with frequencies before designing exp2. Most of the defensible run gain was downstream of that observation.

The vocabulary-expansion arc (exp9 → exp10 → exp11) is a clean example of the loop self-correcting through redesign rather than tuning: instead of giving up on dict expansion after exp10, the agent diagnosed *why* the merge was noisy (low-frequency dict candidates competing in `edits1`) and changed the integration to address that.

The Phase-5 sweep around the `INSERT_BONUS` optimum (1.5 → 2.0 → 2.5 → 3.0) is the textbook way to find a knee: walk one knob until it over-rotates, then keep the last good value. This was clean even where the absolute deltas were small.

Both length penalties remained at their original (exp2/exp13) values through the rest of the run; later attempts to re-tune `DELETE_PENALTY` (exp15 at 5.0, exp16 at 3.0) found exact ties or regressions, which is the right outcome from a knob already at its optimum.
