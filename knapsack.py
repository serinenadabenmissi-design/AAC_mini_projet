#!/usr/bin/env python3
"""
knapsack.py -- 0/1 Knapsack: five algorithms, instance generator, benchmark, CLI.

Course : Advanced Algorithms and Complexity (2026)
Authors: Benmissi Serine Nada & Ramdani Nourhane

Examples
--------
  python knapsack.py --level Easy --n 20 --seed 42                  # all algorithms
  python knapsack.py --level Medium --n 100 --algorithm dynamic_prog_1d
  python knapsack.py --level Hard --n 200 --algorithm greedy_variant
  python knapsack.py --benchmark --time-limit 1800 --out results.csv   # full benchmark
"""
import argparse
import csv
import math
import platform
import random
import statistics
import sys
import time
import tracemalloc
from bisect import bisect_right

import numpy as np

def generate(n, level, seed):
    random.seed(seed)
    weights = []
    values = []

    if level == "Easy":
        for _ in range(n):
            weights.append(random.randint(1, 50))
            values.append(random.randint(1, 100))
        rho = 0.5

    elif level == "Medium":
        for _ in range(n):
            w = random.randint(1, 1000)
            v = w + random.randint(0, 100)
            weights.append(w)
            values.append(v)
        rho = 0.3

    elif level == "Hard":
        for _ in range(n):
            w = random.randint(10000, 1000000)
            v = w + 1000
            weights.append(w)
            values.append(v)
        rho = 0.5

    else:
        raise ValueError("Invalid level")

    W = math.floor(rho * sum(weights))
    return weights, values, W


def verify(weights, values, W, best_value, chosen_items):
    if chosen_items is None:
        return True  # value-only DP

    total_w = sum(weights[i] for i in chosen_items)
    total_v = sum(values[i] for i in chosen_items)
    unique_ok = len(chosen_items) == len(set(chosen_items))
    return unique_ok and total_w <= W and total_v == best_value


def brute_force(weights, values, W, time_limit=1800):
    n = len(weights)
    deadline = time.perf_counter() + time_limit

    best_value = 0
    best_mask = 0
    current_weight = 0
    current_value = 0
    previous_gray = 0

    for k in range(1, 1 << n):
        if (k & 16383) == 0 and time.perf_counter() > deadline:
            raise TimeoutError()

        gray = k ^ (k >> 1)
        changed = gray ^ previous_gray
        i = changed.bit_length() - 1

        if gray & changed:
            current_weight += weights[i]
            current_value += values[i]
        else:
            current_weight -= weights[i]
            current_value -= values[i]

        if current_weight <= W and current_value > best_value:
            best_value = current_value
            best_mask = gray

        previous_gray = gray

    selected_items = [i for i in range(n) if best_mask & (1 << i)]
    return best_value, selected_items


def backtracking(weights, values, W, time_limit=1800):
    n = len(weights)
    deadline = time.perf_counter() + time_limit
    best_value = 0
    best_mask = 0
    steps = 0

    def dfs(i, current_w, current_val, mask):
        nonlocal best_value, best_mask, steps
        steps += 1
        if (steps & 16383) == 0 and time.perf_counter() > deadline:
            raise TimeoutError()

        if i == n:
            if current_val > best_value:
                best_value = current_val
                best_mask = mask
            return

        # Try taking item i (prune if capacity exceeded)
        if current_w + weights[i] <= W:
            dfs(i + 1, current_w + weights[i], current_val + values[i], mask | (1 << i))

        # Skip item i
        dfs(i + 1, current_w, current_val, mask)

    dfs(0, 0, 0, 0)
    selected_items = [i for i in range(n) if best_mask & (1 << i)]
    return best_value, selected_items


def generate_subsets(weights, values, W, deadline):
    subsets = [(0, 0, 0)]  # (weight, value, bitmask)

    for i in range(len(weights)):
        w, v = weights[i], values[i]
        bit = 1 << i
        new_subsets = []
        for idx, (sw, sv, sm) in enumerate(subsets):
            if (idx & 16383) == 0 and time.perf_counter() > deadline:
                raise TimeoutError()
            if sw + w <= W:
                new_subsets.append((sw + w, sv + v, sm | bit))
        subsets.extend(new_subsets)

    return subsets


def prune_subsets(subsets):
    # Sort by weight ascending, value descending so equal weights keep the best value
    subsets.sort(key=lambda x: (x[0], -x[1]))

    pruned = []
    max_value = -1
    for w, v, m in subsets:
        if v > max_value:
            pruned.append((w, v, m))
            max_value = v

    return pruned


