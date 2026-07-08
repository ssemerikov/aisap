"""
Revision analysis orchestrator.

Single source of truth for every statistic reported in the revised manuscript.
Runs descriptive + bivariate + LCA (100 starts, seed 42), derives the
definitional-breadth variable, runs the ordinal robustness check on
`anticorruption_attitude`, computes class-level demographic comparisons, exports
the analysis-ready CSV consumed by the R network script (network.R), and writes a
numbers manifest (JSON + human-readable text).

Run from repo root:  python -m aisap.run_revision_analysis
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportion_confint

sys.path.insert(0, str(Path(__file__).parent.parent))

from aisap.src.ingestion.parser import load_survey_data
from aisap.src.analysis.latent_class import run_lca_analysis

OUT = Path("aisap/outputs")
(OUT / "reports").mkdir(parents=True, exist_ok=True)

DEF_ITEMS = [
    "corruption_definition_bribery",
    "corruption_definition_abuse_of_power",
    "corruption_definition_nepotism",
    "corruption_definition_extortion",
    "corruption_definition_gift_giving",
]
NET_ITEMS = DEF_ITEMS + ["corruption_justified"]
NET_LABELS = ["Bribery", "Abuse of power", "Nepotism", "Extortion", "Gift giving",
              "Justifies corruption"]


def wilson(k, n):
    p = k / n
    lo, hi = proportion_confint(k, n, alpha=0.05, method="wilson")
    return dict(n=int(k), N=int(n), pct=round(100 * p, 1),
                ci=[round(100 * lo, 1), round(100 * hi, 1)])


def welch_t(a, b):
    a = pd.Series(a).dropna().to_numpy(dtype=float)
    b = pd.Series(b).dropna().to_numpy(dtype=float)
    t, p = stats.ttest_ind(a, b, equal_var=False)
    n1, n2 = len(a), len(b)
    s1, s2 = a.std(ddof=1), b.std(ddof=1)
    df = (s1**2/n1 + s2**2/n2)**2 / ((s1**2/n1)**2/(n1-1) + (s2**2/n2)**2/(n2-1))
    pooled = np.sqrt(((n1-1)*s1**2 + (n2-1)*s2**2) / (n1+n2-2))
    d = (a.mean() - b.mean()) / pooled
    return dict(t=round(float(t), 2), df=round(float(df), 1), p=round(float(p), 4),
                d=round(float(d), 3), m1=round(float(a.mean()), 2), sd1=round(float(s1), 2),
                m2=round(float(b.mean()), 2), sd2=round(float(s2), 2), n1=n1, n2=n2)


def chi2_v(df, a, b):
    ct = pd.crosstab(df[a], df[b])
    chi2, p, dof, _ = stats.chi2_contingency(ct)  # Yates correction on by default for 2x2
    n = ct.to_numpy().sum()
    v = np.sqrt(chi2 / (n * min(ct.shape[0]-1, ct.shape[1]-1)))
    return dict(chi2=round(float(chi2), 2), df=int(dof), p=round(float(p), 4),
                v=round(float(v), 3))


def main():
    df, report = load_survey_data()
    M = {}
    M["sample"] = dict(
        N=int(len(df)),
        raw_rows=int(report.raw_rows),
        male=int((df.gender == 1).sum()), female=int((df.gender == 0).sum()),
        male_pct=round(100*(df.gender == 1).mean(), 1),
        age_mean=round(float(df.age.mean()), 1), age_sd=round(float(df.age.std(ddof=1)), 1),
        age_median=float(df.age.median()),
        age_min=int(df.age.min()), age_max=int(df.age.max()), age_n=int(df.age.notna().sum()),
    )

    # Definitional breadth (A4): count of the 5 definition items recognized as corrupt
    df["corruption_definition_breadth"] = df[DEF_ITEMS].sum(axis=1)

    # Prevalences (Wilson)
    M["prevalence"] = {"corruption_justified": wilson(int(df.corruption_justified.sum()), len(df))}
    M["definitions"] = {it.replace("corruption_definition_", ""):
                        wilson(int(df[it].sum()), len(df)) for it in DEF_ITEMS}
    M["breadth"] = dict(mean=round(float(df.corruption_definition_breadth.mean()), 2),
                        sd=round(float(df.corruption_definition_breadth.std(ddof=1)), 2))

    # Bivariate (corruption only for the paper; D&SH kept here only for the response letter)
    M["bivariate"] = dict(
        gender_x_justified=chi2_v(df, "gender", "corruption_justified"),
        age_x_justified=welch_t(df.loc[df.corruption_justified == 1, "age"],
                                df.loc[df.corruption_justified == 0, "age"]),
    )
    for name, var in [("gender_x_discrimination", "discrimination_experienced")]:
        if var in df:
            M["bivariate"][name] = chi2_v(df, "gender", var)
    if "discrimination_experienced" in df:
        M["bivariate"]["age_x_discrimination"] = welch_t(
            df.loc[df.discrimination_experienced == 1, "age"],
            df.loc[df.discrimination_experienced == 0, "age"])

    # LCA (100 starts, seed 42)
    comparison, best = run_lca_analysis(df)
    ft = comparison.fit_table.copy()
    M["lca_fit"] = ft.round(4).to_dict(orient="records")
    M["lca_recommended"] = dict(classes=int(comparison.recommended_classes),
                                reason=comparison.recommendation_reason)
    # Identify which raw class is "Narrow" (lower mean prob over the 5 definition items)
    def_idx = [best.item_names.index(it) for it in DEF_ITEMS]
    raw_mean_breadth = best.item_probabilities[:, def_idx].mean(axis=1)  # per raw class
    narrow_raw = int(np.argmin(raw_mean_breadth))
    broad_raw = int(np.argmax(raw_mean_breadth))
    remap = {narrow_raw: 0, broad_raw: 1}  # 0=Narrow, 1=Broad
    # Class profiles (item probabilities) ordered Narrow, Broad
    prof = best.class_profiles()  # index=item_names, cols='Class 1'..'Class k'
    prof = prof[[f"Class {narrow_raw+1}", f"Class {broad_raw+1}"]]
    prof.columns = ["Narrow", "Broad"]
    M["lca_profiles"] = {row: {c: round(float(prof.loc[row, c]), 4) for c in prof.columns}
                         for row in prof.index}
    # Modal assignment with the same ordering
    raw_assign = best.class_assignments
    narrow_broad = np.array([remap[int(a)] for a in raw_assign])
    df["lca_class"] = narrow_broad  # 0=Narrow, 1=Broad
    n_narrow = int((narrow_broad == 0).sum())
    n_broad = int((narrow_broad == 1).sum())
    M["lca_classes"] = dict(
        entropy=round(float(best.entropy), 3), n_classes=int(best.n_classes),
        narrow_n=n_narrow, broad_n=n_broad,
        narrow_pct=round(100*n_narrow/len(df), 1), broad_pct=round(100*n_broad/len(df), 1),
        best_bic=round(float(best.bic), 1), best_aic=round(float(best.aic), 1),
        best_ll=round(float(best.log_likelihood), 1), n_params=int(best.n_parameters),
    )

    # Class-level demographics (A3): report the NULL honestly
    M["class_demographics"] = dict(
        gender_x_class=chi2_v(df, "gender", "lca_class"),
        age_x_class=welch_t(df.loc[df.lca_class == 0, "age"], df.loc[df.lca_class == 1, "age"]),
        breadth_narrow=round(float(df.loc[df.lca_class == 0, "corruption_definition_breadth"].mean()), 2),
        breadth_broad=round(float(df.loc[df.lca_class == 1, "corruption_definition_breadth"].mean()), 2),
    )

    # A5 robustness: 3-level anticorruption_attitude (anti/ambivalent/permissive)
    if "anticorruption_attitude_code" in df:
        col = "anticorruption_attitude_code"
        aca = df[[col, "lca_class", "corruption_justified"]].dropna()
        dist = (aca.groupby("lca_class")[col]
                .value_counts(normalize=True).unstack().round(3))
        M["robustness_anticorruption"] = dict(
            n=int(len(aca)),
            # % permissive (code 3) and anti (code 1) by class
            by_class={int(k): {int(code): round(float(v), 3) for code, v in row.dropna().items()}
                      for k, row in dist.iterrows()},
            # cross-tab of the binary justified item vs the ordinal (shows conflation)
            justified_by_stance={int(code): dict(
                n=int((aca[col] == code).sum()),
                justify_pct=round(100*float(aca.loc[aca[col] == code, "corruption_justified"].mean()), 1))
                for code in sorted(aca[col].unique())},
        )
        # chi-square: does stance differ by class?
        M["robustness_anticorruption"]["stance_x_class"] = chi2_v(aca.assign(), col, "lca_class")

    # Export analysis-ready CSV for the R network script
    net_df = df[NET_ITEMS].dropna().astype(int).copy()
    net_df.columns = NET_LABELS
    net_path = OUT / "network_input.csv"
    net_df.to_csv(net_path, index=False)
    M["network_input"] = dict(path=str(net_path), n=int(len(net_df)), items=NET_LABELS)

    # Persist manifest
    with open(OUT / "reports" / "numbers_manifest.json", "w") as f:
        json.dump(M, f, indent=2)
    print(json.dumps(M, indent=2))
    print(f"\n[OK] wrote {OUT/'reports'/'numbers_manifest.json'} and {net_path}")
    return M


if __name__ == "__main__":
    main()
