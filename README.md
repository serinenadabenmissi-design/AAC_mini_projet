# 0/1 Knapsack Problem — Algorithms, Complexity & Experimental Study

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![Course](https://img.shields.io/badge/Course-Advanced%20Algorithms%20%26%20Complexity-brightgreen)

An experimental and theoretical study of **five classical algorithms** for the **0/1 Knapsack Problem**, evaluating their runtime scaling, memory footprint, and solution quality across instances of increasing difficulty (`Easy`, `Medium`, `Hard`).

---

## Problem Formulation

Given $n$ items with integer weights $w_i > 0$, values $v_i > 0$, and a knapsack capacity $W$:

$$\max_{x \in \{0,1\}^n} \sum_{i=1}^{n} v_i x_i \quad \text{subject to} \quad \sum_{i=1}^{n} w_i x_i \le W$$

Every solver returns `(best_value, chosen_items)` and is automatically checked for feasibility via `verify()` (unique valid indices, $\sum w_i \le W$, and exact value match).

---

## Implemented Algorithms

| Algorithm | Strategy | Time Complexity | Space Complexity | Exact? | Key Implementation Detail |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`brute_force`** | Exhaustive search | $\Theta(2^n)$ | $O(n)$ | Yes | Gray code iteration with $O(1)$ incremental weight/value updates |
| **`backtracking`** | DFS + feasibility pruning | $O(2^n)$ | $O(n)$ | Yes | Bitmask state tracking (zero list copying), prunes on $w > W$ |
| **`divide_and_conquer`** | Meet-in-the-Middle | $O(n \cdot 2^{n/2})$ | $O(2^{n/2})$ | Yes | Incremental half-enumeration, Pareto dominance pruning `(w, -v)`, `bisect_right` |
| **`greedy` / `greedy_variant`** | Ratio rule ($v_i / w_i$) | $\Theta(n \log n)$ | $O(n)$ | No | Single sort by ratio + `max(greedy, best_single)` $\frac{1}{2}$-approx variant |
| **`dynamic_prog_1d`** | 1D DP (value only) | $\Theta(nW)$ | $\Theta(W)$ | Yes | Backward capacity sweep ($W \to w_i$), returns `(best_value, None)` |
| **`dynamic_prog`** | 2D DP (reconstruction) | $\Theta(nW)$ | $\Theta(nW)$ | Yes | Compact `bytearray` decision table (1 byte/cell) + upfront `MEMOUT` guard |

---

## Benchmark Design & Protocol

Instances are generated deterministically via `generate(n, level, seed)` using capacity $W = \lfloor \rho \sum w_i \rfloor$ across **5 fixed seeds** (`42, 101, 202, 303, 404`):

| Level | $n$ Values | Weights & Values Distribution | $\rho$ | Purpose |
| :--- | :--- | :--- | :---: | :--- |
| **Easy** | `10, 15, 20, 25, 30` | $w_i \in [1, 50],\; v_i \in [1, 100]$ (independent) | `0.5` | All 5 algorithms run; cross-check exact optimality |
| **Medium** | `35, 40, 50, 100, 200, 500` | $w_i \in [1, 1000],\; v_i = w_i + U(0, 100)$ (weakly correlated) | `0.3` | Exponential methods time out; DP and Greedy dominate |
| **Hard** | `100, 200, 500, 1000` | $w_i \in [10^4, 10^6],\; v_i = w_i + 1000$ (strongly correlated) | `0.5` | Huge $W$ triggers DP `MEMOUT` (pseudo-polynomial limit) |

**Measurement Protocol:**
- **Timing:** `time.perf_counter()` with median over repeated runs for fast executions ($< 1\text{ s}$).
- **Memory:** Peak heap tracked via `tracemalloc`, with an explicit `MEMOUT` guard before allocating large DP tables.
- **Timeouts:** Enforced per run (configurable up to `1800 s` / 30 min); after the first `TIMEOUT` on a level, larger $n$ values are recorded as `TIMEOUT`.

---

## Key Experimental Highlights

- **Correctness Verification:** **0 mismatches** across all 25 `Easy` instances — every exact algorithm (`brute_force`, `backtracking`, `divide_and_conquer`, `dynamic_prog`, `dynamic_prog_1d`) returned identical optimal values and feasible item sets.
- **Exponential vs. Meet-in-the-Middle:** `divide_and_conquer` scales cleanly to $n = 30\text{–}35$ where $O(2^n)$ methods stall, matching the theoretical $\sim 2^{n/2}$ speedup.
- **Pseudo-Polynomial Limit of DP:** Fixing $n = 100$ and scaling $W$ yields a log-log runtime slope of $\approx 1.05$ (theory: $1.00$), confirming $\Theta(nW)$ scaling — and explaining why `Hard` instances ($W \sim 10^7\text{–}10^8$) defeat DP via `MEMOUT`.
- **Greedy Quality:** Runs in about 1-2 ms at $n = 1000$ (1.49 ms mean on `Hard`), with low mean optimality gaps ($< 1.3\%$ on `Easy`/`Medium`, $\le 0.83\%$ mean on `Hard`; max 1.54%). `max(greedy, best single)` never improved the 75 random instances, but it fixes the adversarial family (gap 99.9998% -> 0%, see `adversarial_greedy.md`).
- **Hard level reference values:** the pure-Python DP gives `MEMOUT` (512 MB guard), so `hard_reference.py` adds a numpy `int32` 1D DP (`dynamic_prog_np`) giving the true optimum for $n \le 200$, plus the LP (Dantzig) upper bound for every $n$ (used for $n = 500, 1000$).

---

## Visual Results

### Runtime Scaling (Log Scale)
| Easy Level | Medium Level |
| :---: | :---: |
| ![Easy Runtime](plot_runtime_easy.png) | ![Medium Runtime](plot_runtime_medium.png) |

| Hard Level | Greedy Optimality Gap |
| :---: | :---: |
| ![Hard Runtime](plot_runtime_hard.png) | ![Greedy Gap](plot_greedy_gap.png) |

### Dynamic Programming: Runtime & Memory vs. Capacity $W$ ($n = 100$)
![DP vs W](plot_dp_vs_W.png)

---

## Repository Structure

```text
AAC_mini_projet/
├── knapsack.py                      # Source code: 5 algorithms, generate(), verify(), main() CLI, benchmark
├── mini_projet.ipynb                # Same code + experiments in notebook form
├── hard_reference.py                # Exact (numpy DP, n<=200) and LP-bound references for the Hard level
├── analysis.py                      # Builds tables (mean/min/max), gap table, largest-n table, gap plot
├── results.csv                      # Raw benchmark (525 rows; 10 s time limit, Windows 11)
├── hard_reference.csv               # Hard level: greedy, variant, LP upper bound, exact OPT (n<=200)
├── tables_runtime_mean_min_max.md   # Runtime tables: mean [min - max] per level / n / algorithm
├── tables_greedy_gap.md             # Greedy gap, Easy + Medium + Hard
├── table_largest_n.md               # Largest n solved (with the time limit actually used)
├── adversarial_greedy.md            # Family (1,2),(M,M), W=M: gap -> 100 %, variant fixes it
├── plot_runtime_{easy,medium,hard}.png
├── plot_dp_vs_W.png
├── plot_greedy_gap.png              # Easy, Medium and Hard (log-log)
├── 0_1 Knapsack Problem — FINAL REPORT.pdf # 10-page integrated final report
└── archive/                         # original 9-page report (kept for reference only)
├── REPORT_ADDENDUM.md               # Source of the integrated corrections
└── README.md
```

---

## Getting Started

```bash
git clone https://github.com/serinenadabenmissi-design/AAC_mini_projet.git
cd AAC_mini_projet
pip install numpy pandas matplotlib tabulate jupyter
```

### Run one instance (`main()`: generation / execution / verification timing)
```bash
python knapsack.py --level Easy   --n 20  --seed 42                     # all algorithms
python knapsack.py --level Medium --n 100 --algorithm dynamic_prog_1d
python knapsack.py --level Hard   --n 200 --algorithm greedy_variant
python knapsack.py --level Hard   --n 100 --algorithm dynamic_prog_np --mem-limit-mb 1500
```
Options: `--level {Easy,Medium,Hard}`, `--n`, `--seed`, `--algorithm`, `--time-limit` (seconds), `--mem-limit-mb`.

### Full benchmark -> `results.csv`
```bash
python knapsack.py --benchmark --time-limit 10   --out results.csv   # quick run (what is in this repo)
python knapsack.py --benchmark --time-limit 1800 --out results.csv   # official 30-minute run (can take many hours)
python hard_reference.py                                              # ~2 min, writes hard_reference.csv
python analysis.py                                                    # tables + gap plot
```
The notebook (`jupyter notebook mini_projet.ipynb`, *Run All*) reproduces the same results and the other figures.

---

**Author:** BENMISSI Serine Nada & RAMDANI Nourhane  
**Course:** Advanced Algorithms and Complexity — 2026

## Final submission notes

- **Final report:** `0_1 Knapsack Problem — FINAL REPORT.pdf` (10 pages). It integrates the corrections and supplemental results from `REPORT_ADDENDUM.md`.
- The submitted `results.csv` uses a **10 s per-run timeout**, not the assignment's 1800 s limit. The code supports the official 1800 s run with `--time-limit 1800`.
- Machine: Windows 11, 16 GB RAM, Python 3.14.8; hardware and the 10 s limit are stated in Section 4 and on page 10 of the report.
- `tables_runtime_mean_min_max.*`, `tables_greedy_gap.*`, `table_largest_n.md`, and `adversarial_greedy.*` contain the detailed generated results.
