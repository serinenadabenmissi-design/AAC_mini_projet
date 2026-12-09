#!/usr/bin/env python3
"""
analysis.py -- post-processing of results.csv (+ hard_reference.csv).

Produces
  tables_runtime_mean_min_max.md / .csv   mean [min - max] runtime per level, n and algorithm
  tables_greedy_gap.md / .csv             greedy and variant gap per level and n (Easy/Medium/Hard)
  table_largest_n.md                      largest n solved per exact algorithm and level
  adversarial_greedy.md / .csv            2-item family: greedy vs variant vs OPT (gap -> 100 %)
  plot_greedy_gap.png                     gap vs n for the three levels (log y-axis)

Usage: python analysis.py            (needs results.csv and hard_reference.csv in the same folder)
"""
import math
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import knapsack as k

ALGOS = k.ALGORITHMS
EXACT = ["brute_force", "backtracking", "divide_and_conquer", "dynamic_prog", "dynamic_prog_1d"]

df = pd.read_csv("results.csv")
df["time_sec"] = pd.to_numeric(df["time_sec"], errors="coerce")
df["best_value"] = pd.to_numeric(df["best_value"], errors="coerce")
hard = pd.read_csv("hard_reference.csv")

# ---------------------------------------------------------------- 1. runtime tables (mean / min / max)
def fmt(x):
    return f"{x:.5f}" if x < 100 else f"{x:.1f}"

rows = []
for (level, n), g in df.groupby(["level", "n"], sort=False):
    row = {"level": level, "n": n}
    for a in ALGOS:
        s = g[g.algorithm == a]
        ok = s[s.status == "OK"]
        if len(ok) == len(s) and len(ok) > 0:
            row[a] = f"{fmt(ok.time_sec.mean())} [{fmt(ok.time_sec.min())} - {fmt(ok.time_sec.max())}]"
        elif len(ok) > 0:
            row[a] = f"{fmt(ok.time_sec.mean())} [{fmt(ok.time_sec.min())} - {fmt(ok.time_sec.max())}] ({len(ok)}/{len(s)} OK, rest {s[s.status!='OK'].status.iloc[0]})"
        else:
            row[a] = s.status.mode().iloc[0]
    rows.append(row)
rt = pd.DataFrame(rows)
rt.to_csv("tables_runtime_mean_min_max.csv", index=False)
with open("tables_runtime_mean_min_max.md", "w") as f:
    f.write("# Runtime in seconds: mean [min - max] over the 5 seeds\n\n")
    for level in ["Easy", "Medium", "Hard"]:
        f.write(f"## {level}\n\n")
        f.write(rt[rt.level == level].drop(columns="level").to_markdown(index=False))
        f.write("\n\n")

# ---------------------------------------------------------------- 2. greedy gap for the three levels
gaps = []
for (level, n, seed), g in df.groupby(["level", "n", "seed"]):
    if level == "Hard":
        continue
    ex = g[(g.algorithm.isin(["dynamic_prog_1d", "dynamic_prog", "divide_and_conquer"])) & (g.status == "OK")]
    opt = ex.best_value.iloc[0]
    g1 = g[g.algorithm == "greedy"].best_value.iloc[0]
    g2 = g[g.algorithm == "greedy_variant"].best_value.iloc[0]
    gaps.append(dict(level=level, n=n, seed=seed, reference="exact OPT",
                     gap_greedy=(opt - g1) / opt * 100, gap_variant=(opt - g2) / opt * 100))

# sanity: greedy values recomputed for Hard must equal the ones stored in results.csv
for _, r in hard.iterrows():
    stored = df[(df.level == "Hard") & (df.n == r.n) & (df.seed == r.seed) & (df.algorithm == "greedy")].best_value.iloc[0]
    assert stored == r.greedy, ("greedy mismatch", r.n, r.seed)

for _, r in hard.iterrows():
    if not math.isnan(r.opt):
        ref, gg, gv = "exact OPT (numpy DP)", (r.opt - r.greedy) / r.opt * 100, (r.opt - r.greedy_variant) / r.opt * 100
    else:
        ref, gg, gv = "upper bound (LP)", (r.upper_bound - r.greedy) / r.upper_bound * 100, (r.upper_bound - r.greedy_variant) / r.upper_bound * 100
    gaps.append(dict(level="Hard", n=int(r.n), seed=int(r.seed), reference=ref, gap_greedy=gg, gap_variant=gv))

gap_df = pd.DataFrame(gaps)
summ = (gap_df.groupby(["level", "n", "reference"], sort=False)
        .agg(mean_greedy=("gap_greedy", "mean"), min_greedy=("gap_greedy", "min"), max_greedy=("gap_greedy", "max"),
             mean_variant=("gap_variant", "mean"), max_variant=("gap_variant", "max"))
        .reset_index())