def divide_and_conquer(weights, values, W, time_limit=1800):
    n = len(weights)
    mid = n // 2
    deadline = time.perf_counter() + time_limit

    left = generate_subsets(weights[:mid], values[:mid], W, deadline)
    right = prune_subsets(generate_subsets(weights[mid:], values[mid:], W, deadline))

    right_weights = [s[0] for s in right]

    best_value = 0
    best_left_mask = 0
    best_right_mask = 0

    for step, (lw, lv, lm) in enumerate(left):
        if (step & 16383) == 0 and time.perf_counter() > deadline:
            raise TimeoutError()

        remaining = W - lw
        idx = bisect_right(right_weights, remaining) - 1

        if idx >= 0:
            total_value = lv + right[idx][1]
            if total_value > best_value:
                best_value = total_value
                best_left_mask = lm
                best_right_mask = right[idx][2]

    selected_items = [i for i in range(mid) if best_left_mask & (1 << i)]
    selected_items += [mid + j for j in range(n - mid) if best_right_mask & (1 << j)]
    return best_value, selected_items


def greedy(weights, values, W, variant=False):
    n = len(weights)
    order = sorted(range(n), key=lambda i: values[i] / weights[i], reverse=True)

    cur_w = 0
    greedy_val = 0
    chosen = []

    for i in order:
        if cur_w + weights[i] <= W:
            cur_w += weights[i]
            greedy_val += values[i]
            chosen.append(i)

    if not variant:
        return greedy_val, sorted(chosen)

    # Variant: max(greedy solution, best single feasible item)
    best_single_val = -1
    best_single_idx = -1
    for i in range(n):
        if weights[i] <= W and values[i] > best_single_val:
            best_single_val = values[i]
            best_single_idx = i

    if best_single_val > greedy_val:
        return best_single_val, [best_single_idx]
    return greedy_val, sorted(chosen)


def dynamic_prog_1d(weights, values, W, mem_limit_mb=512, time_limit=1800):
    # Memory guard: ~40 bytes per Python int element
    if (W + 1) * 40 / (1024 * 1024) > mem_limit_mb:
        raise MemoryError("1D DP table exceeds memory limit")

    deadline = time.perf_counter() + time_limit
    dp = [0] * (W + 1)

    for w, v in zip(weights, values):
        if time.perf_counter() > deadline:
            raise TimeoutError()
        for c in range(W, w - 1, -1):
            if dp[c - w] + v > dp[c]:
                dp[c] = dp[c - w] + v

    return dp[W], None


def dynamic_prog(weights, values, W, mem_limit_mb=512, time_limit=1800):
    n = len(weights)
    # 1D dp array + n bytearrays (1 byte per cell instead of full int table)
    est_mb = ((W + 1) * 40 + n * (W + 1)) / (1024 * 1024)
    if est_mb > mem_limit_mb:
        raise MemoryError("2D DP reconstruction table exceeds memory limit")

    deadline = time.perf_counter() + time_limit
    dp = [0] * (W + 1)
    keep = [bytearray(W + 1) for _ in range(n)]

    for i in range(n):
        if time.perf_counter() > deadline:
            raise TimeoutError()
        w, v = weights[i], values[i]
        row = keep[i]
        for c in range(W, w - 1, -1):
            if dp[c - w] + v > dp[c]:
                dp[c] = dp[c - w] + v
                row[c] = 1

    # Reconstruct chosen items
    chosen = []
    c = W
    for i in range(n - 1, -1, -1):
        if keep[i][c]:
            chosen.append(i)
            c -= weights[i]
    chosen.reverse()

    return dp[W], chosen


