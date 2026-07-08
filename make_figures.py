"""
Regenerate the Python-side manuscript figures (matplotlib, print-quality PDF)
from the numbers manifest, so figures match the reported statistics exactly.

Produces (post-revision, lean set):
  fig_corruption_definitions.pdf  - recognition of behaviours as corrupt (Fig, relabeled)
  fig_lca_model_selection.pdf     - BIC + entropy by #classes (two panels, no dual-axis)
  fig_lca_profiles.pdf            - item-response probabilities by class (Narrow vs Broad)

Colour: Okabe-Ito CVD-safe categorical pair (validated). Network + centrality
figures are produced separately by network.R.

Run:  python -m aisap.make_figures
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path("aisap/outputs")
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
M = json.loads((OUT / "reports" / "numbers_manifest.json").read_text())

plt.rcParams.update({
    "font.family": "serif", "font.size": 10, "axes.labelsize": 11,
    "axes.titlesize": 11, "figure.dpi": 300, "savefig.dpi": 300,
    "savefig.bbox": "tight", "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#666666", "axes.linewidth": 0.8,
})
NARROW, BROAD = "#0072B2", "#E69F00"   # validated CVD-safe categorical pair
SEQ = "#2c7fb8"                          # single sequential hue
ACCENT = "#1B7837"                       # selected-model accent
INK, MUTED = "#222222", "#666666"

DEF_ORDER = ["bribery", "abuse_of_power", "nepotism", "extortion", "gift_giving"]
DEF_LABEL = {"bribery": "Bribery", "abuse_of_power": "Abuse of power",
             "nepotism": "Nepotism", "extortion": "Extortion", "gift_giving": "Gift giving"}


def fig_definitions():
    items = sorted(DEF_ORDER, key=lambda k: M["definitions"][k]["pct"])
    vals = [M["definitions"][k]["pct"] for k in items]
    names = [DEF_LABEL[k] for k in items]
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    y = range(len(items))
    ax.barh(y, vals, color=SEQ, height=0.62, zorder=3)
    ax.set_yticks(list(y)); ax.set_yticklabels(names)
    ax.set_xlim(0, 100); ax.set_xlabel("Respondents classifying behaviour as corrupt (%)")
    for i, v in enumerate(vals):
        ax.text(v + 1.5, i, f"{v:.1f}%", va="center", ha="left", color=INK, fontsize=9)
    ax.grid(axis="x", color="#e6e6e6", linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    fig.savefig(FIG / "fig_corruption_definitions.pdf"); plt.close(fig)


def fig_model_selection():
    fit = {int(r["Classes"]): r for r in M["lca_fit"]}
    ks = sorted(fit)
    bic = [fit[k]["BIC"] for k in ks]
    ent = [fit[k]["Entropy"] for k in ks]
    sel = M["lca_recommended"]["classes"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.1))
    for ax, ys, ylab, lo_is_best in [(ax1, bic, "BIC (lower = better fit)", True),
                                     (ax2, ent, "Entropy (classification quality)", False)]:
        ax.plot(ks, ys, "-o", color=MUTED, markerfacecolor=MUTED, markersize=5, linewidth=1.6, zorder=3)
        si = ks.index(sel)
        ax.plot([sel], [ys[si]], marker="*", markersize=16, color=ACCENT, zorder=4)
        ax.annotate("selected", (sel, ys[si]), textcoords="offset points",
                    xytext=(8, 8 if lo_is_best else -14), color=ACCENT, fontsize=9)
        ax.set_xticks(ks); ax.set_xlabel("Number of latent classes"); ax.set_ylabel(ylab)
        ax.grid(axis="y", color="#ededed", linewidth=0.7, zorder=0); ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(FIG / "fig_lca_model_selection.pdf"); plt.close(fig)


def fig_profiles():
    order = ["corruption_definition_bribery", "corruption_definition_abuse_of_power",
             "corruption_definition_nepotism", "corruption_definition_extortion",
             "corruption_definition_gift_giving", "corruption_justified"]
    lab = ["Bribery", "Abuse of\npower", "Nepotism", "Extortion", "Gift\ngiving", "Justifies\ncorruption"]
    narrow = [M["lca_profiles"][k]["Narrow"] for k in order]
    broad = [M["lca_profiles"][k]["Broad"] for k in order]
    x = range(len(order)); w = 0.38
    fig, ax = plt.subplots(figsize=(7.0, 3.5))
    b1 = ax.bar([i - w/2 for i in x], narrow, w, label=f"Narrow Definers ({M['lca_classes']['narrow_pct']:.0f}%)",
                color=NARROW, zorder=3)
    b2 = ax.bar([i + w/2 for i in x], broad, w, label=f"Broad Definers ({M['lca_classes']['broad_pct']:.0f}%)",
                color=BROAD, zorder=3)
    ax.set_xticks(list(x)); ax.set_xticklabels(lab, fontsize=8.5)
    ax.set_ylim(0, 1.08); ax.set_ylabel("Probability of endorsing indicator")
    ax.axvline(4.5, color="#cccccc", linewidth=1.0, linestyle=(0, (4, 3)), zorder=1)
    ax.text(2.0, 1.045, "Corruption definitions", ha="center", fontsize=8.5, color=MUTED)
    ax.text(5.0, 1.045, "Tolerance", ha="center", fontsize=8.5, color=MUTED)
    for bars, vals in [(b1, narrow), (b2, broad)]:
        for rect, v in zip(bars, vals):
            ax.text(rect.get_x() + rect.get_width()/2, v + 0.02, f"{v:.2f}",
                    ha="center", va="bottom", fontsize=7.5, color=INK)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.16), ncol=2, frameon=False, fontsize=9)
    ax.grid(axis="y", color="#ededed", linewidth=0.7, zorder=0); ax.set_axisbelow(True)
    fig.savefig(FIG / "fig_lca_profiles.pdf"); plt.close(fig)


if __name__ == "__main__":
    fig_definitions(); fig_model_selection(); fig_profiles()
    print(f"[OK] wrote figures to {FIG}/: fig_corruption_definitions.pdf, "
          f"fig_lca_model_selection.pdf, fig_lca_profiles.pdf")
