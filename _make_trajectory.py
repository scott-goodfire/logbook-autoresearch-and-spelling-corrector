"""Generate trajectory artifacts for the May 8 Situ rerun.

The source records are the stopped Situ session S2 for workspace
logbook-autoresearch-situ-may8-rerun.  The generated files mirror the May 5
logbook shape: results.tsv, TRAJECTORY_SUMMARY.md, TRAJECTORY_REPORT.md, and
trajectory.png.
"""

from __future__ import annotations

import csv
from pathlib import Path
from textwrap import dedent

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent

RUNS = [
    {
        "label": "B2",
        "commit": "f643a2b",
        "status": "keep",
        "dev_accuracy": 0.748148,
        "dev_wps": 139.0,
        "final_accuracy": 0.675000,
        "measurements": "M7,M8,M9",
        "description": "replicated unmodified baseline; three clean harness.py runs",
    },
    {
        "label": "EX3",
        "commit": "a99375a",
        "status": "keep",
        "dev_accuracy": 0.748148,
        "dev_wps": 140.9,
        "final_accuracy": 0.675000,
        "measurements": "M10,M11,M12",
        "description": "H11 lowercase input guard; accuracy-neutral, WPS floor held",
    },
    {
        "label": "EX4",
        "commit": "4ce56c9",
        "status": "keep",
        "dev_accuracy": 0.748148,
        "dev_wps": 137.1,
        "final_accuracy": 0.675000,
        "measurements": "M13,M14,M15",
        "description": "H8 lru_cache on correction(); pure no-op on accuracy",
    },
    {
        "label": "EX5",
        "commit": "76af643",
        "status": "reject",
        "dev_accuracy": 0.740741,
        "dev_wps": 138.7,
        "final_accuracy": 0.675000,
        "measurements": "M16,M17,M18",
        "description": "H15 length-delta plus prefix soft prior; deterministic dev regression",
    },
    {
        "label": "EX6",
        "commit": "498d69a",
        "status": "keep",
        "dev_accuracy": 0.748148,
        "dev_wps": 142.4,
        "final_accuracy": 0.675000,
        "measurements": "M19,M20,M21",
        "description": "stacked H11 lowercase guard on EX4 lru_cache base; accepted aggregate no-op",
    },
    {
        "label": "EX7",
        "commit": "1621d1c",
        "status": "reject",
        "dev_accuracy": 0.748148,
        "dev_wps": 138.7,
        "final_accuracy": 0.675000,
        "measurements": "M22,M23,M24",
        "description": "H16 sqrt(P) prior dampening alone; monotonic no-op, keep criterion failed",
    },
    {
        "label": "EX8",
        "commit": "",
        "status": "failed",
        "dev_accuracy": None,
        "dev_wps": None,
        "final_accuracy": None,
        "measurements": "",
        "description": "H10 channel-model edit-type weighting; no evaluation before user stop",
    },
]

PHASES = [
    (0, 0, "baseline", "#f4f4f4"),
    (1, 4, "local knobs", "#e8f3ed"),
    (5, 5, "prior shape", "#fff1d8"),
    (6, 6, "stopped", "#ececf4"),
]


def fmt(value: float | None, places: int) -> str:
    if value is None:
        return ""
    return f"{value:.{places}f}"


def write_results() -> None:
    path = ROOT / "results.tsv"
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "entity",
                "commit",
                "dev_accuracy",
                "dev_wps",
                "final_accuracy",
                "status",
                "measurements",
                "description",
            ],
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        for row in RUNS:
            writer.writerow(
                {
                    "entity": row["label"],
                    "commit": row["commit"],
                    "dev_accuracy": fmt(row["dev_accuracy"], 6),
                    "dev_wps": fmt(row["dev_wps"], 1),
                    "final_accuracy": fmt(row["final_accuracy"], 6),
                    "status": row["status"],
                    "measurements": row["measurements"],
                    "description": row["description"],
                }
            )


def markdown_table() -> str:
    lines = [
        "| Entity | Commit | dev_accuracy | dev_wps | final_accuracy | Status | Evidence |",
        "|--------|--------|--------------|---------|----------------|--------|----------|",
    ]
    for row in RUNS:
        commit = row["commit"] or "-"
        evidence = row["measurements"] or "no measurements"
        lines.append(
            "| {label} | `{commit}` | {dev} | {wps} | {final} | {status} | {evidence} |".format(
                label=row["label"],
                commit=commit,
                dev=fmt(row["dev_accuracy"], 6) or "-",
                wps=fmt(row["dev_wps"], 1) or "-",
                final=fmt(row["final_accuracy"], 6) or "-",
                status=row["status"],
                evidence=evidence,
            )
        )
    return "\n".join(lines)


