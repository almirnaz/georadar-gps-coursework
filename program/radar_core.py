"""Interpolation and search in a local coordinate system."""

import math
import random


def lower_bound(times, target):
    left, right = 0, len(times)
    while left < right:
        middle = (left + right) // 2
        if times[middle] < target:
            left = middle + 1
        else:
            right = middle
    return left


def nearest_trace(times, target, search=lower_bound):
    if not times:
        return None
    index = search(times, target)
    if index == 0:
        return 0
    if index == len(times):
        return index - 1
    before = target - times[index - 1]
    after = times[index] - target
    return index - 1 if before <= after else index


def validate_gps(times, points):
    if len(times) != len(points):
        raise ValueError("Different lengths of times and points")
    if any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError("GPS times must strictly increase")
    if not all(math.isfinite(t) for t in times):
        raise ValueError("GPS times must be finite")
    for point in points:
        if len(point) != 2 or not all(map(math.isfinite, point)):
            raise ValueError("Each point needs two finite coordinates")


def interpolate(times, points, target, search=lower_bound):
    index = search(times, target)
    if index < len(times) and times[index] == target:
        return points[index]
    if index == 0 or index == len(times):
        return None
    t0, t1 = times[index - 1], times[index]
    weight = (target - t0) / (t1 - t0)
    x0, y0 = points[index - 1]
    x1, y1 = points[index]
    return x0 + weight * (x1 - x0), y0 + weight * (y1 - y0)


def trajectory(tick, route="wave"):
    seconds = tick / 10
    if route == "line":
        return 1.2 * seconds, 0.4 * seconds
    if route == "turn":
        if seconds <= 45:
            return 1.2 * seconds, 0.0
        return 54.0, 1.2 * (seconds - 45)
    if route == "wave":
        return 1.2 * seconds, 8 * math.sin(seconds / 8)
    raise ValueError("Unknown route")


def make_gps(route="wave", scenario="baseline", seed=21):
    gps = list(range(0, 1201, 10))
    shuffled = gps[1:-1]
    random.Random(seed).shuffle(shuffled)
    removals = {
        "baseline": [],
        "random_12": shuffled[:12],
        "random_36": shuffled[:36],
        "gap_12": list(range(300, 420, 10)),
        "gap_36": list(range(300, 660, 10)),
    }
    if scenario not in removals:
        raise ValueError("Unknown scenario")
    removed = set(removals[scenario])
    times = [tick for tick in gps if tick not in removed]
    points = [trajectory(tick, route) for tick in times]
    validate_gps(times, points)
    return times, points


def accuracy_case(route="wave", scenario="baseline", seed=21):
    times, points = make_gps(route, scenario, seed)
    rows, errors = [], []
    for trace_id, tick in enumerate(range(0, 1201, 2), 1):
        truth = trajectory(tick, route)
        estimate = interpolate(times, points, tick)
        error = math.dist(truth, estimate)
        errors.append(error)
        rows.append((trace_id, tick / 10, *truth, *estimate, error))
    summary = {
        "route": route, "scenario": scenario, "seed": seed,
        "gps_count": len(times), "trace_count": len(rows),
        "max_gap_s": max(b-a for a, b in zip(times, times[1:])) / 10,
        "mean_m": sum(errors) / len(errors),
        "rmse_m": math.sqrt(sum(e*e for e in errors) / len(errors)),
        "max_m": max(errors),
    }
    return summary, rows
