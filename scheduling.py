def rm_priority(job):
    return (job.task.period, job.task.task_id, job.job_number)


def dm_priority(job):
    return (job.task.deadline, job.task.task_id, job.job_number)


def edf_priority(job):
    return (job.absolute_deadline, job.release, job.task.task_id, job.job_number)


def select_job(jobs, algorithm):

    if len(jobs) == 0:
        return None

    if algorithm == "rm":
        return min(jobs, key=rm_priority)

    elif algorithm == "dm":
        return min(jobs, key=dm_priority)

    elif algorithm == "edf":
        return min(jobs, key=edf_priority)

    else:
        raise ValueError("Unknown scheduling algorithm")
