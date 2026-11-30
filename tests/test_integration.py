import unittest
import subprocess
import sys
import tempfile
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1] / "project"


class IntegrationTests(unittest.TestCase):
    def run_project(self, contents, arguments):
        with tempfile.TemporaryDirectory() as directory:
            task_file = Path(directory) / "tasks.txt"
            task_file.write_text(contents)
            command = [sys.executable, str(PROJECT), str(task_file)] + arguments
            return subprocess.run(command, capture_output=True, text=True, timeout=10)

    def test_analytical_success(self):
        result = self.run_project("0;1;4;4\n", ["-a", "edf"])
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("Simulating", result.stdout)

    def test_partition_failure(self):
        result = self.run_project("0;6;10;10\n" * 3, ["-a", "edf", "-m", "2"])
        self.assertEqual(result.returncode, 1)

    def test_unsupported_model(self):
        result = self.run_project("2;1;6;4\n", ["-a", "rm"])
        self.assertEqual(result.returncode, 2)

    def test_analytical_failure(self):
        result = self.run_project("0;2;2;5\n" * 2, ["-a", "rm"])
        self.assertEqual(result.returncode, 3)
        self.assertNotIn("Simulating", result.stdout)

    def test_uniprocessor_overload(self):
        result = self.run_project("0;6;10;5\n", ["-a", "edf"])
        self.assertEqual(result.returncode, 3)

    def test_simulation_failure(self):
        result = self.run_project("0;2;2;5\n" * 2, ["-a", "edf"])
        self.assertEqual(result.returncode, 4)
        self.assertIn("Deadline missed", result.stdout)

    def test_simulation_success(self):
        result = self.run_project("0;1;2;4\n0;1;3;5\n", ["-a", "edf"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("Simulating", result.stdout)

    def test_processor_horizons(self):
        result = self.run_project("0;6;15;10\n2;6;15;10\n", ["-a", "edf", "-m", "2"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("Processor 1 - Tasks: [1]", result.stdout)
        self.assertIn("Processor 2 - Tasks: [2]", result.stdout)
        self.assertIn("Feasibility horizon: 6", result.stdout)
        self.assertIn("Feasibility horizon: 22", result.stdout)

    def test_duplicate_tasks(self):
        result = self.run_project("# Tasks\n\n0;1;5;5\n0;1;5;5\n", ["-a", "edf"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("Tasks: [1, 2]", result.stdout)

    def test_invalid_task_file(self):
        result = self.run_project("0;1;5\n", ["-a", "edf"])
        self.assertEqual(result.returncode, 5)


if __name__ == "__main__":
    unittest.main()
