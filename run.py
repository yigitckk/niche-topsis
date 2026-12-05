"""Reproduce every table, number and chart of the case study.

    python run.py            # ~30 s on a laptop CPU

Outputs: results/*.csv, results/summary.json, results/demo_data.json, figures/*.png
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from niche.data import (ALTERNATIVES, CRITERIA, EXTRA, QUOTE_DEC4, SOURCES,  # noqa: E402
                        WEIGHT_PROFILES, matrix)
from niche.methods import METHODS, ranks, topsis, vikor, vikor_conditions  # noqa: E402
from niche.sensitivity import (acceptability_with_score_noise, dirichlet_weights,  # noqa: E402
                               rank_acceptability, rank_reversal, stability_intervals)

ROOT = Path(__file__).parent
RES, FIG = ROOT / "results", ROOT / "figures"
RES.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)
SEED = 20261205
N_MC = 20000

CKEYS = [c for c, _, _ in CRITERIA]
CLABELS = [lab for _, lab, _ in CRITERIA]
ids, labels, X, kinds = matrix()
short = [ALTERNATIVES[a]["short"] for a in ids]
n, m = X.shape
summary = {"sources": SOURCES, "alternatives": ids, "criteria": CKEYS}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#9ca3af",
    "axes.labelcolor": "#1f2937", "xtick.color": "#374151", "ytick.color": "#374151",
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110,
    "savefig.bbox": "tight", "savefig.facecolor": "white",
})
ACC, GREY, WARN = "#0b72d9", "#9ca3af", "#d97706"

# ---------------------------------------------------------------- 1. matrix
mat = pd.DataFrame(X.astype(int), index=ids, columns=CKEYS)
mat.insert(0, "label", labels)
mat.to_csv(RES / "decision_matrix.csv")
ev = []
for a in list(ALTERNATIVES) + list(EXTRA):
    d = ALTERNATIVES.get(a) or EXTRA[a]
    for c in CKEYS:
        s, src, why = d[c]
        ev.append({"alternative": a, "criterion": c, "score": s, "source": src, "reason": why})
pd.DataFrame(ev).to_csv(RES / "evidence.csv", index=False)

# ---------------------------------------------------------------- 2. methods x profiles
rows = []
for pname, wd in WEIGHT_PROFILES.items():
    w = np.array([wd[c] for c in CKEYS])
    for mname, f in METHODS.items():
        sc = f(X, w, kinds)
        rk = ranks(sc)
        for i, a in enumerate(ids):
            rows.append({"profile": pname, "method": mname, "alternative": a,
                         "score": float(sc[i]), "rank": int(rk[i])})
allr = pd.DataFrame(rows)
allr.to_csv(RES / "rankings_all_methods.csv", index=False)

rank_tab = allr.pivot_table(index="alternative", columns=["profile", "method"], values="rank").loc[ids]
rank_tab.to_csv(RES / "rank_table.csv")

summary["rankings"] = {}
for pname, wd in WEIGHT_PROFILES.items():
    w = np.array([wd[c] for c in CKEYS])
    C = topsis(X, w, kinds)
    order = np.argsort(-C)
    summary["rankings"][pname] = {
        "weights": wd,
        "topsis": [{"id": ids[i], "label": labels[i], "C": round(float(C[i]), 4)} for i in order],
        "top1_by_method": {mn: ids[int(np.argmax(f(X, w, kinds)))] for mn, f in METHODS.items()},
    }
    _, S, R, Q = vikor(X, w, kinds)
    cond = vikor_conditions(Q, S, R)
    cond["compromise_set"] = [ids[i] for i in cond["compromise_set"]]
    summary["rankings"][pname]["vikor_conditions"] = cond

# Kendall tau between TOPSIS and each other method, per profile
def kendall(a, b):
    a, b = np.asarray(a), np.asarray(b)
    s = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            s += np.sign(a[i] - a[j]) * np.sign(b[i] - b[j])
    return s / (len(a) * (len(a) - 1) / 2)

summary["kendall_vs_topsis"] = {
    p: {mn: round(float(kendall(rank_tab[(p, "TOPSIS")], rank_tab[(p, mn)])), 3)
        for mn in METHODS if mn != "TOPSIS"} for p in WEIGHT_PROFILES}

# The 2026-12-04 note's own aggregation: unweighted sum of its 5 criteria (8 kept offers)
t_crit = ["speed", "margin", "evidence", "fit", "career"]
t_ids = ["drawx", "invoice", "quote", "evals", "agency", "feed"]  # the scored offers in this matrix
dec4 = {a: sum(ALTERNATIVES[a][c][0] for c in t_crit) for a in t_ids}
dec4["quote"] = dec4["quote"] - ALTERNATIVES["quote"]["margin"][0] + QUOTE_DEC4["margin"]
summary["dec4_unweighted_sum"] = dict(sorted(dec4.items(), key=lambda kv: -kv[1]))

# Evidence-vintage check: quoting tool as scored on 12-04 (margin 5, competition 3)
Xv = X.copy()
qi = ids.index("quote")
Xv[qi, CKEYS.index("margin")] = QUOTE_DEC4["margin"]
Xv[qi, CKEYS.index("compet")] = QUOTE_DEC4["compet"]
summary["vintage_dec4_quote"] = {}
for pname, wd in WEIGHT_PROFILES.items():
    w = np.array([wd[c] for c in CKEYS])
    r_now, r_old = ranks(topsis(X, w, kinds)), ranks(topsis(Xv, w, kinds))
    summary["vintage_dec4_quote"][pname] = {"quote_rank_dec5": int(r_now[qi]), "quote_rank_dec4": int(r_old[qi]),
                                            "top1_dec4": ids[int(np.argmin(r_old))]}

# The audit's price is undocumented (scored 3 = midpoint). Sweep it 1..5.
summary["audit_margin_sweep"] = {}
ai, mj = ids.index("audit"), CKEYS.index("margin")
for pname, wd in WEIGHT_PROFILES.items():
    w = np.array([wd[c] for c in CKEYS])
    out = {}
    for val in range(1, 6):
        Xa = X.copy()
        Xa[ai, mj] = val
        r = ranks(topsis(Xa, w, kinds))
        out[val] = {"audit_rank": int(r[ai]), "top1": ids[int(np.argmin(r))]}
    summary["audit_margin_sweep"][pname] = out

# Rubric veto (R): any benefit criterion at 1, or competition at 5, is a non-compensatory red flag
veto = {}
for i, a in enumerate(ids):
    flags = [CKEYS[j] for j in range(m) if (kinds[j] > 0 and X[i, j] <= 1) or (kinds[j] < 0 and X[i, j] >= 5)]
    veto[a] = flags
summary["veto_flags"] = veto

# ---------------------------------------------------------------- 3. Monte-Carlo weights
rng = np.random.default_rng(SEED)
W_uni = dirichlet_weights(rng, m, N_MC)
acc_uni = rank_acceptability(X, kinds, W_uni)
w_owner = np.array([WEIGHT_PROFILES["career-heavy (owner-like)"][c] for c in CKEYS])
w_cash = np.array([WEIGHT_PROFILES["cash-heavy"][c] for c in CKEYS])
CONC = 30.0   # Dirichlet concentration around a profile: weights wander about +-0.05-0.08
W_own = dirichlet_weights(rng, m, N_MC, alpha=CONC * w_owner)
acc_own = rank_acceptability(X, kinds, W_own)
W_cash = dirichlet_weights(rng, m, N_MC, alpha=CONC * w_cash)
acc_cash = rank_acceptability(X, kinds, W_cash)
# weights + score noise (+-1 on 25%/25% of cells)
N_NOISE = 5000
f_noise, t3_noise = acceptability_with_score_noise(rng, X, kinds, W_uni[:N_NOISE])
f_noise_own, t3_noise_own = acceptability_with_score_noise(rng, X, kinds, W_own[:N_NOISE])

accdf = pd.DataFrame({
    "alternative": ids, "label": labels,
    "p_first_uniform": acc_uni["p_first"], "p_top3_uniform": acc_uni["p_top3"], "mean_rank_uniform": acc_uni["mean_rank"],
    "p_first_owner": acc_own["p_first"], "p_top3_owner": acc_own["p_top3"],
    "p_first_cash": acc_cash["p_first"], "p_top3_cash": acc_cash["p_top3"],
    "p_first_uniform_scorenoise": f_noise, "p_top3_uniform_scorenoise": t3_noise,
    "p_first_owner_scorenoise": f_noise_own, "p_top3_owner_scorenoise": t3_noise_own,
}).set_index("alternative")
accdf.to_csv(RES / "rank_acceptability.csv", float_format="%.4f")
summary["acceptability"] = json.loads(accdf.round(4).to_json(orient="index"))
summary["mc"] = {"samples": N_MC, "score_noise_samples": N_NOISE, "seed": SEED, "concentration": CONC}

# How often do TOPSIS and the weighted sum disagree on #1 / on the full order?
from niche.methods import topsis_batch  # noqa: E402
U = np.where(kinds > 0, (X - 1) / 4, 1 - (X - 1) / 4)
summary["topsis_vs_wsm"] = {}
for name, W in [("uniform", W_uni), ("owner", W_own), ("cash", W_cash)]:
    t1 = topsis_batch(X, W, kinds).argmax(axis=1)
    s1 = (W @ U.T).argmax(axis=1)
    summary["topsis_vs_wsm"][name] = {"top1_disagree": round(float((t1 != s1).mean()), 4)}

# ---------------------------------------------------------------- 4. stability intervals (owner + cash)
summary["stability"] = {}
stab_plot = {}
for pname in ["career-heavy (owner-like)", "cash-heavy", "equal"]:
    w = np.array([WEIGHT_PROFILES[pname][c] for c in CKEYS])
    top, st = stability_intervals(X, kinds, w)
    stab_plot[pname] = (top, st)
    summary["stability"][pname] = {
        "top": ids[top],
        "intervals": [{"criterion": CKEYS[s["criterion_index"]], "w": round(s["w"], 3),
                       "lo": round(s["lo"], 3), "hi": round(s["hi"], 3),
                       "below": ids[s["below"]] if s["below"] is not None else None,
                       "above": ids[s["above"]] if s["above"] is not None else None} for s in st]}

# ---------------------------------------------------------------- 5. rank reversal
_, _, Xe, _ = matrix(alts=list(EXTRA), include_extra=list(EXTRA))
summary["rank_reversal"] = {}
for pname, wd in WEIGHT_PROFILES.items():
    w = np.array([wd[c] for c in CKEYS])
    rr = rank_reversal(X, kinds, w, ids, Xe, list(EXTRA))
    summary["rank_reversal"][pname] = [{"change": r["change"], "flips": r["flips"]} for r in rr if r["flips"]]
    summary["rank_reversal"][pname + " (checks run)"] = len(rr)

# ---------------------------------------------------------------- 6. figures
def fig_matrix():
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    disp = X.copy()
    good = np.where(kinds > 0, disp, 6 - disp)        # colour by goodness, show raw score
    ax.imshow(good, cmap="Blues", vmin=0, vmax=6.5, aspect="auto")
    for i in range(n):
        for j in range(m):
            ax.text(j, i, int(X[i, j]), ha="center", va="center", fontsize=10,
                    color="white" if good[i, j] >= 4 else "#1f2937")
    ax.set_xticks(range(m))
    ax.set_xticklabels([lab.replace(" (AI/OR)", "\n(AI/OR)").replace(" to ", "\nto ").replace(" intensity", "\nintensity (cost)")
                        .replace(" after ", "\nafter ").replace(" evidence", "\nevidence").replace(" value", "\nvalue").replace(" fit", "\nfit")
                        for lab in CLABELS], fontsize=8.5)
    ax.xaxis.tick_top()
    ax.set_yticks(range(n))
    ax.set_yticklabels(short)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Decision matrix: scores 1–5 read off the research notes (darker = better)", fontsize=10.5, pad=46, loc="left")
    fig.savefig(FIG / "decision_matrix.png", dpi=150)
    plt.close(fig)


def fig_closeness():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.2), sharey=True)
    base_order = np.argsort(-topsis(X, w_owner, kinds))
    for ax, (pname, wd) in zip(axes, WEIGHT_PROFILES.items()):
        w = np.array([wd[c] for c in CKEYS])
        C = topsis(X, w, kinds)
        y = np.arange(n)
        vals = C[base_order]
        best = np.argmax(vals)
        ax.barh(y, vals, color=[ACC if k == best else "#c7d7ea" for k in range(n)], height=0.65)
        for k, v in enumerate(vals):
            ax.text(v + 0.01, k, f"{v:.2f}", va="center", fontsize=8.5, color="#374151")
        ax.set_title(pname, fontsize=10)
        ax.set_xlim(0, 1)
        ax.set_xlabel("TOPSIS closeness C (1 = ideal)")
    axes[0].set_yticks(np.arange(n))
    axes[0].set_yticklabels([short[i] for i in base_order])
    axes[0].invert_yaxis()
    fig.suptitle("TOPSIS closeness under three weight profiles (bars sorted by the career-heavy result)", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(FIG / "topsis_profiles.png", dpi=150)
    plt.close(fig)


def fig_ranks():
    meths = list(METHODS)
    profs = list(WEIGHT_PROFILES)
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.4), sharey=True)
    base_order = np.argsort(-topsis(X, w_owner, kinds))
    for ax, p in zip(axes, profs):
        R = np.array([[rank_tab.loc[ids[i], (p, mm)] for mm in meths] for i in base_order])
        ax.imshow(-R, cmap="Blues", vmin=-n - 3, vmax=-1, aspect="auto")
        for i in range(n):
            for j in range(len(meths)):
                ax.text(j, i, int(R[i, j]), ha="center", va="center", fontsize=9.5,
                        color="white" if R[i, j] <= 3 else "#1f2937", fontweight="bold" if R[i, j] == 1 else "normal")
        ax.set_xticks(range(len(meths)))
        ax.set_xticklabels([mm.replace(" (v=0.5)", "").replace(" II", "\nII").replace("Weighted ", "Weighted\n") for mm in meths], fontsize=8.5)
        ax.set_title(p, fontsize=10)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0].set_yticks(range(n))
    axes[0].set_yticklabels([short[i] for i in base_order])
    fig.suptitle("Rank (1 = best) by method and weight profile", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(FIG / "ranks_by_method.png", dpi=150)
    plt.close(fig)


def fig_acceptability():
    order = np.argsort(-acc_uni["p_top3"])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    y = np.arange(n)
    for ax, (title, a1, a3) in zip(axes, [
            ("Any weights (uniform Dirichlet, 20,000 draws)", acc_uni["p_first"], acc_uni["p_top3"]),
            ("Weights near the career-heavy profile", acc_own["p_first"], acc_own["p_top3"])]):
        ax.barh(y, a3[order] * 100, color="#c7d7ea", height=0.7, label="ranked in top 3")
        ax.barh(y, a1[order] * 100, color=ACC, height=0.7, label="ranked #1")
        for k in range(n):
            ax.text(a3[order][k] * 100 + 1, k, f"{a1[order][k]*100:.0f}% / {a3[order][k]*100:.0f}%",
                    va="center", fontsize=8.3, color="#374151")
        ax.set_xlim(0, 118)
        ax.set_xlabel("% of weight samples")
        ax.set_title(title, fontsize=10)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels([short[i] for i in order])
    axes[0].invert_yaxis()
    axes[0].legend(loc="lower right", frameon=False, fontsize=8.5)
    fig.suptitle("Rank acceptability: how often each niche comes out #1 / top 3 when the weights are uncertain",
                 x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(FIG / "rank_acceptability.png", dpi=150)
    plt.close(fig)


def fig_stability():
    top, st = stab_plot["career-heavy (owner-like)"]
    palette = {}
    cols = ["#d97706", "#059669", "#0b72d9", "#7c3aed", "#dc2626", "#0891b2", "#6b7280", "#be185d", "#4d7c0f", "#111827"]
    palette[top] = cols[0]
    fig, ax = plt.subplots(figsize=(9.5, 3.9))
    for j, s in enumerate(st):
        ws, ts = s["winners"], s["ts"]
        start = 0
        for k in range(1, len(ts) + 1):
            if k == len(ts) or ws[k] != ws[start]:
                wi = int(ws[start])
                if wi not in palette:
                    palette[wi] = cols[len(palette) % len(cols)]
                ax.barh(j, ts[k - 1] - ts[start] + (ts[1] - ts[0]), left=ts[start], color=palette[wi], height=0.6)
                start = k
        ax.plot([s["w"]], [j], marker="|", color="#111827", markersize=16, mew=2)
    ax.set_yticks(range(m))
    ax.set_yticklabels(CLABELS)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("weight on this criterion (others rescaled proportionally); black tick = career-heavy profile")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in palette.values()]
    ax.legend(handles, [short[i] + (" (current #1)" if i == top else "") for i in palette], loc="upper center", bbox_to_anchor=(0.5, -0.2),
              ncol=min(4, len(palette)), frameon=False, fontsize=8.5)
    ax.set_title("Which niche is #1 as one weight moves (career-heavy profile)", fontsize=10.5, loc="left")
    fig.savefig(FIG / "stability_intervals.png", dpi=150)
    plt.close(fig)


fig_matrix()
fig_closeness()
fig_ranks()
fig_acceptability()
fig_stability()

# ---------------------------------------------------------------- 7. demo data + summary
demo = {
    "criteria": [{"key": c, "label": lab, "kind": kind} for c, lab, kind in CRITERIA],
    "alternatives": [{"id": a, "label": ALTERNATIVES[a]["label"], "short": ALTERNATIVES[a]["short"],
                      "scores": [ALTERNATIVES[a][c][0] for c in CKEYS],
                      "why": [f"{ALTERNATIVES[a][c][1]}: {ALTERNATIVES[a][c][2]}" for c in CKEYS]} for a in ids],
    "profiles": {p: [wd[c] for c in CKEYS] for p, wd in WEIGHT_PROFILES.items()},
    "reference": {p: [round(float(v), 6) for v in topsis(X, np.array([wd[c] for c in CKEYS]), kinds)]
                  for p, wd in WEIGHT_PROFILES.items()},
    "reference_wsm": {p: [round(float(v), 6) for v in METHODS["Weighted sum"](X, np.array([wd[c] for c in CKEYS]), kinds)]
                      for p, wd in WEIGHT_PROFILES.items()},
    "reference_acceptability_uniform": {"p_first": [round(float(v), 4) for v in acc_uni["p_first"]],
                                        "p_top3": [round(float(v), 4) for v in acc_uni["p_top3"]], "samples": N_MC},
    "reference_acceptability_owner": {"p_first": [round(float(v), 4) for v in acc_own["p_first"]],
                                      "p_top3": [round(float(v), 4) for v in acc_own["p_top3"]], "samples": N_MC,
                                      "concentration": CONC},
}
(RES / "demo_data.json").write_text(json.dumps(demo, indent=1, ensure_ascii=False))
(RES / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str))

# ---------------------------------------------------------------- 8. console report
pd.set_option("display.width", 200)
print("Rank table (1 = best):")
print(rank_tab.rename(columns=lambda c: c[:12]).to_string())
for p, d in summary["rankings"].items():
    print(f"\n[{p}] TOPSIS:", ", ".join(f"{r['id']} {r['C']:.3f}" for r in d["topsis"]))
    print("   #1 by method:", d["top1_by_method"], "| VIKOR:", d["vikor_conditions"])
print("\nKendall tau vs TOPSIS:", summary["kendall_vs_topsis"])
print("12-04 unweighted sum:", summary["dec4_unweighted_sum"])
print("Vintage check (quote as scored 12-04):", summary["vintage_dec4_quote"])
print("Veto flags:", {k: v for k, v in veto.items() if v})
print("\nRank acceptability (%):")
pct = accdf.drop(columns=["label", "mean_rank_uniform"]) * 100
pct.insert(2, "mean_rank_uniform", accdf["mean_rank_uniform"])
print(pct.round(1).to_string())
print("Audit margin sweep:", summary["audit_margin_sweep"])
print("TOPSIS vs weighted sum, #1 disagreement:", summary["topsis_vs_wsm"])
for p, d in summary["stability"].items():
    print(f"\nStability of #1 = {d['top']} under {p}:")
    for s in d["intervals"]:
        print(f"   {s['criterion']:9s} w={s['w']:.3f}  stays #1 for w in [{s['lo']:.3f}, {s['hi']:.3f}]  below→{s['below']}  above→{s['above']}")
print("\nRank reversal:", json.dumps({k: v for k, v in summary["rank_reversal"].items()}, indent=1))
