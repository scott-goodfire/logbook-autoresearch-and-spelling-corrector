# Situ Autoresearch Rerun - Norvig Spelling Corrector - Trajectory Report

**Branch:** `autoresearch/situ-may8-rerun`
**Date:** 2026-05-08
**Situ session:** `S2`
**Workspace:** `/Users/scott-goodfire/logbook-autoresearch-situ-may8-rerun`
**Wall-clock duration:** ~16 minutes (`2026-05-08T23:11:11Z` to `2026-05-08T23:27:37Z`)
**Total records:** one baseline, six experiment records, six terminal evaluations, 18 measurements, 33 artifacts
**Outcome:** best accepted `dev_accuracy` remained 0.748148; best accepted `final_accuracy` remained 0.675000.

This run was started as a from-scratch Situ comparison after fixes to the workflow execution and artifact-write path. It is not a continuation of the May 5 climb. It used the same Norvig spelling-corrector baseline and the same rule that `spell.py` is editable while `harness.py`, `spell-testset1.txt`, and `spell-testset2.txt` remain read-only. `dev_accuracy` and the `dev_wps >= 100` floor drove decisions; `final_accuracy` was logged only as a held-out sanity check.

![Trajectory chart](trajectory.png)

## Per-run table

| Entity | Commit | dev_accuracy | dev_wps | final_accuracy | Status | Evidence |
|--------|--------|--------------|---------|----------------|--------|----------|
| B2 | `f643a2b` | 0.748148 | 139.0 | 0.675000 | keep | M7,M8,M9 |
| EX3 | `a99375a` | 0.748148 | 140.9 | 0.675000 | keep | M10,M11,M12 |
| EX4 | `4ce56c9` | 0.748148 | 137.1 | 0.675000 | keep | M13,M14,M15 |
| EX5 | `76af643` | 0.740741 | 138.7 | 0.675000 | reject | M16,M17,M18 |
| EX6 | `498d69a` | 0.748148 | 142.4 | 0.675000 | keep | M19,M20,M21 |
| EX7 | `1621d1c` | 0.748148 | 138.7 | 0.675000 | reject | M22,M23,M24 |
| EX8 | `-` | - | - | - | failed | no measurements |

## Baseline replication

Baseline `B2` measured the unmodified commit `f643a2b` three times under evaluation `EV3`. The three runs (`M7`, `M8`, `M9`) all returned `dev_accuracy = 0.748148` and `final_accuracy = 0.675000`, with `dev_wps` at 137.7, 139.9, and 139.3. This established a stable local reference for the rest of the Situ run.

## Local-knob experiments

`EX3` tested H11 by lowercasing the input at the start of `correction`. It preserved `dev_accuracy = 0.748148` across `M10`-`M12` and held the WPS floor comfortably. The Critic accepted it as a defensive normalization guard, while noting that testset1 had no mixed-case rescue to show an accuracy lift.

`EX4` tested H8 by adding `@lru_cache(maxsize=None)` to `correction`. It also preserved `dev_accuracy = 0.748148` across `M13`-`M15`, with mean `dev_wps` about 137.1. The expected speed win did not materialize on this deterministic testset, but the change was accepted as a cheap accuracy-neutral guard.

`EX6` stacked H11 on top of EX4's lru_cache base. The stack again held `dev_accuracy = 0.748148` across `M19`-`M21`, with mean `dev_wps` about 142.4. This became the accepted aggregate local-knobs candidate, but it is still a no-op on the measured accuracy target.

## Prior-shape rejects

`EX5` tested H15: a length-delta and shared-prefix soft prior. It deterministically regressed `dev_accuracy` to 0.740741 across `M16`-`M18` while holding WPS. Because the factors were pre-declared and not tuned on dev, the rejection is clean: this particular simple prior moved the argmax away from gold cases.

`EX7` tested H16 by replacing `key=P` with `key=lambda c: P(c) ** 0.5`. It returned the exact baseline accuracy across `M22`-`M24`. The useful finding is mechanistic: on a fixed candidate set with no other factor, `x -> x ** 0.5` is monotonic, so the argmax cannot change. H16 only makes sense when the dampened prior is multiplied by a non-trivial structural factor.

## Stopped experiment

`EX8` was the H10 channel-model edit-type weighting task. It was marked failed only because the session was deliberately closed for trajectory export before any evaluation or candidate commit landed. There is no performance evidence for or against H10 in this run.

## Comparison against the May 5 trajectory

The May 5 run climbed by changing the scoring structure: length-asymmetric scoring, vocabulary fallback, and later parameter tuning. This Situ rerun explored a different early path: lower-risk normalization/caching, then lightweight prior-shaping. That path produced clean no-op and reject evidence but no lift.

For a direct apples-to-apples comparison, the next Situ pass should run the May 5 structural ideas under Situ's session model: length-asymmetric scoring, dictionary fallback as an OOV-only resource, and then a bounded channel-model edit-type test. H10 remains the most relevant unfinished candidate from this stopped rerun.

## Process notes

The important process outcome is that the run made forward progress after the workflow fixes. The baseline evaluation and five experiment evaluations reached terminal records, artifact IDs were created without the previous race failure, and the Manager was able to continue queuing deeper work until the user stopped the session.

The remaining product-quality issue visible in this run is experiment selection rather than scheduler correctness: H16 should have been rejected at planning time as a standalone monotonic transform. A preflight check that asks whether a scoring transform can actually change candidate ordering would save one evaluation slot.
