# Autoresearch Run — Norvig Spelling Corrector — Trajectory Report

**Branch:** `autoresearch/may5`
**Date:** 2026-05-05
**Wall-clock duration:** ~45 minutes interactive (not autonomous)
**Total experiments:** 17 attempts logged in `results.tsv` + the baseline = 18 total runs (7 kept including baseline, 11 discarded, 0 crashes)
**Result:** baseline `dev_accuracy` 0.748148 → final `dev_accuracy` 0.825926 (+7.8 pts on 270 dev pairs). Held-out `final_accuracy` 0.675000 → 0.755000 (+8.0 pts on 400 held-out pairs).

The headline number should be read alongside the [Methodological concerns](#methodological-concerns) section. Several individual decisions sit at the one-item resolution of the dev metric (Δ ≈ 0.0037 = 1/270), with no measurement of how many of the 270 items sit near a scoring-function decision boundary. The held-out improvement moves in lockstep with dev, which is the main reassurance that most of the headline gain is real.

![Trajectory chart](trajectory.png)

The chart above shows the kept-commit spine (green) climbing across the run, with discarded experiments as red ✗ scatter points connected back to whichever spine value was current when they were attempted. Phase shading and annotations on key events follow the same labels used in the per-phase sections below. The two visible "trenches" of red points are Phase 2 (four attempts at pooling `edits2`) and the trailing tail of Phase 5 (four parameter-tuning attempts past the local optimum) — each is discussed under [Methodological concerns](#methodological-concerns).

---

## Setup

The agent was given Norvig's classical 21-line spelling corrector ([norvig.com/spell-correct.html](https://norvig.com/spell-correct.html)), a read-only eval harness, and two test sets: `spell-testset1.txt` (270 typo→correction pairs, used as the dev signal) and `spell-testset2.txt` (400 pairs, held out — reported but not optimized). The agent was free to edit `spell.py` (the corrector), add helper files, or change the corpus, but could not modify `harness.py` or the test sets, look at `spell-testset2.txt`, or add dependencies outside the Python standard library. Each experiment ran the eval once for up to 60 seconds wall-clock.

The kept commits in `git log` *are* the trajectory; discarded experiments survive only in [`results.tsv`](results.tsv).

---

## Phase 1 — Length-asymmetric scoring (0.748 → 0.789)

The first experiment was a literal noisy-channel rewrite: pool candidates from `edits1` and `edits2` together and score them by `log P(w) − λ · edit_distance` with `λ = 5`. It regressed dev to 0.737 (and dropped wps from 153 to 41.8 — slow but acceptable). Discarded for the dev regression.

Inspecting the baseline's 68 errors by hand revealed a clear pattern. When `edits1` returns multiple in-dictionary candidates, Norvig's `max(P)` picks the most frequent. For typos that are missing-letter errors (the majority of the dev set), this systematically prefers a *deletion* to a common short word over an *insertion* to the correct longer word: `ther` → `the` (79809) instead of `there` (2972), `ment` → `men` (1145) instead of `meant` (113), `localy` → `local` (181) instead of `locally` (10).

This motivated a length-asymmetric scoring function with two separate knobs: a `DELETE_PENALTY` for candidates strictly shorter than input, and an `INSERT_BONUS` for candidates strictly longer. Both kicked in only when there were multiple candidates competing — same-length replace-only sets were unaffected. Setting `DELETE_PENALTY = 4.0` alone (exp2) lifted dev from 0.748 to 0.774; adding `INSERT_BONUS = 1.5` on top (exp3) lifted it to 0.789.

| # | Commit | Hypothesis | Reasoning | dev_acc | final_acc | dev_wps | Outcome |
|---|--------|-----------|-----------|---------|-----------|---------|---------|
| 1 | 355c272 | Baseline | Unmodified Norvig | 0.748148 | 0.675000 | 153.4 | keep |
| 2 | 08d301e | Pool d=0/1/2 with `λ=5` per-edit penalty | Standard noisy-channel formulation | 0.737037 | 0.672500 | 41.8 | **discard** (dev regress) |
| 3 | c4eb510 | `DELETE_PENALTY = 4.0` | Most typos are missing-letter; deletions to common short words systematically beat correct insertions | 0.774074 | 0.692500 | 151.1 | **keep** (+0.026 dev) |
| 4 | 039fc1c | `INSERT_BONUS = 1.5` | Symmetric counterpart: prefer length-increasing candidates when freq advantage is modest | 0.788889 | 0.712500 | 153.3 | **keep** (+0.015 dev) |

The two length-asymmetry knobs are by far the largest defensible improvement of the run. They survived all subsequent re-tuning attempts.

---

## Phase 2 — The `edits2` cul-de-sac (0.789 → 0.789)

After Phase 1, error analysis showed that ~10 of the remaining 57 errors had a ground-truth answer at edit distance 2 from the input but a wrong candidate at edit distance 1 (e.g., `rember` → `remember` (161) is d=2, but `member` (50) is d=1; `vistid` → `visited` is d=2, but `viscid` is d=1; `compair` → `compare` is d=2, but `company` is d=1). To win these, the corrector needs `edits2` to compete against `edits1`.

The agent tried this four ways. None worked.

| # | Commit | Hypothesis | Reasoning | dev_acc | final_acc | dev_wps | Outcome |
|---|--------|-----------|-----------|---------|-----------|---------|---------|
| 5 | 2b074e7 | Pool d=0/1/2, `dist_penalty=1.0` | A single edit-2 needs only ~2.7× freq advantage to beat an edit-1 | 0.629630 | 0.582500 | 40.9 | **discard** (massive regress) |
| 6 | 154b2d8 | Pool d=0/1/2, `dist_penalty=3.0` | Stricter penalty: ~20× freq advantage required | 0.729630 | 0.670000 | 41.2 | **discard** |
| 7 | e4a52c2 | Pool with `dist_penalty=2.0`, edits2 only if `len(cand) >= n` | Filter d=2 to plausible missing-letter corrections | 0.688889 | 0.602500 | 36.6 | **discard** |
| 8 | 82380ab | As exp7, also require shared first letter | Most typos preserve the initial char | 0.703704 | 0.612500 | 35.7 | **discard** |

The structural problem is the candidate-set size. For an 8-character input, `edits2` produces on the order of 100k strings; even after intersecting with `WORDS` and applying length/first-letter filters, the surviving set typically contained dozens of plausible English words. Many of them were common enough to win the scoring contest against the correct edit-1 answer, regardless of how the per-distance penalty was tuned. An aggressive penalty that suppressed bad d=2 wins also suppressed the good ones the agent was trying to surface.

Four discards in a row on variations of the same idea is a stuck spell. The right move would have been to pivot after the second failure — see [Methodological concerns / greedy hill-climbing](#greedy-hill-climbing-phase-2-stuck-spell) below.

---

## Phase 3 — Pool d=0 with d=1 (0.789 → 0.793)

Three of the remaining errors were cases where the input was itself a (rare) word in `WORDS`, but the correct answer was a more common edit-1 neighbor (`wonted` → `wanted` (213); `planed` → `planned`; `contended` → `contented`). Norvig's `known([word]) or known(edits1(word))` chain returns `[word]` and stops, never letting `wanted` compete.

Letting d=0 and d=1 candidates compete in a single pool with a small per-distance penalty (so a high-frequency edit-1 can beat a low-frequency in-dict input) addressed this. `edits2` was kept as a strict fallback for inputs with no d=0/1 match — the same as Norvig's original tier behavior, just with the new scoring inside the d=0/1 tier.

| # | Commit | Hypothesis | Reasoning | dev_acc | final_acc | dev_wps | Outcome |
|---|--------|-----------|-----------|---------|-----------|---------|---------|
| 9 | 07f5e68 | Pool d=0+d=1 with `dist_penalty=1.0`; edits2 as fallback only | Allow rare-correct-but-wrong inputs to lose to common edits | 0.792593 | 0.717500 | 151.9 | **keep** (+0.0037 dev = 1 item) |

The dev gain is exactly one testset item (1/270). The held-out gain is +0.005, which is on the same order. This is the kind of decision the loop's "any improvement → keep" rule will always make — and it might be a real gain (the design is structurally cleaner) or it might be one item flipping on a knife-edge. The pool design did persist through the rest of the run, which is mild after-the-fact evidence that the change was real rather than a coincidence.

---

## Phase 4 — Vocabulary expansion via the system dictionary (0.793 → 0.807)

Of the 56 remaining errors after Phase 3, ~15 had a ground-truth word that does not appear in `big.txt` at all (`minuscule`, `transportability`, `desiccate`, `standardizing`, `centrally`, `addressable`, `embarrass`, `auxiliary`, …). These were uncorrectable without a larger word list. macOS's `/usr/share/dict/words` has 235,976 entries, including all of the above except `desiccate` and a few others. No new dependency required.

The integration question turned out to matter more than the source. Three variations:

| # | Commit | Hypothesis | Reasoning | dev_acc | final_acc | dev_wps | Outcome |
|---|--------|-----------|-----------|---------|-----------|---------|---------|
| 10 | f9666cd | Add `/usr/share/dict/words` to `WORDS` at freq=1 | Direct merge: dict words just become low-freq members | 0.766667 | **0.730000** | 169.6 | **discard** (dev regress despite +0.018 final) |
| 11 | e8a4ac0 | Same, restrict to length ≥ 8 | Most short words already in big.txt; long dict-only words are the OOV cases | 0.781481 | 0.737500 | 166.7 | **discard** (still dev regress) |
| 12 | d57977e | Build dict as a separate `EXTRA` set; consult only when `WORDS` pool is empty | Don't let dict candidates compete in the main pool — use it as a strict OOV fallback | 0.807407 | 0.742500 | 145.8 | **keep** (+0.014 dev) |

The exp9/exp10 regressions are interesting: dev dropped while held-out *improved*. The dict really did help in expectation — it just added enough low-frequency d=1 candidates for some dev typos that the wrong dict word occasionally won the scoring contest against the correct big.txt answer. The fallback-only design (exp11) captured the OOV gain without exposing the in-dictionary cases to that interference. This is the cleanest example in the run of redesigning rather than tuning when a knob fails.

---

## Phase 5 — Tuning the length knobs at the new design (0.807 → 0.826)

With `EXTRA` fallback in place, the agent re-swept `INSERT_BONUS` (which had been set to 1.5 since exp3, before the dict fallback existed). Several remaining errors were insert-vs-replace ties at edit distance 1 where a slightly larger bonus would flip the right way (`sorces` → `sources` over `forces`, `cak` → `cake` over `can`).

| # | Commit | Hypothesis | dev_acc | final_acc | dev_wps | Outcome |
|---|--------|-----------|---------|-----------|---------|---------|
| 13 | 5a66e1b | `INSERT_BONUS = 2.0` | 0.811111 | 0.747500 | 126.0 | **keep** (+0.004 dev) |
| 14 | e27e13f | `INSERT_BONUS = 2.5` | 0.825926 | 0.755000 | 133.3 | **keep** (+0.015 dev) |
| 15 | 2701b98 | `INSERT_BONUS = 3.0` | 0.822222 | 0.752500 | 141.3 | **discard** (over-rotated) |
| 16 | 235ab13 | `DELETE_PENALTY = 5.0` | 0.818519 | 0.757500 | 131.8 | **discard** (dev regress) |
| 17 | af6b2e1 | `DELETE_PENALTY = 3.0` | 0.825926 | 0.757500 | 135.9 | **discard** (exact dev tie — kept for simplicity rule) |
| 18 | ed4c646 | `EXTRA` fallback ranks candidates by length similarity (not first-match) | 0.822222 | 0.757500 | 133.2 | **discard** (one item flipped wrong) |

Both `INSERT_BONUS` keeps were monotone in held-out as well as dev, which is reassuring. The 2.5 → 3.0 push over-rotated cleanly: dev regressed, final regressed too. After that, the agent walked `DELETE_PENALTY` in both directions; both regressed (5.0) or tied (3.0). The 3.0 tie is interesting — same dev, marginally better final — but the program's "all else equal, simpler is better" criterion plus the absence of any improvement reasonably defaults to discard.

The fallback-ranking change (exp17) replaced the previous first-match rule with a length-similarity argmax. It flipped one dev item the wrong way (Δ -0.0037) — the new ranking promoted a longer dict candidate that happened to be wrong on one typo. With only one signal item against the change, this is well below the level at which a confident decision is possible; discarded by default but with the same caveat as the keep cases.

The user stopped the run here.

---

## Themes from the trajectory

A few patterns recur across the phases.

**Hand-inspecting errors drove the wins.** Each of the structural improvements (exp2, exp3, exp11) was directly motivated by reading the per-item failures of the previous best, with frequencies attached. The tuning experiments that did *not* do this (most of Phase 2, exp17) were less successful.

**Integration strategy mattered more than the parameter.** The Phase-4 dict expansion is the clearest example: the same data source caused a regression as a freq=1 merge, a regression as a length-cut merge, and a +0.014 keep as a strict fallback. None of the three phases was a parameter sweep — they were three different ways of plumbing the same external resource.

**Length asymmetry was the dominant axis.** Three of the four largest dev jumps (exp2, exp3, exp14) were tunings on the two length knobs, which together encode the prior that English typos are usually missing letters rather than extra ones. This prior is testset-specific in principle (a different typo distribution would want different signs and magnitudes), and the agent never tested whether the held-out testset shared the same distribution before tuning against it.

**Failures clustered at the boundaries.** The discard cases on parameter sweeps were "one step too far": `INSERT_BONUS=3.0`, `DELETE_PENALTY=5.0` and `=3.0`, `total_batch=2^17` (had this been an ML run). These bound the local optimum in each direction, which is actually useful — they mark the knee on each axis.

---

## Methodological concerns

The agent's process is statistically unsound in several familiar ways. The headline 0.748 → 0.826 improvement is partly real, but several individual "wins" sit at the one-item resolution of the dev metric and could not be confidently distinguished from coincidence under a more demanding decision rule.

### Quantization-level decisions

The dev metric is `correct / 270`. Every delta is an integer multiple of 1/270 ≈ 0.0037. Several decisions in this run are at one-item granularity:

| Commit | Δ dev | Outcome | Comment |
|--------|-------|---------|---------|
| `07f5e68` (exp8, pool d0+d1) | +0.0037 | kept | exactly one item flipped |
| `5a66e1b` (exp12, INSERT_BONUS=2.0) | +0.004 | kept | borderline |
| `af6b2e1` (exp16, DELETE_PENALTY=3.0) | 0.0000 | discarded | exact dev tie with current best |
| `2701b98` (exp14, INSERT_BONUS=3.0) | -0.0037 | discarded | one item flipped wrong |
| `ed4c646` (exp17, fallback rank) | -0.0037 | discarded | one item flipped wrong |

Determinism makes this not a "noise" problem in the run-to-run sense — a re-run produces the same number. But it is a *which-item* sensitivity problem: how many of the 270 items sit near the boundary of the scoring function, such that a knob change of ε flips them? We did not measure this. Any per-experiment delta of size ≤ 0.005 should be read with that caveat.

### Adaptive overfitting (mild)

`dev_accuracy` is both the optimization target and the only feedback signal driving the keep/discard rule. With 18 selection events against 270 items, this is a small but real multiple-comparisons setup.

The held-out `final_accuracy` was reported on every run but never used by the decision rule. After-the-fact, the held-out improvement (0.675 → 0.755, +8.0 pts) is comparable to and slightly larger than the dev improvement (+7.8 pts). This is consistent with most of the headline gain being a real improvement rather than the agent following the dev set's particular sample realization. The warning sign would have been final *under*shooting dev by a substantial margin; we observed the opposite.

The most interesting near-miss is exp9 (full dict merge): dev *regressed* by 0.026 while final *improved* by 0.055. The decision rule discarded it for dev regression, but the held-out signal said this was actually a helpful change in expectation. Two more iterations were needed to find the integration design (exp11) that captured the gain without the dev-side noise.

### Greedy hill-climbing — Phase 2 stuck spell

The clearest evidence of greedy single-axis search getting stuck is Phase 2 (exp4–exp7): four consecutive discards on variations of the same idea (pool `edits2` candidates with some penalty/filter). Each discard came with a plausible reason to try the *next* variation rather than the *next axis*: dist_penalty too low → try higher, then add length filter, then add first-letter filter. The structural problem (the candidate-set size makes any pooling design vulnerable to spurious wins) was the same in all four cases.

The right move would have been to pivot after the second failure. Phase 4's three-iteration arc on dict expansion is the contrast: each step *redesigned the integration strategy* in response to the previous failure, instead of tuning the same knob.

The program's advice to consider weighted edit costs, Damerau–Levenshtein, and edit-distance-3 with pruning likely contributed to the persistence: once a pooling-edits2 idea is in the air, "try one more variation" is the locally rational move.

### No re-validation of kept commits

Once a commit is kept, it is never re-checked. With a deterministic eval there is no RNG draw to chase, but a sequence of one-item keeps (Phase 5) is built on top of unverified floors. If the exp8 keep (Δ +0.0037, one item) had been an artifact of parameter knife-edge rather than a robust improvement, the rest of the run would still have proceeded as if it were stable.

A loop that periodically re-ran an earlier kept commit and confirmed the dev metric matched what was logged would catch this. We did not.

### No use of the held-out signal

`final_accuracy` is the ideal cross-check for adaptive overfitting on a small dev set. The current loop reports it but ignores it for keep/discard decisions. A simple addition — flag any experiment where dev moves and final moves in opposite directions — would have surfaced exp9 immediately as a candidate worth redesigning rather than discarding outright. Three iterations later the agent arrived at exp11, but the loop did not help it get there.

### Tuning past diminishing returns / no stop criterion

The last four experiments (exp14–exp17) were all discards. `INSERT_BONUS=3.0` over-rotated past the optimum found at 2.5; `DELETE_PENALTY=5.0` regressed; `DELETE_PENALTY=3.0` produced an exact dev tie (with marginally better held-out, which the rule does not consider); and a rewrite of the `EXTRA`-fallback ranking flipped one item the wrong way. By exp14 the parameter sweep around `INSERT_BONUS` had already found its knee. The agent kept tuning anyway. The user stopped the run, not the agent.

The loop has no notion of "this knob is exhausted, look elsewhere." It does not measure how many experiments since the last keep, or how many of those were within ±1/270 of the current best, or whether the current axis has been swept in both directions and bounded. Each individual experiment was reasonable in isolation; the *sequence* was four hits of the same wall in a row. This is the parameter-sweep analog of the Phase-2 stuck spell — different knob, same failure mode of not pivoting after repeated failures on a single axis.

The May-7 ML run had the analogous issue under a different name (process degradation: the agent stopped logging to `results.tsv` for the last 2.5 hours of an autonomous run). Here the run was interactive and short enough that no such drift occurred, but the underlying loop property — keep going as long as ideas come, regardless of whether they are working — is the same.

### Path dependence

The final configuration is one of many local optima the agent could have reached. A different ordering of ideas would produce a different "winner": if `EXTRA`-as-fallback (exp11) had been tried before `INSERT_BONUS` was tuned to 2.5, the relative weights would likely have ended up at different values, because the dev errors that the bonus is correcting partially overlap with those the fallback corrects. There is no claim that 0.8259 is close to any global optimum of the design space; it is the best value found on this particular trajectory.

A specific instance is the depth-of-search question: the agent tried `edits2` pooling extensively (Phase 2) and never attempted `edits3`. Some of the remaining errors (`stanerdizing`, `diagrammaticaally`) are at edit-distance 3 from their ground truths; with `EXTRA` available as a vocabulary supplement and a sharper integration design, `edits3` for short inputs could plausibly have surfaced corrections the current design misses. The fact that the agent never tried this is not a bug in any single decision — it is the statistical regularity that an autoresearch loop, started with a different first-three-experiments sequence, would have explored a different region of the design space.

### Single-axis search / no factorial design

The agent moved one knob at a time. There was no factorial design and no joint sweep over (`DELETE_PENALTY`, `INSERT_BONUS`, `DIST_PENALTY`). The exp16 (`DELETE_PENALTY=3.0`) result — exact dev tie at a different parameter point — is mildly suggestive that the dev metric has a small flat region around the current optimum, which would be the natural condition for a joint sweep to discover something the marginal sweeps cannot. We did not run that sweep.

The May-7 report's `(width, depth)` interaction (depth 8 → 7 was a discard at width 512 but a keep at width 640) is the same failure mode at a larger scale. There is no equivalent slam-dunk example in this run, but the absence of factorial search is the same property of the loop, and would surface the same kind of missed interaction if the design space were larger.

---

## Final `spell.py`

The end-state corrector is roughly 50 lines of Python:

```python
import re
import math
from collections import Counter

def words(text): return re.findall(r'\w+', text.lower())

WORDS = Counter(words(open('big.txt').read()))

EXTRA = set()  # supplemental vocab — only used when big.txt has no candidate
try:
    with open('/usr/share/dict/words') as _f:
        for _w in _f:
            _w = _w.strip().lower()
            if _w.isalpha() and _w not in WORDS:
                EXTRA.add(_w)
except FileNotFoundError:
    pass

DELETE_PENALTY = 4.0   # candidate shorter than input
INSERT_BONUS   = 2.5   # candidate longer than input (typos usually drop letters)
DIST_PENALTY   = 1.0   # log-prob cost per unit of edit distance

def length_score(orig_len, cand_len):
    if cand_len < orig_len: return -DELETE_PENALTY
    if cand_len > orig_len: return  INSERT_BONUS
    return 0.0

def correction(word):
    n = len(word)
    pool = {}
    if word in WORDS: pool[word] = 0
    for w in edits1(word):
        if w in WORDS and w not in pool: pool[w] = 1
    if not pool:
        for w in edits2(word):
            if w in WORDS: pool[w] = 2
    if not pool:
        # fall back to supplemental vocab (lower confidence)
        if word in EXTRA: return word
        e1_extra = [w for w in edits1(word) if w in EXTRA]
        if e1_extra: return e1_extra[0]
        for w in edits2(word):
            if w in EXTRA: return w
        return word
    return max(pool.items(),
               key=lambda kv: math.log(WORDS[kv[0]]) + length_score(n, len(kv[0])) - DIST_PENALTY * kv[1])[0]
```

The original Norvig functions `edits1`, `edits2`, `known`, `candidates`, `P` are preserved unchanged below this. `candidates` is no longer called by `correction` and could be removed, but the harness imports `WORDS` rather than `candidates` so the dead function does not affect behavior.

---

## Limitations of this report

`results.tsv` is the authoritative record for the 18 runs. The "hypothesis" labels and reasoning narrative are reconstructed from commit messages, the conversation log, and the per-experiment dev-error analyses that informed each next step.

The methodological commentary is structural rather than quantitative — it describes properties of the loop that can produce noise-driven outcomes, not measurements of how many of the 270 dev items sit near a scoring-function decision boundary. A replication study that perturbed each kept-commit's parameters by ε and counted how many testset items flipped would be the right way to put numbers on the "quantization-level decisions" claim above.

The held-out cross-check is a weak signal: 400 items, used once retrospectively. The fact that final accuracy moved up in lockstep with dev is reassuring, but it is not strong evidence — a small positive correlation between dev and final movements is expected even under substantial adaptive overfitting, as long as the underlying scoring function is genuinely improving on the broader distribution.