def run_algo(name, weights, values, W, time_limit=1800, mem_limit_mb=512):
    def call():
        if name == "brute_force":
            return brute_force(weights, values, W, time_limit)
        if name == "backtracking":
            return backtracking(weights, values, W, time_limit)
        if name == "divide_and_conquer":
            return divide_and_conquer(weights, values, W, time_limit)
        if name == "greedy":
            return greedy(weights, values, W, variant=False)
        if name == "greedy_variant":
            return greedy(weights, values, W, variant=True)
        if name == "dynamic_prog":
            return dynamic_prog(weights, values, W, mem_limit_mb, time_limit)
        if name == "dynamic_prog_1d":
            return dynamic_prog_1d(weights, values, W, mem_limit_mb, time_limit)
        if name == "dynamic_prog_np":
            return dynamic_prog_np(weights, values, W, max(mem_limit_mb, 1500), time_limit)
        raise ValueError(name)

    try:
        t0 = time.perf_counter()
        val, items = call()
        elapsed = time.perf_counter() - t0

        # Repeat fast runs (< 1 s) and take the median
        if elapsed < 1.0:
            reps = 5 if elapsed < 0.05 else 3
            times = [elapsed]
            for _ in range(reps - 1):
                t0 = time.perf_counter()
                call()
                times.append(time.perf_counter() - t0)
            elapsed = statistics.median(times)

        # Measure peak memory cleanly
        if elapsed <= 0.5:
            tracemalloc.start()
            call()
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
        else:
            peak = (W + 1) * 40 + (len(weights) * (W + 1) if name == "dynamic_prog" else 0)

        return "OK", val, items, elapsed, peak

    except TimeoutError:
        return "TIMEOUT", None, None, time_limit, None
    except MemoryError:
        return "MEMOUT", None, None, None, None


# ---------------------------------------------------------------------------
# Extras used for the Hard level (reference values when exact DP is impossible)
# ---------------------------------------------------------------------------
def fractional_upper_bound(weights, values, W):
    """Dantzig bound: optimum of the LP relaxation, floored. OPT <= bound."""
    order = sorted(range(len(weights)), key=lambda i: values[i] / weights[i], reverse=True)
    cap, total = W, 0.0
    for i in order:
        if weights[i] <= cap:
            cap -= weights[i]
            total += values[i]
        else:
            total += values[i] * cap / weights[i]
            break
    return math.floor(total + 1e-9)


def dynamic_prog_np(weights, values, W, mem_limit_mb=1500, time_limit=1800):
    """1D DP vectorised with numpy (int32 array, O(W) memory, value only).

    Same recurrence as dynamic_prog_1d; each item is one vectorised sweep.
    The in-place update is safe because the right-hand side is evaluated
    into a temporary BEFORE it is written back (equivalent to W -> w_i order).
    Used to obtain the true optimum on Hard instances with n <= 200.
    """
    if sum(values) >= 2**31:
        raise MemoryError("values do not fit in int32")
    est_mb = 2 * (W + 1) * 4 / (1024 * 1024)          # dp + one temporary
    if est_mb > mem_limit_mb:
        raise MemoryError("numpy DP table exceeds memory limit")
    deadline = time.perf_counter() + time_limit
    dp = np.zeros(W + 1, dtype=np.int32)
    for w, v in zip(weights, values):
        if time.perf_counter() > deadline:
            raise TimeoutError()
        if w > W:
            continue
        cand = dp[:W + 1 - w] + np.int32(v)           # temporary (copy)
        np.maximum(dp[w:], cand, out=dp[w:])
    return int(dp[W]), None


ALGORITHMS = [
    "brute_force", "backtracking", "divide_and_conquer",
    "greedy", "greedy_variant", "dynamic_prog", "dynamic_prog_1d",
]
LEVELS = {
    "Easy": [10, 15, 20, 25, 30],
    "Medium": [35, 40, 50, 100, 200, 500],
    "Hard": [100, 200, 500, 1000],
}
SEEDS = [42, 101, 202, 303, 404]


def machine_info():
    ram = "unknown"
    try:
        import psutil  # optional
        ram = f"{psutil.virtual_memory().total / 2**30:.1f} GB"
    except Exception:
        try:
            with open("/proc/meminfo") as f:
                ram = f"{int(f.readline().split()[1]) / 2**20:.1f} GB"
        except Exception:
            pass
    return {
        "OS": f"{platform.system()} {platform.release()}",
        "CPU": platform.processor() or platform.machine(),
        "RAM": ram,
        "Python": platform.python_version(),
    }


