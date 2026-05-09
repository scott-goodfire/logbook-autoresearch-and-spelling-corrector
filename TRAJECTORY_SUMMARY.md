# Situ Autoresearch Rerun - Norvig Spelling Corrector - Summary

**Branch:** `autoresearch/situ-may8-rerun` | **Date:** 2026-05-08 | **Session:** `S2` | **Wall-clock:** ~16 minutes | **Measurements:** 18 (`python harness.py`, three runs per evaluated configuration)

**Result:** `dev_accuracy` stayed at 0.748148 from the replicated baseline through the best accepted aggregate candidate. The run produced useful null and reject evidence, but no accuracy-improving candidate before it was stopped for export. Held-out `final_accuracy` stayed at 0.675000 and was treated as sanity-only evidence.

![Trajectory chart](trajectory.png)

The chart shows the accepted/no-op spine in green, rejected evaluated experiments as red x markers, and the stopped unmeasured EX8 as a gray marker. This trajectory is intentionally not a May 5-style climb: it is a short Situ rerun that completed baseline replication plus five evaluated experiments after the scheduler/artifact fixes, then stopped during the next channel-model task.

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

## Main takeaways

- The infrastructure path behaved much better than the earlier May 8 failed run: baseline and five experiment evaluations reached terminal records with repeated measurements.
- H11 lowercasing, H8 `lru_cache`, and their EX6 stack were accepted as defensive or cheap no-op changes, not as accuracy wins.
- H15 regressed `dev_accuracy` deterministically from 0.748148 to 0.740741, so the length/prefix soft prior was rejected.
- H16 `P(c) ** 0.5` was rejected as a standalone change because a monotonic transform of `P` cannot change `argmax` when no structural factor is present.
- EX8, the H10 channel-model edit-type weighting experiment, was the next serious lever but has no measurements in this stopped run.
