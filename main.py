import argparse
import sys

from feasibility import analyze
from partitioning import partition
from simulator import simulate
from task_reader import read_tasks


def parse_arguments():
    parser = argparse.ArgumentParser(add_help=False)

    parser.add_argument("--help", action="help")
    parser.add_argument("task_file")

    parser.add_argument(
        "-a", dest="algorithm", choices=["rm", "dm", "edf"], required=True
    )

    parser.add_argument("-m", dest="processors", type=int, default=1)

    parser.add_argument(
        "-h", dest="heuristic", choices=["ff", "bf", "nf", "wf"], default="ff"
    )

    parser.add_argument("-s", dest="sort_order", choices=["du", "iu"], default="du")

    parser.add_argument("--plot", action="store_true")

    parser.add_argument("--plot-horizon", type=int, default=100)

    args = parser.parse_args()

    if args.processors <= 0:
        parser.error("Number of processors must be positive")

    if args.plot_horizon <= 0:
        parser.error("Plot horizon must be positive")

    return args


def run_system(
    tasks, algorithm, number_of_processors, heuristic, sort_order, plot_data=None
):

    # Partitioning

    if number_of_processors == 1:
        processors = [tasks]
    else:
        processors = partition(tasks, number_of_processors, heuristic, sort_order)

    if processors is None:
        print("Partitioning failed.")
        return 1

    # Feasibility analysis

    pending_simulations = []

    for core_number, core_tasks in enumerate(processors, start=1):
        print(
            f"Processor {core_number} - Tasks: {[task.task_id for task in core_tasks]}"
        )

        status, horizon, reason = analyze(core_tasks, algorithm)

        if status == "unsupported":
            print("Unsupported task model.", reason)
            return 2

        # Store tasks, horizon, schedule and missed job.

        if plot_data is not None:
            plot_data[core_number] = (core_tasks, None, None, None)

        if status == "unschedulable":
            print("System is unschedulable.", reason)
            return 3

        if status == "simulate":
            pending_simulations.append((core_number, core_tasks, horizon))

    # Simulation

    for core_number, core_tasks, horizon in pending_simulations:
        print(f"Simulating processor {core_number} - Feasibility horizon: {horizon}")

        schedule, missed_job = simulate(core_tasks, algorithm, horizon)

        if plot_data is not None:
            plot_data[core_number] = (core_tasks, horizon, schedule, missed_job)

        if missed_job is not None:
            print(
                f"Deadline missed. "
                f"Task {missed_job.task.task_id}, "
                f"Job {missed_job.job_number}"
            )
            return 4

    print("System is schedulable.")
    return 0


def main():
    args = parse_arguments()

    try:
        tasks = read_tasks(args.task_file)

    except (OSError, ValueError) as error:
        print("Cannot read task file:", error)
        return 5

    plot_data = None

    if args.plot:
        plot_data = {}

    result = run_system(
        tasks,
        args.algorithm,
        args.processors,
        args.heuristic,
        args.sort_order,
        plot_data,
    )

    # Visualization

    if args.plot:
        if result in [0, 3, 4]:
            try:
                from visualization import plot_processors

                plot_processors(plot_data, args.algorithm, args.plot_horizon)

            except ImportError:
                print("Install Matplotlib: python3 -m pip install matplotlib")

            except OSError as error:
                print("Cannot save charts:", error)

        else:
            print("No chart: partitioning failed or task model is unsupported.")

    return result


if __name__ == "__main__":
    sys.exit(main())