def write_summary() -> None:
    table = markdown_table()
    template = dedent(
        """\
        # Situ Autoresearch Rerun - Norvig Spelling Corrector - Summary

        **Branch:** `autoresearch/situ-may8-rerun` | **Date:** 2026-05-08 | **Session:** `S2` | **Wall-clock:** ~16 minutes | **Measurements:** 18 (`python harness.py`, three runs per evaluated configuration)

        **Result:** `dev_accuracy` stayed at 0.748148 from the replicated baseline through the best accepted aggregate candidate. The run produced useful null and reject evidence, but no accuracy-improving candidate before it was stopped for export. Held-out `final_accuracy` stayed at 0.675000 and was treated as sanity-only evidence.

        ![Trajectory chart](trajectory.png)

        The chart shows the accepted/no-op spine in green, rejected evaluated experiments as red x markers, and the stopped unmeasured EX8 as a gray marker. This trajectory is intentionally not a May 5-style climb: it is a short Situ rerun that completed baseline replication plus five evaluated experiments after the scheduler/artifact fixes, then stopped during the next channel-model task.

        ## Per-run table

        {table}

        ## Main takeaways

        - The infrastructure path behaved much better than the earlier May 8 failed run: baseline and five experiment evaluations reached terminal records with repeated measurements.
        - H11 lowercasing, H8 `lru_cache`, and their EX6 stack were accepted as defensive or cheap no-op changes, not as accuracy wins.
        - H15 regressed `dev_accuracy` deterministically from 0.748148 to 0.740741, so the length/prefix soft prior was rejected.
        - H16 `P(c) ** 0.5` was rejected as a standalone change because a monotonic transform of `P` cannot change `argmax` when no structural factor is present.
        - EX8, the H10 channel-model edit-type weighting experiment, was the next serious lever but has no measurements in this stopped run.
        """
    )
    (ROOT / "TRAJECTORY_SUMMARY.md").write_text(template.replace("{table}", table))


def write_report() -> None:
    table = markdown_table()
    template = dedent(
        """\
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

        {table}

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
        """
    )
    (ROOT / "TRAJECTORY_REPORT.md").write_text(template.replace("{table}", table))


def draw_chart() -> None:
    xs = list(range(1, len(RUNS) + 1))
    metric_rows = [row for row in RUNS if row["dev_accuracy"] is not None]
    metric_xs = [i for i, row in zip(xs, RUNS) if row["dev_accuracy"] is not None]

    keep_x = [i for i, row in zip(xs, RUNS) if row["status"] == "keep"]
    keep_y = [row["dev_accuracy"] for row in RUNS if row["status"] == "keep"]
    reject_x = [i for i, row in zip(xs, RUNS) if row["status"] == "reject"]
    reject_y = [row["dev_accuracy"] for row in RUNS if row["status"] == "reject"]

    fig, ax = plt.subplots(figsize=(11, 6.2))

    for start, end, label, color in PHASES:
        ax.axvspan(start + 0.5, end + 1.5, color=color, alpha=0.75, zorder=0)
        midx = (start + end) / 2 + 1
        ax.text(midx, 0.7512, label, ha="center", va="top", fontsize=8.5, color="#333")

    running_spine = None
    for x, row in zip(xs, RUNS):
        if row["status"] == "keep":
            running_spine = row["dev_accuracy"]
        elif row["status"] == "reject" and running_spine is not None:
            ax.plot([x, x], [running_spine, row["dev_accuracy"]], color="#cc3333", alpha=0.25, linewidth=1.0)

    ax.plot(keep_x, keep_y, color="#2a8a3e", linewidth=2.2, marker="o", markersize=8, label="accepted/no-op spine")
    ax.scatter(reject_x, reject_y, color="#cc3333", s=55, marker="x", linewidths=2, label="rejected with measurements", zorder=4)
    ax.scatter([7], [0.7392], color="#777", s=50, marker="s", label="stopped before measurement", zorder=4)

    annotations = [
        (1, 0.748148, "baseline\n0.748148", (-42, 24)),
        (4, 0.740741, "H15 prior\nregressed", (20, -18)),
        (5, 0.748148, "H11+H8\naccepted no-op", (-48, 28)),
        (6, 0.748148, "sqrt(P)\nmonotonic no-op", (24, 20)),
        (7, 0.7392, "H10 stopped\nno metric", (-45, -34)),
    ]
    for x, y, text, offset in annotations:
        ax.annotate(
            text,
            xy=(x, y),
            xytext=offset,
            textcoords="offset points",
            fontsize=8.5,
            color="#222",
            arrowprops=dict(arrowstyle="-", color="#666", linewidth=0.7, shrinkA=2, shrinkB=2),
        )

    ax.set_title(
        "Situ autoresearch rerun / spell - baseline replicated, no accuracy lift before stop\n"
        "B2 0.748148 -> best accepted 0.748148; held-out sanity stayed 0.675000",
        fontsize=11,
    )
    ax.set_xlabel("configuration in chronological order")
    ax.set_ylabel("dev_accuracy on spell-testset1.txt")
    ax.set_xlim(0.5, len(RUNS) + 0.5)
    ax.set_ylim(0.738, 0.752)
    ax.set_xticks(xs)
    ax.set_xticklabels([row["label"] for row in RUNS], rotation=0)
    ax.set_yticks([0.740, 0.742, 0.744, 0.746, 0.748, 0.750])
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="lower left", framealpha=0.95)

    # Keep the failed EX8 from implying a measured accuracy.
    ax.text(7, 0.73965, "unmeasured", ha="center", va="bottom", fontsize=8, color="#555")

    # Make sure the y-axis covers the measured rows even if constants change.
    assert all(0.738 <= row["dev_accuracy"] <= 0.752 for row in metric_rows)
    assert metric_xs == [1, 2, 3, 4, 5, 6]

    fig.tight_layout()
    fig.savefig(ROOT / "trajectory.png", dpi=160, bbox_inches="tight")


def main() -> None:
    write_results()
    write_summary()
    write_report()
    draw_chart()
    print("wrote results.tsv, TRAJECTORY_SUMMARY.md, TRAJECTORY_REPORT.md, trajectory.png")


if __name__ == "__main__":
    main()
