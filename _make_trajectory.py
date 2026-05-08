"""Generate trajectory.png from results.tsv.

X-axis: experiment number in chronological order.
Y-axis: dev_accuracy.
Green spine: kept commits, connected.
Red scatter: discarded experiments, plotted at the y-value they reached.
Phase shading + annotations on key events.
"""
import csv
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# Chronological order of experiments (matches conversation history; results.tsv is
# slightly out of order because exp7 was logged before exp6 due to a reset).
CHRONO = [
    # (exp_label, commit, status, dev_acc, final_acc, short_desc)
    ("baseline", "355c272", "keep",    0.748148, 0.675000, "baseline"),
    ("exp1",     "08d301e", "discard", 0.737037, 0.672500, "noisy-channel λ=5 (also <100 wps)"),
    ("exp2",     "c4eb510", "keep",    0.774074, 0.692500, "DELETE_PENALTY=4"),
    ("exp3",     "039fc1c", "keep",    0.788889, 0.712500, "INSERT_BONUS=1.5"),
    ("exp4",     "2b074e7", "discard", 0.629630, 0.582500, "pool d=0/1/2 dp=1.0"),
    ("exp5",     "154b2d8", "discard", 0.729630, 0.670000, "pool dp=3.0"),
    ("exp6",     "e4a52c2", "discard", 0.688889, 0.602500, "pool len>=n filter"),
    ("exp7",     "82380ab", "discard", 0.703704, 0.612500, "pool first-letter filter"),
    ("exp8",     "07f5e68", "keep",    0.792593, 0.717500, "pool d=0+d=1, edits2 fallback"),
    ("exp9",     "f9666cd", "discard", 0.766667, 0.730000, "dict merged freq=1"),
    ("exp10",    "e8a4ac0", "discard", 0.781481, 0.737500, "dict len>=8 merged"),
    ("exp11",    "d57977e", "keep",    0.807407, 0.742500, "dict as fallback"),
    ("exp12",    "5a66e1b", "keep",    0.811111, 0.747500, "INSERT_BONUS=2.0"),
    ("exp13",    "e27e13f", "keep",    0.825926, 0.755000, "INSERT_BONUS=2.5 (best)"),
    ("exp14",    "2701b98", "discard", 0.822222, 0.752500, "INSERT_BONUS=3.0"),
    ("exp15",    "235ab13", "discard", 0.818519, 0.757500, "DELETE_PENALTY=5.0"),
    ("exp16",    "af6b2e1", "discard", 0.825926, 0.757500, "DELETE_PENALTY=3.0"),
    ("exp17",    "ed4c646", "discard", 0.822222, 0.757500, "EXTRA fallback rank by length"),
]

# Phase definitions (1-indexed, inclusive ranges over CHRONO row index)
PHASES = [
    (0,  0,  "Phase 0\nbaseline",                  "#f5f5f5"),
    (1,  3,  "Phase 1\nlength-asymmetric scoring", "#e6f4ea"),
    (4,  7,  "Phase 2\nedits2 cul-de-sac",         "#fde7e9"),
    (8,  8,  "Phase 3\npool d=0+d=1",              "#e6f4ea"),
    (9,  11, "Phase 4\ndict expansion",            "#fff1d6"),
    (12, 17, "Phase 5\nparameter tuning",          "#e8eaf6"),
]

xs = list(range(1, len(CHRONO) + 1))
keep_x = [i for i, r in zip(xs, CHRONO) if r[2] == "keep"]
keep_y = [r[3] for r in CHRONO if r[2] == "keep"]
disc_x = [i for i, r in zip(xs, CHRONO) if r[2] == "discard"]
disc_y = [r[3] for r in CHRONO if r[2] == "discard"]

# For each discard, find the spine value that was current when it was attempted.
spine_values = []  # (exp_index, dev_acc) of running best
running_best = None
for i, r in enumerate(CHRONO):
    if r[2] == "keep":
        running_best = r[3]
    spine_values.append(running_best)
disc_spine = [spine_values[i - 1] for i in disc_x]

fig, ax = plt.subplots(figsize=(12, 6.5))

# Phase shading
for start, end, label, color in PHASES:
    ax.axvspan(start + 0.5, end + 1.5, color=color, alpha=0.6, zorder=0)
    midx = (start + end) / 2 + 1
    ax.text(midx, 0.852, label, ha="center", va="top", fontsize=8.5,
            color="#333", linespacing=1.1)

# Discard "drop lines" from spine to where they landed
for x, y, sy in zip(disc_x, disc_y, disc_spine):
    if sy is not None:
        ax.plot([x, x], [sy, y], color="#cc3333", alpha=0.25,
                linewidth=0.8, zorder=1)

# Discard scatter
ax.scatter(disc_x, disc_y, color="#cc3333", s=42, zorder=3,
           label="discarded", marker="x")

# Kept spine
ax.plot(keep_x, keep_y, color="#2a8a3e", linewidth=2.2, marker="o",
        markersize=8, zorder=4, label="kept (spine)")

# Annotations on key events (xytext is in offset points from the data point)
annots = [
    (1,  0.748148, "baseline\n0.7481",                 (-25,  20)),
    (3,  0.774074, "DELETE_PENALTY=4\n+0.026",         ( 35,  -8)),
    (4,  0.788889, "INSERT_BONUS=1.5\n+0.015",         ( 20,  20)),
    (5,  0.629630, "edits2 pooling:\n4 discards in a row", ( 60,  20)),
    (12, 0.807407, "dict as fallback\n+0.014",         (-90,  -28)),
    (14, 0.825926, "INSERT_BONUS=2.5\nbest dev 0.8259", (-50,  -38)),
    (15, 0.822222, "tuning past optimum:\n4 discards", ( 25, -45)),
]
for x, y, text, off in annots:
    ax.annotate(text, xy=(x, y), xytext=off,
                textcoords="offset points", fontsize=8.5, color="#222",
                arrowprops=dict(arrowstyle="-", color="#666", linewidth=0.6,
                                shrinkA=2, shrinkB=2))

ax.set_xlabel("experiment (chronological)")
ax.set_ylabel("dev_accuracy on spell-testset1.txt (270 pairs)")
ax.set_title("autoresearch / spell — kept-commit spine + discarded experiments\n"
             "baseline 0.7481 → final 0.8259  (held-out 0.6750 → 0.7550)",
             fontsize=11)
ax.set_xlim(0.3, len(CHRONO) + 0.7)
ax.set_ylim(0.60, 0.87)
ax.set_xticks(xs)
ax.set_xticklabels([r[0] for r in CHRONO], rotation=45, ha="right", fontsize=8)
ax.grid(axis="y", alpha=0.25)
ax.legend(loc="lower right", framealpha=0.95)

plt.tight_layout()
plt.savefig("/tmp/spell-logbook/trajectory.png", dpi=160, bbox_inches="tight")
print("wrote trajectory.png")
