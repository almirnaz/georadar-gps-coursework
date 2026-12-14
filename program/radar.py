"""Coursework 21: GPS alignment, experiments and a simple ML demo."""

import argparse
from pathlib import Path

from experiments import run_accuracy, run_search_benchmark
from moisture_demo import run_moisture
from radar_core import interpolate, lower_bound, nearest_trace


def show_control():
    times = [20, 50]
    points = [(4.0, 2.0), (10.0, 8.0)]
    print("CONTROL EXAMPLE")
    print("GPS time: 2 and 5 seconds; query: 3 seconds")
    print("right index:", lower_bound(times, 30))
    print("coordinates:", interpolate(times, points, 30))
    traces = list(range(0, 1201, 2))
    index = nearest_trace(traces, 283)
    print("nearest to 28.3 s: id=%d, time=%.1f s" %
          (index + 1, traces[index] / 10))


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    show_control()
    print("\nACCURACY")
    for row in run_accuracy(output):
        print("%s %s: RMSE=%.6f m, max=%.6f m" %
              (row["route"], row["scenario"],
               row["rmse_m"], row["max_m"]))
    print("\nLIBRARY COMPARISON")
    for size, name, median, minimum, maximum in run_search_benchmark(output):
        print("n=%d %s: median=%.4f us/query" % (size, name, median))
    print("\nSYNTHETIC MOISTURE DEMO")
    for key, value in run_moisture(output).items():
        print(key, "=", value)
    print("\nDone. Results:", output.resolve())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    run(parser.parse_args().output)
