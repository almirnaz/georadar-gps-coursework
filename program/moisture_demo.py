"""A synthetic regression example; not a physical radar model."""

import math
import random

from experiments import save_csv
from radar_core import interpolate, lower_bound, make_gps


def training_samples(count, seed):
    rng = random.Random(seed)
    pairs = []
    for _ in range(count):
        moisture = rng.uniform(10, 35)
        feature = 2 + 0.6 * moisture + rng.uniform(-0.3, 0.3)
        pairs.append((feature, moisture))
    return pairs


def fit_linear(pairs):
    if len(pairs) < 2:
        raise ValueError("At least two samples required")
    mean_x = sum(x for x, y in pairs) / len(pairs)
    mean_y = sum(y for x, y in pairs) / len(pairs)
    denominator = sum((x-mean_x)**2 for x, y in pairs)
    if denominator == 0:
        raise ValueError("Feature values must differ")
    numerator = sum((x-mean_x)*(y-mean_y) for x, y in pairs)
    slope = numerator / denominator
    intercept = mean_y - slope * mean_x
    return slope, intercept


def run_moisture(output):
    train = training_samples(80, 2100)
    validation = training_samples(40, 2101)
    slope, intercept = fit_linear(train)
    squared_errors = [(slope*x + intercept-y)**2
                      for x, y in validation]
    validation_rmse = math.sqrt(sum(squared_errors) / len(validation))
    times, points = make_gps("wave", "gap_36")
    rng = random.Random(2102)
    rows = []
    for trace_id, tick in enumerate(range(0, 1201, 2), 1):
        true_moisture = 20 + 5 * math.sin(tick / 200)
        feature = 2 + 0.6 * true_moisture + rng.uniform(-0.3, 0.3)
        prediction = slope * feature + intercept
        x, y = interpolate(times, points, tick)
        index = lower_bound(times, tick)
        exact = index < len(times) and times[index] == tick
        gap = 0.0 if exact else (times[index]-times[index-1]) / 10
        flag = "check_position" if gap > 5 else "normal"
        rows.append((trace_id, tick / 10, feature, prediction,
                     x, y, gap, flag))
    save_csv(output / "moisture_map.csv",
             ("trace_id", "time_s", "feature", "predicted_moisture",
              "x_m", "y_m", "gps_gap_s", "position_flag"), rows)
    save_csv(output / "training.csv", ("feature", "moisture"), train)
    save_csv(output / "validation.csv", ("feature", "moisture"), validation)
    result = {"train_count": 80, "validation_count": 40,
              "slope": slope, "intercept": intercept,
              "validation_rmse_pp": validation_rmse,
              "mapped_count": len(rows),
              "flagged_count": sum(row[-1] != "normal" for row in rows)}
    save_csv(output / "moisture_summary.csv", result.keys(), [result.values()])
    return result
