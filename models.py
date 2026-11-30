class Task:
    def __init__(self, task_id, offset, wcet, deadline, period):
        self.task_id = task_id
        self.offset = offset
        self.wcet = wcet
        self.deadline = deadline
        self.period = period

    def release_time(self, job_number):
        if job_number < 1:
            raise ValueError("Job number must start at 1")

        return self.offset + (job_number - 1) * self.period

    def absolute_deadline(self, job_number):
        return self.release_time(job_number) + self.deadline


class Job:
    def __init__(self, task, job_number):
        self.task = task
        self.job_number = job_number

        self.release = task.release_time(job_number)
        self.absolute_deadline = self.release + task.deadline

        self.remaining = task.wcet

    def execute(self, amount=1):
        if amount < 0:
            raise ValueError("Execution cannot be negative")

        if amount > self.remaining:
            raise ValueError("Not enough remaining work")

        self.remaining -= amount

    def is_complete(self):
        return self.remaining == 0
