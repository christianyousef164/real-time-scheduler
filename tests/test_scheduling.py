import unittest

from models import Task, Job
from scheduling import select_job


class SchedulingTests(unittest.TestCase):
    def setUp(self):
        self.job_a = Job(Task(1, 0, 4, 5, 8), 1)
        self.job_b = Job(Task(2, 3, 1, 3, 10), 1)
        self.job_a.execute(3)
        self.jobs = [self.job_a, self.job_b]

    def test_rm_priority(self):
        self.assertIs(select_job(self.jobs, "rm"), self.job_a)

    def test_dm_priority(self):
        self.assertIs(select_job(self.jobs, "dm"), self.job_b)

    def test_edf_priority(self):
        self.assertIs(select_job(self.jobs, "edf"), self.job_a)

    def test_empty_queue(self):
        self.assertIsNone(select_job([], "rm"))


if __name__ == "__main__":
    unittest.main()
