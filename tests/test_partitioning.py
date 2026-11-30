import unittest
from fractions import Fraction

from models import Task
from partitioning import partition, sort_tasks


class PartitioningTests(unittest.TestCase):
    def setUp(self):
        self.tasks = [
            Task(1, 0, 60, 100, 100),
            Task(2, 0, 50, 100, 100),
            Task(3, 0, 45, 100, 100),
            Task(4, 0, 5, 100, 100)
        ]

    def test_decreasing_order(self):
        ordered = sort_tasks(self.tasks, "du")
        self.assertEqual([task.task_id for task in ordered], [1, 2, 3, 4])

    def test_increasing_order(self):
        ordered = sort_tasks(self.tasks, "iu")
        self.assertEqual([task.task_id for task in ordered], [4, 3, 2, 1])

    def test_all_heuristics(self):
        expected = {
            ("ff", "du"): [[1, 4], [2, 3]],
            ("nf", "du"): [[1], [2, 3, 4]],
            ("bf", "du"): [[1], [2, 3, 4]],
            ("wf", "du"): [[1, 4], [2, 3]],
            ("ff", "iu"): [[4, 3, 2], [1]],
            ("nf", "iu"): [[4, 3, 2], [1]],
            ("bf", "iu"): [[4, 3, 2], [1]],
            ("wf", "iu"): None
        }

        for (heuristic, order), expected_result in expected.items():
            result = partition(self.tasks, 2, heuristic, order)

            if expected_result is None:
                self.assertIsNone(result)
            else:
                self.assertIsNotNone(result)
                ids = [[task.task_id for task in core] for core in result]
                self.assertEqual(ids, expected_result)

                for core in result:
                    load = sum(Fraction(task.wcet, task.period) for task in core)
                    self.assertLessEqual(load, 1)

    def test_next_fit_failure(self):
        tasks = [
            Task(1, 0, 60, 100, 100), Task(2, 0, 60, 100, 100),
            Task(3, 0, 40, 100, 100), Task(4, 0, 40, 100, 100)
        ]
        self.assertIsNotNone(partition(tasks, 2, "ff", "du"))
        self.assertIsNone(partition(tasks, 2, "nf", "du"))

    def test_overloaded_task(self):
        tasks = [Task(1, 0, 110, 100, 100)]
        self.assertIsNone(partition(tasks, 2, "ff", "du"))


if __name__ == "__main__":
    unittest.main()
