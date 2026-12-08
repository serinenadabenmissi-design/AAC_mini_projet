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
- **Greedy Quality:** Runs in sub-millisecond time even at $n = 1000$, with low average optimality gaps ($< 1.3\%$) on random `Easy`/`Medium` instances.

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
├── mini_projet.ipynb        # Main Jupyter Notebook (algorithms, complexity, benchmark, plots)
├── results.csv              # Raw benchmark results (all levels, n values, and seeds)
├── plot_runtime_easy.png    # Runtime vs n — Easy level
├── plot_runtime_medium.png  # Runtime vs n — Medium level
├── plot_runtime_hard.png    # Runtime vs n — Hard level
├── plot_dp_vs_W.png         # DP runtime & peak memory vs W (1D vs 2D bytearray)
├── plot_greedy_gap.png      # Greedy optimality gap (%) vs n
└── README.md                # Project overview and usage guide
```

---

## Getting Started

### 1. Clone the Repository
```bash
git clone [https://github.com/serinenadabenmissi-design/AAC_mini_projet.git](https://github.com/serinenadabenmissi-design/AAC_mini_projet.git)
cd AAC_mini_projet
```

### 2. Install Dependencies
```bash
pip install numpy pandas matplotlib jupyter
```

### 3. Run the Notebook
```bash
jupyter notebook mini_projet.ipynb
```
Execute **Run All** to verify correctness, inspect the `main()` end-to-end timing breakdown, regenerate `results.csv`, and reproduce all five figures.

---

**Author:** [BENMISSI & RAMDANI]  
**Course:** Advanced Algorithms and Complexity — 2026