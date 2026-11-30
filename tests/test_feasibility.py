import unittest
from fractions import Fraction

from models import Task
from feasibility import (
    analyze, asynchronous_ftp_horizon, busy_period,
    ceil_div, hyperperiod, utilization
)


class FeasibilityTests(unittest.TestCase):
    def setUp(self):
        self.tasks = [Task(1, 0, 2, 4, 4), Task(2, 0, 3, 7, 7)]

    def test_utilization(self):
        self.assertEqual(utilization(self.tasks), Fraction(13, 14))

    def test_full_utilization(self):
        tasks = [Task(i, 0, 1, 10, 10) for i in range(1, 11)]
        self.assertEqual(utilization(tasks), 1)

    def test_hyperperiod(self):
        self.assertEqual(hyperperiod(self.tasks), 28)

    def test_ceiling_division(self):
        self.assertEqual(ceil_div(9, 4), 3)
        self.assertEqual(ceil_div(8, 4), 2)
        self.assertEqual(ceil_div(0, 4), 0)

    def test_busy_period(self):
        self.assertEqual(busy_period(self.tasks), 7)

    def test_overloaded_busy_period(self):
        tasks = [Task(1, 0, 3, 2, 2)]
        with self.assertRaises(ValueError):
            busy_period(tasks)

    def test_busy_period_with_offsets(self):
        tasks = [Task(1, 2, 1, 4, 4)]
        with self.assertRaises(ValueError):
            busy_period(tasks)


class AnalysisTests(unittest.TestCase):
    def test_rm_and_dm_decisions(self):
        tasks = [Task(1, 0, 2, 4, 4), Task(2, 0, 2, 2, 4)]
        self.assertEqual(analyze(tasks, "rm")[0], "unschedulable")
        self.assertEqual(analyze(tasks, "dm")[0], "schedulable")

    def test_necessary_conditions(self):
        overloaded = [Task(1, 0, 5, 10, 4)]
        impossible = [Task(1, 0, 3, 2, 10)]
        self.assertEqual(analyze(overloaded, "edf")[0], "unschedulable")
        self.assertEqual(analyze(impossible, "rm")[0], "unschedulable")

    def test_implicit_edf(self):
        tasks = [Task(1, 2, 1, 4, 4)]
        self.assertEqual(analyze(tasks, "edf")[0], "schedulable")

    def test_synchronous_arbitrary(self):
        tasks = [Task(1, 0, 2, 6, 4), Task(2, 0, 3, 10, 7)]
        for algorithm in ["rm", "dm", "edf"]:
            self.assertEqual(analyze(tasks, algorithm)[:2], ("simulate", 7))

    def test_synchronous_constrained_edf(self):
        tasks = [Task(1, 0, 2, 3, 4), Task(2, 0, 3, 6, 7)]
        self.assertEqual(analyze(tasks, "edf")[:2], ("simulate", 7))

    def test_asynchronous_ftp(self):
        tasks = [Task(1, 0, 2, 4, 4), Task(2, 2, 2, 2, 4)]
        self.assertEqual(analyze(tasks, "rm")[:2], ("simulate", 6))

        tasks = [Task(1, 2, 1, 2, 4)]
        self.assertEqual(analyze(tasks, "rm")[0], "schedulable")

    def test_asynchronous_edf(self):
        tasks = [Task(1, 0, 2, 4, 4), Task(2, 2, 2, 2, 4)]
        self.assertEqual(analyze(tasks, "edf")[:2], ("simulate", 10))

    def test_unsupported_ftp(self):
        tasks = [Task(1, 2, 1, 6, 4)]
        self.assertEqual(analyze(tasks, "rm")[0], "unsupported")
        self.assertEqual(analyze(tasks, "dm")[0], "unsupported")

    def test_shorter_ftp_horizon(self):
        tasks = [Task(i, 10 - i, 1, 1, 10) for i in range(1, 6)]
        self.assertEqual(asynchronous_ftp_horizon(tasks, "rm"), 29)


if __name__ == "__main__":
    unittest.main()
