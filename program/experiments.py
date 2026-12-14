"""Reproducible accuracy and library-search comparisons."""

import csv
import math
import platform
import random
import statistics
import time
from bisect import bisect_left
from pathlib import Path

from radar_core import accuracy_case, lower_bound


def save_csv(path, headings, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(headings)
        writer.writerows(rows)


def run_accuracy(output):
    summaries = []
    for route in ("wave", "line", "turn"):
        for scenario in ("baseline", "random_12", "random_36",
                         "gap_12", "gap_36"):
            summary, rows = accuracy_case(route, scenario)
            summaries.append(summary)
            if route == "wave":
                save_csv(output / (scenario + "_estimates.csv"),
                         ("trace_id", "time_s", "true_x_m", "true_y_m",
                          "estimated_x_m", "estimated_y_m", "error_m"), rows)
    keys = list(summaries[0])
    save_csv(output / "accuracy.csv", keys,
             ([row[key] for key in keys] for row in summaries))
    repeats = []
    for seed in range(21, 41):
        summary, _ = accuracy_case("wave", "random_36", seed)
        repeats.append((seed, summary["max_gap_s"], summary["rmse_m"]))
    save_csv(output / "random_repeats.csv",
             ("seed", "max_gap_s", "rmse_m"), repeats)
    return summaries


def timed_search(search, times, queries):
    checksum = 0
    started = time.perf_counter_ns()
    for query in queries:
        checksum += search(times, query)
    elapsed = time.perf_counter_ns() - started
    return elapsed / 1000 / len(queries), checksum


def run_search_benchmark(output):
    rng = random.Random(210)
    raw, summary = [], []
    methods = {"own": lower_bound, "bisect": bisect_left}
    for size in (1000, 10000, 100000):
        times = list(range(0, 2 * size, 2))
        queries = [rng.randrange(-2, 2 * size + 2)
                   for _ in range(5000)]
        expected = [bisect_left(times, q) for q in queries]
        assert [lower_bound(times, q) for q in queries] == expected
        samples = {name: [] for name in methods}
        for search in methods.values():
            timed_search(search, times, queries)
        for repeat in range(1, 8):
            order = list(methods)
            rng.shuffle(order)
            for name in order:
                duration, checksum = timed_search(
                    methods[name], times, queries)
                assert checksum == sum(expected)
                samples[name].append(duration)
                raw.append((size, name, repeat, duration, checksum))
        for name, durations in samples.items():
            summary.append((size, name, statistics.median(durations),
                            min(durations), max(durations)))
    save_csv(output / "search_raw.csv",
             ("size", "method", "repeat", "us_per_query", "checksum"), raw)
    save_csv(output / "search_summary.csv",
             ("size", "method", "median_us", "min_us", "max_us"), summary)
    environment = (f"Python: {platform.python_version()}\n"
                   f"Platform: {platform.platform()}\n"
                   "Queries: 5000; repeats: 7; seed: 210\n"
                   "Timer: perf_counter_ns; input generation excluded\n")
    (output / "environment.txt").write_text(environment, encoding="utf-8")
    return summary
