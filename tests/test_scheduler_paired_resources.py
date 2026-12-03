"""RESEARCH ONLY — NOT DEPLOYED. Original NULLADIT paired resource replication.

Base: 249fdda3c9b3dfb1061072916b348bca8d33ce34.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Reproduce: python -m unittest discover -s tests -p test_scheduler_paired_resources.py -v
Uses the existing scheduler resource fixture unchanged. Counterbalance condition
order within each workload, match seeds, warm up both conditions outside the
recorded trials, and retain each paired CPU/wall/p95 difference. No timing
threshold or significance claim: all trials share one runner and process.
No-cover is a synthetic control, not a change to the 25% ceiling.
No real traffic, identifiers, network calls, persistent state or new crypto.

Attribution: Python Software Foundation, Python documentation, "statistics —
Mathematical statistics functions" and "time — Time access and conversions"
(living library reference, consulted 2026-12-03, Python documentation):
https://docs.python.org/3/library/statistics.html
https://docs.python.org/3/library/time.html
These supply median and clock semantics; the paired experiment is original
NULLADIT research, not a result or recommendation of the Foundation.
"""
import json
import statistics
import unittest

import pelavium_v1 as pool
from test_scheduler_resource_baseline import percentile, workload

SEEDS = (101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157)


class PairedSchedulerResources(unittest.TestCase):
    def compare(self, groups):
        for cover in (False, True):
            workload(groups, 97, cover)
        pairs = []
        for index, seed in enumerate(SEEDS):
            order = (False, True) if index % 2 == 0 else (True, False)
            runs = {cover: workload(groups, seed, cover) for cover in order}
            for cover, run in runs.items():
                expected = {"genuine": groups * 6, "cover": groups * 2 if cover else 0}
                self.assertEqual(run["counts"], expected)
                self.assertEqual(run["bytes"], {k: v * pool.CELL_BYTES for k, v in expected.items()})
                self.assertEqual(len(run["samples_ns"]["genuine"]), expected["genuine"])
                self.assertEqual(len(run["samples_ns"]["cover"]), expected["cover"])
            self.assertEqual(runs[False]["bytes"]["genuine"], runs[True]["bytes"]["genuine"])
            self.assertEqual(3 * runs[True]["bytes"]["cover"], runs[True]["bytes"]["genuine"])
            pair = {"seed": seed, "cover_first": order[0]}
            for metric in ("cpu_ns", "wall_ns"):
                pair[metric + "_control"] = runs[False][metric]
                pair[metric + "_cover"] = runs[True][metric]
                pair[metric + "_delta"] = runs[True][metric] - runs[False][metric]
            p95 = {cover: percentile(run["samples_ns"]["genuine"], .95)
                   for cover, run in runs.items()}
            pair["genuine_p95_ns_delta"] = p95[True] - p95[False]
            pairs.append(pair)
        self.assertEqual(sum(p["cover_first"] for p in pairs), len(SEEDS) // 2)
        summary = {}
        for metric in ("cpu_ns_delta", "wall_ns_delta", "genuine_p95_ns_delta"):
            values = [p[metric] for p in pairs]
            summary[metric] = {
                "median": statistics.median(values), "min": min(values), "max": max(values),
                "cover_first_median": statistics.median(p[metric] for p in pairs if p["cover_first"]),
                "control_first_median": statistics.median(p[metric] for p in pairs if not p["cover_first"]),
            }
        print("PAIRED_RESOURCE " + json.dumps({"groups": groups, "pairs": pairs, "summary": summary}, sort_keys=True))

    def test_low_activity_counterbalanced(self):
        self.compare(4)

    def test_high_activity_counterbalanced(self):
        self.compare(48)