def main(level="Easy", n=20, seed=42, algorithm="all", time_limit=30, mem_limit_mb=512):
    """Generate one instance, run the chosen algorithm(s), print value / size / time
    and the (a) generation, (b) execution, (c) verification+output breakdown."""
    t_start = time.perf_counter()

    # (a) instance generation
    t0 = time.perf_counter()
    weights, values, W = generate(n, level, seed)
    t_gen = time.perf_counter() - t0

    selected = ALGORITHMS if algorithm == "all" else [algorithm]

    # (b) algorithm execution
    t0 = time.perf_counter()
    results = []
    for name in selected:
        results.append((name, *run_algo(name, weights, values, W, time_limit, mem_limit_mb)))
    t_exec = time.perf_counter() - t0

    # (c) verification and output
    t0 = time.perf_counter()
    print(f"Instance: level={level}, n={n}, seed={seed}, W={W}")
    print(f"{'Algorithm':<20} {'Status':<8} {'Value':>12} {'Items':>6} {'Time (s)':>11} {'Peak KB':>10} {'Valid':>6}")
    print("-" * 80)
    for name, status, val, items, elapsed, peak in results:
        ok = verify(weights, values, W, val, items) if status == "OK" else False
        sz = len(items) if items is not None else "-"
        t_s = f"{elapsed:.6f}" if elapsed is not None else "-"
        m_s = f"{peak / 1024:.1f}" if peak is not None else "-"
        print(f"{name:<20} {status:<8} {str(val if val is not None else '-'):>12} {str(sz):>6} {t_s:>11} {m_s:>10} {str(ok):>6}")
    t_ver = time.perf_counter() - t0

    t_tot = time.perf_counter() - t_start
    print(f"\nTiming breakdown -> Generation: {t_gen*1000:.2f} ms ({100*t_gen/t_tot:.2f}%) | "
          f"Execution: {t_exec*1000:.2f} ms ({100*t_exec/t_tot:.2f}%) | "
          f"Verification & Output: {t_ver*1000:.2f} ms ({100*t_ver/t_tot:.2f}%)")
    return {"gen_ms": t_gen * 1000, "exec_ms": t_exec * 1000, "ver_ms": t_ver * 1000}


def run_benchmark(time_limit, mem_limit_mb, out_path, levels=None):
    """Full benchmark -> CSV (algorithm, level, n, seed, W, best_value, time_sec,
    peak_memory_bytes, status). After the first TIMEOUT of an algorithm on a level,
    larger n are recorded as TIMEOUT without running."""
    levels = levels or list(LEVELS)
    rows = []
    for level in levels:
        timed_out = set()
        for n in LEVELS[level]:
            for algo in ALGORITHMS:
                if algo in timed_out:
                    for seed in SEEDS:
                        _, _, W = generate(n, level, seed)
                        rows.append(dict(algorithm=algo, level=level, n=n, seed=seed, W=W, best_value="",
                                         time_sec="", peak_memory_bytes="", status="TIMEOUT"))
                    continue
                for idx, seed in enumerate(SEEDS):
                    w, v, W = generate(n, level, seed)
                    status, val, items, elapsed, peak = run_algo(algo, w, v, W, time_limit, mem_limit_mb)
                    if status == "OK":
                        assert verify(w, v, W, val, items), f"Infeasible: {algo} {level} n={n}"
                    rows.append(dict(
                        algorithm=algo, level=level, n=n, seed=seed, W=W,
                        best_value=val if val is not None else "",
                        time_sec=round(elapsed, 6) if elapsed is not None else "",
                        peak_memory_bytes=peak if peak is not None else "", status=status))
                    if status == "TIMEOUT":
                        timed_out.add(algo)
                        for rem in SEEDS[idx + 1:]:
                            _, _, W2 = generate(n, level, rem)
                            rows.append(dict(algorithm=algo, level=level, n=n, seed=rem, W=W2, best_value="",
                                             time_sec="", peak_memory_bytes="", status="TIMEOUT"))
                        break
                print(f"[{level} n={n}] {algo} done", flush=True)
    with open(out_path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["algorithm", "level", "n", "seed", "W", "best_value",
                                           "time_sec", "peak_memory_bytes", "status"])
        wr.writeheader()
        wr.writerows(rows)
    print(f"Saved {len(rows)} rows to {out_path}")


def _cli():
    p = argparse.ArgumentParser(description="0/1 Knapsack solvers + benchmark")
    p.add_argument("--level", default="Easy", choices=list(LEVELS))
    p.add_argument("--n", type=int, default=20)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--algorithm", default="all", choices=["all"] + ALGORITHMS + ["dynamic_prog_np"])
    p.add_argument("--time-limit", type=float, default=30, help="seconds per run (use 1800 for the official run)")
    p.add_argument("--mem-limit-mb", type=int, default=512)
    p.add_argument("--benchmark", action="store_true", help="run the full benchmark and write the CSV")
    p.add_argument("--out", default="results.csv")
    p.add_argument("--levels", nargs="*", choices=list(LEVELS), help="restrict the benchmark to some levels")
    a = p.parse_args()

    print("Machine:", machine_info())
    if a.benchmark:
        run_benchmark(a.time_limit, a.mem_limit_mb, a.out, a.levels)
    else:
        main(a.level, a.n, a.seed, a.algorithm, a.time_limit, a.mem_limit_mb)


if __name__ == "__main__":
    _cli()
