import os

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

from feasibility import ceil_div
from simulator import simulate


def event_times(first, period, start, end):

    # Skip events before the displayed interval.

    if first < start:
        gap = start - first
        periods_to_skip = ceil_div(gap, period)
        first = first + periods_to_skip * period

    return range(first, end + 1, period)


def plot_schedule(
    tasks,
    schedule,
    horizon,
    filename="schedule.png",
    missed_job=None,
    algorithm="",
    core_number=1,
    window=100,
    preview=False,
):

    # Choose the displayed interval.

    start = 0
    end = min(horizon, window)

    if missed_job is not None:
        end = missed_job.absolute_deadline
        start = max(0, end - window)

    span = max(1, end - start)

    fig, ax = plt.subplots(figsize=(11, max(3.5, 2.5 + 0.6 * len(tasks))))

    colors = ["steelblue", "darkorange", "seagreen", "purple", "brown", "teal"]

    rows = {}
    labels = []

    for row, task in enumerate(tasks):
        rows[task.task_id] = row
        labels.append(f"Task {task.task_id}")

    # Draw execution bars.

    for left, right, task_id, job_number in schedule:
        if left >= end:
            break

        if task_id is None or right <= start:
            continue

        left = max(left, start)
        right = min(right, end)

        duration = right - left
        row = rows[task_id]
        color = colors[row % len(colors)]

        ax.barh(row, duration, left=left, height=0.4, color=color, edgecolor="black")

        # Add job numbers when there is enough space.

        if duration >= span / 25:
            ax.text(
                left + duration / 2,
                row,
                f"J{job_number}",
                ha="center",
                va="center",
                color="white",
                fontsize=9,
            )

    # Draw releases and deadlines.

    for row, task in enumerate(tasks):
        releases = event_times(task.offset, task.period, start, end - 1)

        deadlines = event_times(task.offset + task.deadline, task.period, start, end)

        release_label = None
        deadline_label = None

        if row == 0:
            release_label = "Release"
            deadline_label = "Deadline"

        ax.scatter(
            releases,
            [row - 0.3] * len(releases),
            marker="^",
            color="green",
            s=25,
            label=release_label,
        )

        ax.scatter(
            deadlines,
            [row + 0.3] * len(deadlines),
            marker="v",
            color="black",
            s=25,
            label=deadline_label,
        )

    # Show the deadline miss.

    status = "No deadline miss in displayed interval"

    if missed_job is not None:
        deadline = missed_job.absolute_deadline
        task_id = missed_job.task.task_id
        row = rows[task_id]

        ax.axvline(deadline, color="red", linestyle="--")

        ax.scatter(
            deadline,
            row + 0.3,
            marker="X",
            color="red",
            s=100,
            label="Deadline miss",
            zorder=5,
        )

        status = f"Miss: Task {task_id}, J{missed_job.job_number} at t={deadline}"

    if preview:
        status += " (preview only)"

    # Handle empty processors.

    if not tasks:
        labels = ["Idle core"]

        ax.text(start + span / 2, 0, "No assigned tasks", ha="center", va="center")

    # Chart settings.

    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels)
    ax.set_ylim(len(labels) - 0.5, -0.5)

    ax.set_xlim(start - 0.01 * span, start + 1.01 * span)

    ax.xaxis.set_major_locator(MaxNLocator(nbins=12, integer=True))

    ax.set_xlabel("Time")

    ax.set_title(
        f"Core {core_number} - {algorithm.upper()} | {start} to {end}\n{status}"
    )

    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)

    if tasks:
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.23), ncol=3)

    # Save the chart.

    fig.tight_layout()
    fig.savefig(filename, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_processors(plot_data, algorithm, window):

    os.makedirs("plots", exist_ok=True)

    for core_number, data in plot_data.items():
        tasks, horizon, schedule, missed_job = data
        preview = False

        # Create a preview if no simulation was required.

        if schedule is None:
            horizon = window

            schedule, missed_job = simulate(tasks, algorithm, horizon)

            preview = True

        filename = f"plots/core_{core_number}.png"

        plot_schedule(
            tasks,
            schedule,
            horizon,
            filename,
            missed_job,
            algorithm,
            core_number,
            window,
            preview,
        )

        print("Saved chart:", filename)
