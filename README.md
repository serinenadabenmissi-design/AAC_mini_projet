# 0/1 Knapsack Problem — Algorithms, Complexity, and Experiments

**Course:** Advanced Algorithms and Complexity  
**Author:** [Benmissi & Ramdani]  
**Language:** Python 3 (Jupyter Notebook)  

---

## Project Structure

```text
AAC_mini_projet/
├── mini_projet.ipynb        # Main notebook (algorithms, complexity analysis, benchmark, plots)
├── results.csv              # Experimental benchmark results (5 seeds per (n, level))
├── plot_runtime_easy.png    # Runtime vs n — Easy level (log scale)
├── plot_runtime_medium.png  # Runtime vs n — Medium level (log scale)
├── plot_runtime_hard.png    # Runtime vs n — Hard level (log scale)
├── plot_dp_vs_W.png         # DP runtime & peak memory vs capacity W (fixed n = 100)
├── plot_greedy_gap.png      # Greedy optimality gap (%) vs n
└── README.md                # Project documentation and run instructions
```

---

## Requirements

- **Python 3.9+**
- Required libraries:
  ```bash
  pip install numpy pandas matplotlib jupyter
  ```

---

## Implemented Algorithms

All algorithms are implemented in `mini_projet.ipynb` and verified for feasibility via `verify()` (valid unique indices, total weight $\le W$, exact value match). Every solver returns `(best_value, chosen_items)` as sorted 0-based indices, except `dynamic_prog_1d`, which returns `(best_value, None)` for pure $O(W)$ memory comparison:

1. **`brute_force`** — Exhaustive search using Gray code with $O(1)$ incremental weight and value updates ($\Theta(2^n)$ time, $O(n)$ space).
2. **`backtracking`** — Recursive DFS using bitmasks (no list copying), pruning strictly on capacity overflow ($O(2^n)$ worst-case time, $O(n)$ stack space).
3. **`divide_and_conquer`** — Meet-in-the-Middle with incremental subset enumeration, dominance pruning sorted by `(weight, -value)`, and binary search via `bisect_right` ($O(n \cdot 2^{n/2})$ time, $O(2^{n/2})$ space).
4. **`greedy` / `greedy_variant`** — Sorts items once by $v_i / w_i$ descending ($\Theta(n \log n)$ time, $O(n)$ space); includes the `max(greedy, best_single)` 2-approximation variant.
5. **`dynamic_prog_1d` & `dynamic_prog`** — Space-optimized 1D DP ($O(W)$ memory, value only) and 2D compact `bytearray` DP ($O(nW)$ bytes, full item reconstruction) with an upfront `MEMOUT` guard.

---

## How to Run

1. Open the notebook:
   ```bash
   jupyter notebook mini_projet.ipynb
   ```
   *(Or open `mini_projet.ipynb` directly in VS Code with the Jupyter extension.)*

2. Execute **Run All** to:
   - Verify that all exact algorithms agree (0 mismatches) on the **Easy** level.
   - Display the end-to-end `main()` timing breakdown (instance generation, algorithm execution, verification & output).
   - Run the full benchmark across all levels (`Easy`, `Medium`, `Hard`) and 5 fixed seeds (`42, 101, 202, 303, 404`) and export `results.csv`.
   - Generate and save all five figures (`.png`) in the project root.

> **Note on Time Limit:** In Section 8 of `mini_projet.ipynb`, set `TIME_LIMIT = 1800` (30 minutes) for the full protocol run, or a smaller value (e.g., `10` seconds) for a quick test run.