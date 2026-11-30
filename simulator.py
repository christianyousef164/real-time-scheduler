from models import Job
from scheduling import select_job


def release_new_jobs(tasks, jobs, next_job_numbers, current_time):

    for task in tasks:
        job_number = next_job_numbers[task.task_id]

        if current_time == task.release_time(job_number):
            new_job = Job(task, job_number)

            if not new_job.is_complete():
                jobs.append(new_job)

            next_job_numbers[task.task_id] += 1


def find_missed_job(jobs, current_time):

    for job in jobs:
        if job.remaining > 0 and current_time >= job.absolute_deadline:
            return job

    return None


def simulate(tasks, algorithm, horizon):

    if horizon < 0:
        raise ValueError("Invalid simulation horizon")

    if algorithm not in ["rm", "dm", "edf"]:
        raise ValueError("Unknown scheduling algorithm")

    jobs = []
    schedule = []
    next_job_numbers = {}
    current_time = 0

    for task in tasks:
        if task.task_id in next_job_numbers:
            raise ValueError("Task IDs must be unique")

        next_job_numbers[task.task_id] = 1

    while current_time < horizon:
        release_new_jobs(tasks, jobs, next_job_numbers, current_time)

        missed_job = find_missed_job(jobs, current_time)

        if missed_job is not None:
            return schedule, missed_job

        selected_job = select_job(jobs, algorithm)

        next_release = min(
            [task.release_time(next_job_numbers[task.task_id]) for task in tasks],
            default=horizon,
        )

        next_deadline = min([job.absolute_deadline for job in jobs], default=horizon)

        next_completion = horizon

        if selected_job is not None:
            next_completion = current_time + selected_job.remaining

        next_event = min(next_release, next_completion, next_deadline, horizon)

        time_step = next_event - current_time

        if time_step <= 0:
            raise RuntimeError("Simulation cannot advance")

        if selected_job is None:
            schedule.append((current_time, next_event, None, None))

        else:
            schedule.append(
                (
                    current_time,
                    next_event,
                    selected_job.task.task_id,
                    selected_job.job_number,
                )
            )

            selected_job.execute(time_step)

            if selected_job.is_complete():
                jobs.remove(selected_job)

        current_time = next_event

    missed_job = find_missed_job(jobs, current_time)

    return schedule, missed_job
