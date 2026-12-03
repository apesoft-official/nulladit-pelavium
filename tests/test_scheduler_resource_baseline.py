"""RESEARCH ONLY — NOT DEPLOYED. Original NULLADIT synthetic resource fixture.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Python Software Foundation, Python documentation, "time — Time access and
conversions" and "tracemalloc — Trace memory allocations" (living technical
reference, consulted 2026-12-03): https://docs.python.org/3/library/time.html
and https://docs.python.org/3/library/tracemalloc.html. Clock and allocation
measurement semantics only; the workload and comparisons are original.
"""
import json
import math
import random
import time
import tracemalloc
import unittest

import pelavium_v1 as pool


def percentile(values, fraction):
    return sorted(values)[math.ceil(len(values) * fraction) - 1]


def workload(groups, seed, with_cover, measure_memory=False):
    rng = random.Random(seed)
    tokens = [i.to_bytes(32, "big") for i in range(8)]
    # All inputs are disposable fixture bytes; no crypto or live traffic.
    genuine = bytes(pool.CELL_BYTES)
    schedule = [(direction, group, tokens[(3 * group + i) % len(tokens)])
                for direction in pool.DIRECTIONS
                for group in range(groups) for i in range(3)]
    elapsed = {"genuine": [], "cover": []}
    counts = {"genuine": 0, "cover": 0}
    byte_counts = {"genuine": 0, "cover": 0}
    if measure_memory:
        tracemalloc.start()
    try:
        setup_start = time.perf_counter_ns()
        scheduler = pool.AccumulatedPoolScheduler(
            messaging_only=True,
            random_sources={d: random.Random(seed + i)
                            for i, d in enumerate(pool.DIRECTIONS)},
            random_bytes=rng.randbytes,
        )
        for token in tokens:
            scheduler.enroll_registered_wallet(token, now=0)
        setup_ns = time.perf_counter_ns() - setup_start
        cpu_start = time.process_time_ns()
        wall_start = time.perf_counter_ns()
        for idx, (direction, group, token) in enumerate(schedule):
            start = time.perf_counter_ns()
            cell = scheduler.emit_real(direction, token, genuine, now=group)
            elapsed["genuine"].append(time.perf_counter_ns() - start)
            counts["genuine"] += 1
            byte_counts["genuine"] += len(cell.serialized())
            if with_cover and idx % 3 == 2:
                start = time.perf_counter_ns()
                cell = scheduler.allocate_cover(direction, now=group)
                elapsed["cover"].append(time.perf_counter_ns() - start)
                counts["cover"] += 1
                byte_counts["cover"] += len(cell.serialized())
        wall_ns = time.perf_counter_ns() - wall_start
        cpu_ns = time.process_time_ns() - cpu_start
        peak_bytes = tracemalloc.get_traced_memory()[1] if measure_memory else None
        assert all(not scheduler._reward_authorizations[d] for d in pool.DIRECTIONS)
        assert all(scheduler.cover_share(d) == (.25 if with_cover else 0)
                   for d in pool.DIRECTIONS)
        return {"counts": counts, "bytes": byte_counts, "setup_ns": setup_ns,
                "wall_ns": wall_ns, "cpu_ns": cpu_ns, "peak_python_bytes": peak_bytes,
                "samples_ns": elapsed}
    finally:
        if measure_memory:
            tracemalloc.stop()


class SchedulerResourceBaseline(unittest.TestCase):
    def compare(self, groups):
        for with_cover in (False, True):
            # No-cover is a synthetic accounting control, not a policy setting.
            runs = [workload(groups, seed, with_cover) for seed in (11, 29, 47)]
            memory_run = workload(groups, 11, with_cover, measure_memory=True)
            expected = {"genuine": groups * 6, "cover": groups * 2 if with_cover else 0}
            for run in [*runs, memory_run]:
                self.assertEqual(run["counts"], expected)
                self.assertEqual(run["bytes"], {k: v * pool.CELL_BYTES for k, v in expected.items()})
            samples = {k: [n for run in runs for n in run["samples_ns"][k]]
                       for k in expected}
            result = {
                "groups_per_direction": groups, "cover_control": with_cover,
                "repeats": len(runs), "counts_per_run": expected,
                "bytes_per_run": runs[0]["bytes"],
                "setup_ns": [r["setup_ns"] for r in runs],
                "wall_ns": [r["wall_ns"] for r in runs],
                "cpu_ns": [r["cpu_ns"] for r in runs],
                "peak_python_bytes_separate_run": memory_run["peak_python_bytes"],
                "latency_ns": {k: {"n": len(v), "p50": percentile(v, .5),
                                    "p95": percentile(v, .95), "p99": percentile(v, .99)}
                               for k, v in samples.items() if v},
            }
            print("SCHEDULER_RESOURCE " + json.dumps(result, sort_keys=True))

    def test_low_activity_matched_application_accounting(self):
        self.compare(4)

    def test_high_activity_matched_application_accounting(self):
        self.compare(48)
