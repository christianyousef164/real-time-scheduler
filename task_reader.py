from models import Task


def read_tasks(filename):

    tasks = []

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            offset, wcet, deadline, period = map(int, line.split(";"))

            if offset < 0 or wcet < 0 or deadline <= 0 or period <= 0:
                raise ValueError("Invalid task parameters")

            tasks.append(Task(len(tasks) + 1, offset, wcet, deadline, period))

    return tasks
