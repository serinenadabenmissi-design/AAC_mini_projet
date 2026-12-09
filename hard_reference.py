#!/usr/bin/env python3
"""
hard_reference.py -- reference values for the Hard level (where the pure-Python DP gives MEMOUT).

For every Hard instance (n in 100/200/500/1000, 5 seeds) it computes
  * greedy and greedy_variant values,
  * UB  = Dantzig (LP-relaxation) upper bound  (OPT <= UB, valid for every n),
  * OPT = exact optimum with the numpy int32 DP, only when it fits in memory/time (n <= 200 by default).
The greedy gap is (OPT - greedy)/OPT when OPT is known; otherwise (UB - greedy)/UB, which is an
upper bound on the true gap because OPT <= UB (so the real gap is at most that value).
Output: hard_reference.csv

Usage: python hard_reference.py [--max-exact-n 200]
"""
import argparse, csv, time
import knapsack as k

def main(max_exact_n):
    rows = []
    for n in k.LEVELS["Hard"]:
        for seed in k.SEEDS:
            w, v, W = k.generate(n, "Hard", seed)
            g, gi = k.greedy(w, v, W, False)
            gv, gvi = k.greedy(w, v, W, True)
            assert k.verify(w, v, W, g, gi) and k.verify(w, v, W, gv, gvi)
            ub = k.fractional_upper_bound(w, v, W)
            opt, t_dp = "", ""
            if n <= max_exact_n:
                t0 = time.perf_counter()
                opt, _ = k.dynamic_prog_np(w, v, W, mem_limit_mb=1500)
                t_dp = round(time.perf_counter() - t0, 3)
                assert g <= opt <= ub, (n, seed, g, opt, ub)
            rows.append(dict(n=n, seed=seed, W=W, greedy=g, greedy_variant=gv, upper_bound=ub,
                             opt=opt, dp_np_time_sec=t_dp,
                             gap_greedy_pct=(round((opt - g) / opt * 100, 4) if opt != "" else ""),
                             gap_vs_ub_pct=round((ub - g) / ub * 100, 4)))
            print(rows[-1], flush=True)
    with open("hard_reference.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader(); wr.writerows(rows)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--max-exact-n", type=int, default=200)
    main(ap.parse_args().max_exact_n)
