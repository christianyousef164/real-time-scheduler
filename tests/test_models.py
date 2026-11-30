import unittest

from models import Task, Job


class TaskAndJobTests(unittest.TestCase):
    def setUp(self):
        self.task = Task(1, 2, 3, 5, 6)

    def test_release_times(self):
        self.assertEqual(self.task.release_time(1), 2)
        self.assertEqual(self.task.release_time(2), 8)
        self.assertEqual(self.task.release_time(3), 14)

    def test_absolute_deadlines(self):
        self.assertEqual(self.task.absolute_deadline(1), 7)
        self.assertEqual(self.task.absolute_deadline(2), 13)

    def test_job_execution(self):
        job = Job(self.task, 2)
        self.assertEqual(job.release, 8)
        self.assertEqual(job.absolute_deadline, 13)
        self.assertEqual(job.remaining, 3)

        job.execute(2)
        self.assertEqual(job.remaining, 1)
        self.assertFalse(job.is_complete())

        job.execute(1)
        self.assertEqual(job.remaining, 0)
        self.assertTrue(job.is_complete())


if __name__ == "__main__":
    unittest.main()
