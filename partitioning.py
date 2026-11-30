from fractions import Fraction


def task_utilization(task):

    if task.period <= 0 or task.wcet < 0:
        raise ValueError("Invalid task parameters")

    return Fraction(task.wcet, task.period)


def sort_tasks(tasks, sort_order):

    if sort_order == "du":
        return sorted(tasks, key=task_utilization, reverse=True)

    elif sort_order == "iu":
        return sorted(tasks, key=task_utilization)

    else:
        raise ValueError("Unknown sorting order")


def partition(tasks, number_of_processors, heuristic, sort_order):

    if number_of_processors <= 0:
        raise ValueError("Number of processors must be positive")

    if heuristic not in ["ff", "nf", "bf", "wf"]:
        raise ValueError("Unknown partitioning heuristic")

    ordered_tasks = sort_tasks(tasks, sort_order)

    processors = [[] for _ in range(number_of_processors)]

    loads = [Fraction(0) for _ in range(number_of_processors)]

    current_processor = 0

    for task in ordered_tasks:
        task_load = task_utilization(task)

        if task_load > 1:
            return None

        if heuristic in ["ff", "bf", "wf"]:
            eligible = [
                i for i in range(number_of_processors) if loads[i] + task_load <= 1
            ]

            if not eligible:
                return None

        # FIRST FIT

        if heuristic == "ff":
            chosen_processor = eligible[0]

        # BEST FIT

        elif heuristic == "bf":
            chosen_processor = max(eligible, key=lambda i: loads[i])

        # WORST FIT

        elif heuristic == "wf":
            chosen_processor = min(eligible, key=lambda i: loads[i])

        # NEXT FIT

        elif heuristic == "nf":
            if loads[current_processor] + task_load > 1:
                current_processor += 1

            if current_processor >= number_of_processors:
                return None

            chosen_processor = current_processor

        # ASSIGN TASK AND UPDATE LOAD

        processors[chosen_processor].append(task)

        loads[chosen_processor] += task_load

    return processors