summ["variant_improves_any"] = (gap_df.assign(d=gap_df.gap_greedy - gap_df.gap_variant)
                                .groupby(["level", "n"], sort=False).d.apply(lambda s: bool((s > 1e-12).any())).values)
summ.round(4).to_csv("tables_greedy_gap.csv", index=False)
with open("tables_greedy_gap.md", "w") as f:
    f.write("# Greedy optimality gap (%) = (OPT - greedy) / OPT x 100\n\n"
            "For Hard n = 500 and 1000 OPT is unavailable (exact DP does not fit), so the gap is measured against the "
            "LP upper bound: that value is an UPPER bound of the true gap.\n\n")
    f.write(summ.round(4).to_markdown(index=False))
    f.write("\n")
n_improved = int((gap_df.gap_greedy - gap_df.gap_variant > 1e-12).sum())
print("instances where the variant improves greedy (Easy+Medium+Hard):", n_improved, "of", len(gap_df))

# plot
fig, ax = plt.subplots(figsize=(7.5, 4.4), dpi=140)
for level, col in [("Easy", "tab:blue"), ("Medium", "tab:orange"), ("Hard", "tab:red")]:
    s = gap_df[gap_df.level == level]
    mean = s.groupby("n").gap_greedy.mean()
    mx = s.groupby("n").gap_greedy.max()
    ax.plot(mean.index, mean.values, marker="o", color=col, label=f"{level} (mean)")
    ax.plot(mx.index, mx.values, ls=":", marker="x", color=col, alpha=.6, label=f"{level} (max)")
ref_ub = gap_df[(gap_df.level == "Hard") & gap_df.reference.str.startswith("upper")].groupby("n").gap_greedy.mean()
ax.scatter(ref_ub.index, ref_ub.values, s=90, facecolors="none", edgecolors="tab:red", label="Hard: vs LP bound (n=500, 1000)")
ax.set_yscale("log"); ax.set_xscale("log")
ax.set_xlabel("n (log)"); ax.set_ylabel("Greedy optimality gap (%, log)")
ax.set_title("Greedy optimality gap vs n (Easy, Medium, Hard)")
ax.grid(True, alpha=.3, which="both"); ax.legend(fontsize=7, ncol=2)
fig.tight_layout(); fig.savefig("plot_greedy_gap.png"); plt.close(fig)

# ---------------------------------------------------------------- 3. largest n solved (exact algorithms)
limit = 10   # seconds used in results.csv
tl = df[df.status == "TIMEOUT"].time_sec.dropna().unique()
if len(tl): limit = int(tl[0])
lg = []
for level in ["Easy", "Medium", "Hard"]:
    row = {"level": level}
    for a in EXACT:
        s = df[(df.level == level) & (df.algorithm == a)]
        okn = s.groupby("n").status.apply(lambda x: (x == "OK").all())
        solved = list(okn[okn].index)
        row[a] = max(solved) if solved else "none"
    if level == "Hard":
        row["dynamic_prog_np (extra, numpy)"] = int(hard[hard.opt.notna()].n.max())
    lg.append(row)
lgdf = pd.DataFrame(lg).fillna("-")
with open("table_largest_n.md", "w") as f:
    f.write(f"# Largest n solved (all 5 seeds OK) with a time limit of {limit} s per run and a 512 MB DP memory guard\n\n")
    f.write("This is NOT the 30-minute limit of the assignment: re-run with `python knapsack.py --benchmark --time-limit 1800` to obtain it.\n\n")
    f.write(lgdf.to_markdown(index=False)); f.write("\n")
print(lgdf.to_string(index=False))

# ---------------------------------------------------------------- 4. adversarial family: gap -> 100 %
adv = []
for M in [2, 5, 10, 100, 1000, 10**4, 10**6]:
    w, v, W = [1, M], [2, M], M
    g, _ = k.greedy(w, v, W, False)
    gv, _ = k.greedy(w, v, W, True)
    opt, _ = k.dynamic_prog_1d(w, v, W)
    adv.append(dict(M=M, greedy=g, greedy_variant=gv, OPT=opt,
                    gap_greedy_pct=round((opt - g) / opt * 100, 4), gap_variant_pct=round((opt - gv) / opt * 100, 4)))
advdf = pd.DataFrame(adv)
advdf.to_csv("adversarial_greedy.csv", index=False)
with open("adversarial_greedy.md", "w") as f:
    f.write("# Adversarial family: items (w,v) = (1,2) and (M,M), capacity W = M\n\n")
    f.write(advdf.to_markdown(index=False)); f.write("\n")
print(advdf.to_string(index=False))
