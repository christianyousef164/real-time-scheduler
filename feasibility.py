from fractions import Fraction
from math import lcm


def utilization(tasks):
    return sum(Fraction(task.wcet, task.period) for task in tasks)


def hyperperiod(tasks):

    period = 1

    for task in tasks:
        period = lcm(period, task.period)

    return period


def ceil_div(a, b):
    return (a + b - 1) // b


def busy_period(tasks):

    if any(task.offset != 0 for task in tasks):
        raise ValueError("Busy-period formula requires zero offsets")

    if utilization(tasks) > 1:
        raise ValueError("Processor is overloaded")

    w = sum(task.wcet for task in tasks)

    while True:
        next_w = sum(ceil_div(w, task.period) * task.wcet for task in tasks)

        if next_w == w:
            return w

        w = next_w


def order_tasks(tasks, algorithm):

    if algorithm == "rm":
        return sorted(tasks, key=lambda task: (task.period, task.task_id))

    if algorithm == "dm":
        return sorted(tasks, key=lambda task: (task.deadline, task.task_id))

    raise ValueError("Expected RM or DM")


def response_time_test(tasks, algorithm):

    ordered = order_tasks(tasks, algorithm)

    for i, task in enumerate(ordered):
        higher_priority = ordered[:i]

        w = task.wcet

        while True:
            if w > task.deadline:
                return False

            next_w = task.wcet + sum(
                ceil_div(w, other.period) * other.wcet for other in higher_priority
            )

            if next_w == w:
                break

            w = next_w

    return True


def asynchronous_ftp_horizon(tasks, algorithm):

    ordered = order_tasks(tasks, algorithm)

    s = 0

    for task in ordered:
        gap = max(0, s - task.offset)
        periods_to_skip = ceil_div(gap, task.period)
        s = task.offset + periods_to_skip * task.period
    p = hyperperiod(tasks)
    max_offset = max(task.offset for task in tasks)

    return min(s + p, max_offset + 2 * p)


def analyze(tasks, algorithm):

    if algorithm not in ["rm", "dm", "edf"]:
        raise ValueError("Unknown scheduling algorithm")

    if not tasks:
        return "schedulable", None, "Empty processor"

    synchronous = all(task.offset == 0 for task in tasks)
    implicit = all(task.deadline == task.period for task in tasks)
    constrained = all(task.deadline <= task.period for task in tasks)

    if algorithm in ["rm", "dm"]:
        if not synchronous and not constrained:
            return "unsupported", None, "Asynchronous arbitrary FTP"

    u = utilization(tasks)

    if u > 1:
        return "unschedulable", None, "Utilization exceeds 1"

    if any(task.wcet > task.deadline for task in tasks):
        return "unschedulable", None, "WCET exceeds deadline"

    if u == 0:
        return "schedulable", None, "No execution required"

    # EDF

    if algorithm == "edf":
        # Synchronous + Implicit
        if synchronous and implicit:
            return "schedulable", None, "EDF utilization test"

        # Synchronous + Constrained or Arbitrary
        elif synchronous and constrained or synchronous and not constrained:
            return "simulate", busy_period(tasks), "First busy period L"

        # Asynchronous + Implicit
        elif not synchronous and implicit:
            return "schedulable", None, "EDF utilization test"

        # Asynchronous + Constrained
        elif not synchronous and constrained:
            horizon = max(task.offset for task in tasks) + 2 * hyperperiod(tasks)
            return "simulate", horizon, "Asynchronous EDF interval"

        # Asynchronous + Arbitrary
        else:
            horizon = max(task.offset for task in tasks) + 2 * hyperperiod(tasks)
            return "simulate", horizon, "Asynchronous EDF interval"

    # RM / DM
    else:
        # Synchronous + Implicit or Synchronous + constrained
        if synchronous and implicit or synchronous and constrained:
            if response_time_test(tasks, algorithm):
                return "schedulable", None, "Response-time test passed"

            return "unschedulable", None, "Response-time test failed"

        # Synchronous + Arbitrary
        elif synchronous and not constrained:
            return "simulate", busy_period(tasks), "First busy period lambda_n"

        # Asynchronous + Implicit or Asynchronous + constrained
        elif not synchronous and implicit or not synchronous and constrained:
            if response_time_test(tasks, algorithm):
                return "schedulable", None, "Response-time test passed"

            horizon = asynchronous_ftp_horizon(tasks, algorithm)
            return "simulate", horizon, "Asynchronous FTP interval"

        # Asynchronous + Arbitrary
        else:
            return "unsupported", None, "Asynchronous arbitrary FTP"
