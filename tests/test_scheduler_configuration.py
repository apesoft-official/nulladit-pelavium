"""Synthetic-only scheduler configuration regression."""
import random
import unittest

from pelavium_v1 import AccumulatedPoolScheduler


class FalseyByteSource:
    def __bool__(self):
        return False

    def __call__(self, size):
        return bytes(size)


class SchedulerConfigurationTests(unittest.TestCase):
    def test_invalid_explicit_sources_are_not_silently_defaulted(self):
        for value in ({}, [], False, 0, "", {"outbound": random.Random(1)},
                      {"outbound": object(), "inbound": random.Random(2)}):
            with self.subTest(value=repr(value)):
                with self.assertRaises(ValueError):
                    AccumulatedPoolScheduler(random_sources=value)
        for name in ("random_bytes", "authorization_bytes", "retirement_bytes"):
            for value in (False, 0, "", [], object()):
                with self.subTest(name=name, value=repr(value)):
                    with self.assertRaises(ValueError):
                        AccumulatedPoolScheduler(**{name: value})

    def test_explicit_callable_is_preserved_and_mapping_is_copied(self):
        source = FalseyByteSource()
        choices = {"outbound": random.Random(1), "inbound": random.Random(2)}
        original = choices["outbound"]
        scheduler = AccumulatedPoolScheduler(
            random_sources=choices, random_bytes=source,
            authorization_bytes=source, retirement_bytes=source,
        )
        self.assertIs(scheduler.random_bytes, source)
        self.assertIs(scheduler.authorization_bytes, source)
        self.assertIs(scheduler.retirement_bytes, source)
        choices["outbound"] = choices["inbound"]
        self.assertIs(scheduler.random_sources["outbound"], original)
        self.assertIsNot(scheduler.random_sources["outbound"],
                         scheduler.random_sources["inbound"])
        default = AccumulatedPoolScheduler()
        self.assertIsNot(default.random_sources["outbound"],
                         default.random_sources["inbound"])
