import unittest

from models import Task
from simulator import simulate


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.tasks = [Task(1, 0, 4, 5, 8), Task(2, 3, 1, 3, 10)]

    def test_rm_schedule(self):
        schedule, missed = simulate(self.tasks, "rm", 8)
        self.assertIsNone(missed)
        self.assertEqual(schedule, [
            (0, 3, 1, 1), (3, 4, 1, 1),
            (4, 5, 2, 1), (5, 8, None, None)
        ])

    def test_dm_preemption(self):
        schedule, missed = simulate(self.tasks, "dm", 8)
        self.assertIsNone(missed)
        self.assertEqual(schedule, [
            (0, 3, 1, 1), (3, 4, 2, 1),
            (4, 5, 1, 1), (5, 8, None, None)
        ])

    def test_edf_schedule(self):
        schedule, missed = simulate(self.tasks, "edf", 8)
        self.assertIsNone(missed)
        self.assertEqual(schedule, [
            (0, 3, 1, 1), (3, 4, 1, 1),
            (4, 5, 2, 1), (5, 8, None, None)
        ])

    def test_miss_at_horizon(self):
        task = Task(1, 0, 3, 2, 10)
        schedule, missed = simulate([task], "rm", 2)
        self.assertEqual(schedule, [(0, 2, 1, 1)])
        self.assertIsNotNone(missed)
        self.assertEqual(missed.absolute_deadline, 2)

    def test_completion_at_deadline(self):
        task = Task(1, 0, 2, 2, 5)
        schedule, missed = simulate([task], "rm", 2)
        self.assertIsNone(missed)
        self.assertEqual(schedule, [(0, 2, 1, 1)])

    def test_idle_interval(self):
        task = Task(1, 5, 1, 2, 10)
        schedule, missed = simulate([task], "rm", 6)
        self.assertIsNone(missed)
        self.assertEqual(schedule, [(0, 5, None, None), (5, 6, 1, 1)])

    def test_waiting_job_miss(self):
        tasks = [Task(1, 0, 5, 10, 4), Task(2, 0, 1, 3, 10)]
        schedule, missed = simulate(tasks, "rm", 8)
        self.assertEqual(schedule, [(0, 3, 1, 1)])
        self.assertIsNotNone(missed)
        self.assertEqual(missed.task.task_id, 2)

    def test_overlapping_jobs_fifo(self):
        tasks = [Task(1, 0, 2, 5, 5), Task(2, 0, 4, 9, 7)]
        expected = [
            (0, 2, 1, 1), (2, 5, 2, 1), (5, 7, 1, 2),
            (7, 8, 2, 1), (8, 10, 2, 2), (10, 12, 1, 3),
            (12, 14, 2, 2)
        ]
        for algorithm in ["rm", "dm"]:
            schedule, missed = simulate(tasks, algorithm, 14)
            self.assertIsNone(missed)
            self.assertEqual(schedule, expected)


if __name__ == "__main__":
    unittest.main()
