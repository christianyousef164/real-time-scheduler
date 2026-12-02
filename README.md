# Real-Time Scheduler

A Python-based scheduling engine for analysing and simulating periodic real-time systems on single-core and multicore processors.

The project combines mathematical schedulability analysis, event-driven simulation, and greedy task partitioning to determine whether tasks can meet their execution deadlines.

## Features

- Rate Monotonic (RM), Deadline Monotonic (DM) and Earliest Deadline First (EDF) scheduling
- Event-driven simulation with variable time advancement
- Mathematical schedulability analysis
- Synchronous and asynchronous periodic task models
- Implicit, constrained and arbitrary deadlines within supported combinations
- Multiprocessor task partitioning
- Exact utilization calculations using rational arithmetic
- Optional schedule visualization using Matplotlib

## Architecture

```mermaid
flowchart TD
    A[Task Set File] --> B[Task Reader]
    B --> C[Task Models]
    C --> D[Partitioning]
    D --> E[Feasibility Analysis]
    E -->|Conclusive| G[Scheduling Result]
    E -->|Simulation Required| F[Event-Driven Simulator]
    H[RM / DM / EDF] --> F
    F --> G
    G -->|Optional| I[Schedule Visualization]
```

The system first attempts to determine schedulability mathematically. When the available analytical tests cannot establish a result, the simulator examines the corresponding feasibility interval.

For multicore systems, tasks are assigned to individual processors and analysed independently.

## Scheduling Algorithms

| Algorithm | Priority Rule | Priority Type |
|---|---|---|
| RM | Shortest task period | Fixed Task Priority |
| DM | Shortest relative deadline | Fixed Task Priority |
| EDF | Earliest absolute job deadline | Fixed Job Priority |

## Feasibility Analysis

The implementation uses processor utilization, response-time analysis, busy-period calculations and schedule periodicity.

| Task Model | RM / DM | EDF |
|---|---|---|
| Synchronous implicit | Response-time analysis | Utilization test |
| Synchronous constrained | Response-time analysis | First busy period |
| Synchronous arbitrary (at least one D > T) | First busy period | First busy period |
| Asynchronous implicit | Response-time analysis or simulation | Utilization test |
| Asynchronous constrained | Response-time analysis or simulation | Periodicity-based simulation |
| Asynchronous arbitrary (at least one D > T) | Unsupported | Periodicity-based simulation |

Unsupported combinations are explicitly identified rather than evaluated using an invalid feasibility assumption. The table assumes the necessary feasibility checks have passed in supported cases.

## Event-Driven Simulation

Instead of advancing the simulation clock one time unit at a time, the simulator jumps directly to the earliest relevant event:

- Next job release
- Running job completion
- Earliest active deadline
- Simulation horizon

This avoids unnecessary iterations during execution and idle intervals.

The simulator supports preemption, overlapping jobs, FIFO execution within individual tasks, and deadline-miss detection.

## Multiprocessor Partitioning

Four greedy partitioning heuristics are supported:

| Heuristic | Description |
|---|---|
| First Fit | Select the first processor with sufficient capacity |
| Next Fit | Use the current processor or move to the next |
| Best Fit | Select the fullest eligible processor |
| Worst Fit | Select the least loaded eligible processor |

Tasks can be sorted by increasing or decreasing utilization, producing eight partitioning configurations.

## Getting Started

### Requirements

Python 3.9 or newer. The main scheduler uses only the standard library. The optional visualization requires Matplotlib (a version compatible with your Python installation).

### Installation

```bash
git clone https://github.com/christianyousef164/real-time-scheduler.git
cd real-time-scheduler
```

### Usage

```bash
python3 main.py examples/implicit.txt -a rm
```

On Linux, the executable launcher can also be used:

```bash
chmod +x project
./project examples/implicit.txt -a rm
```

### Command-Line Options

| Argument | Description | Default |
|---|---|---|
| task_file | Path to the input task set | Required |
| -a | Scheduling algorithm: rm, dm, edf | Required |
| -m | Number of processors | 1 |
| -h | Partitioning heuristic: ff, nf, bf, wf | ff |
| -s | Sorting order: du, iu | du |
| --plot | Generate execution charts | Disabled |
| --plot-horizon | Display window in time units | 100 |
| --help | Show command-line help | — |

### Examples

Synchronous constrained-deadline scheduling:

```bash
python3 main.py examples/constrained.txt -a edf
```

Asynchronous scheduling:

```bash
python3 main.py examples/asynchronous.txt -a edf
```

Multiprocessor scheduling using Best Fit and decreasing utilization:

```bash
python3 main.py examples/multiprocessor.txt -a edf -m 2 -h bf -s du
```

### Input Format

Each task is represented by four semicolon-separated integers:

```text
offset;wcet;deadline;period
```

Example:

```text
0;1;4;4
0;2;5;5
```

The parameters represent the initial release time, worst-case execution time, relative deadline and period.

## Schedule Visualization

The optional visualization displays task execution, job releases, deadlines and deadline misses. Each displayed processor has its own chart.

Install the optional dependency in a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

### Preemption example

```bash
./project examples/preemption.txt -a dm --plot --plot-horizon 8
```

![DM preemption schedule](docs/preemption.png)

### Deadline miss example

```bash
./project examples/deadline_miss.txt -a edf --plot
```

![EDF deadline miss](docs/deadline_miss.png)

Charts are saved in `plots/`. The green triangles indicate releases, black triangles indicate deadlines, and a red cross marks a detected deadline miss. If the main simulation detects a miss, the displayed window includes it. If no simulation was required, a short preview is drawn instead. The preview does not determine the schedulability result. Files with the same core number are overwritten by later runs; old charts for other cores may remain.

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | System is schedulable |
| 1 | Partitioning failed |
| 2 | Unsupported task model or invalid CLI arguments |
| 3 | Unschedulable, determined analytically |
| 4 | Unschedulable, determined through simulation |
| 5 | Invalid or unreadable input file |

## Project Structure

```text
real-time-scheduler/
├── main.py
├── models.py
├── scheduling.py
├── simulator.py
├── feasibility.py
├── partitioning.py
├── task_reader.py
├── visualization.py
├── requirements.txt
├── project
├── examples/
├── docs/
└── tests/
```

## Testing and Validation

The implementation includes 46 automated unit and integration tests covering scheduling priorities, mathematical calculations, simulation boundaries, overlapping jobs, partitioning heuristics and command-line exit codes.

Run the tests with:

```bash
python3 -m unittest discover -s tests -v
```

During development, the scheduler was evaluated on 60 task sets across 1,620 configurations.

| Validation Metric | Result |
|---|---:|
| Automated tests passed | 46/46 |
| Scheduling configurations evaluated | 1,620 |
| Flagged validation results | 0 |
| Crashes and timeouts | 0 |

These results describe the tested configurations rather than a universal proof of correctness. The original course-provided validation dataset is not redistributed in this repository.

## Academic Context

Developed as part of the Real-Time Operating Systems course at the Université libre de Bruxelles (ULB), focusing on real-time scheduling theory, feasibility analysis and multiprocessor systems.
