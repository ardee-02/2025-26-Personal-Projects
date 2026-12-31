# Elevator Capacity Planning with Python and SimPy

**Is a fourth elevator worth another $100,000?** Our team recommended **three elevators** for a five-floor building. At baseline demand, adding a third elevator cut the 90th-percentile wait by **75.1%**, from 400.09 to 99.49 seconds. A fourth lowered the mean from 58.71 to 48.67 seconds, yet the 90th percentile rose to 112.20 seconds.

[Python model](./elevator_simulation_code_group10.py) · [Excel results](./results/elevator_results.xlsx) · [Project report](./docs/Project_Report_Group10.pdf) · [Presentation](./docs/ElevatorSimulation_Group10_Final.pptx)

## My role as simulation architect

**Rishi Raj Das** · Group 10 · Seneca Polytechnic

I chose discrete-event simulation to model arrivals, boarding and stops. The design combines shared first-in, first-out queues with a SCAN dispatch rule. Each elevator serves requests along its route before reversing direction.

- **Data preparation** — The model uses pandas to clean floor labels and turn 96 quarter-hour intervals of boarding and exit counts into simulated arrivals and destinations.
- **Experiment design** — Four elevator counts × three demand levels × ten seeded replications produced **120 runs**. Reusing the same seeds across configurations kept passenger demand comparable.
- **Validation** — The script checks trip completion and flags negative times. Of 566,280 simulated trips, 566,171 finished within the 27-hour window. Wait statistics cover completed trips only.

## What changes with demand?

**P90** is the wait that 90% of passengers on completed trips did not exceed. The table compares P90 waits in seconds at three demand levels, assuming $100,000 per elevator.

| Elevators | Installation cost | 80% demand | Baseline | 120% demand |
|---:|---:|---:|---:|---:|
| 1 | $100,000 | 1,213.46 | 1,660.39 | 2,299.39 |
| 2 | $200,000 | 118.85 | 400.09 | 692.62 |
| 3 | $300,000 | **81.84** | **99.49** | 159.75 |
| 4 | $400,000 | 98.32 | 112.20 | **117.08** |

![Installation cost versus P90 wait. Three elevators have the lowest P90 at low and baseline demand. Four have the lowest P90 at high demand.](./assets/elevator_cost_vs_wait.webp)

At **120% demand**, the third elevator trimmed **532.87 seconds** from P90. The fourth trimmed another **42.67 seconds** for the same additional cost. If the goal is to keep P90 under two minutes at this demand level, only four elevators qualify.

## Where did passengers wait longest?

| By origin floor at baseline | By arrival hour at baseline |
|:---:|:---:|
| ![Parking had the longest average waits across all four configurations.](./assets/elevator_by_floor_scale100.webp) | ![At 8 a.m. average waits fell from 561 seconds with two elevators to 228 seconds with three.](./assets/elevator_by_hour_scale100.webp) |

With three elevators, the **parking level** averaged **195.83 seconds** against **58.71 seconds** building-wide. At **8 a.m.**, waits averaged **228 seconds**. The overnight spikes reflect far fewer passengers. The baseline data records five arrivals from 1 to 2 a.m. and 684 from 8 to 9 a.m.

<details>
<summary>Explore all wait distributions and the remaining demand scenarios</summary>

| Demand | Wait distribution | By floor | By hour |
|:---:|:---:|:---:|:---:|
| 80% | ![Low demand wait histograms](./assets/elevator_wait_hist_scale080.webp) | ![Low demand by floor](./assets/elevator_by_floor_scale080.webp) | ![Low demand by hour](./assets/elevator_by_hour_scale080.webp) |
| 100% | ![Baseline wait histograms](./assets/elevator_wait_hist_scale100.webp) | [By floor](./assets/elevator_by_floor_scale100.webp) | [By hour](./assets/elevator_by_hour_scale100.webp) |
| 120% | ![High demand wait histograms](./assets/elevator_wait_hist_scale120.webp) | ![High demand by floor](./assets/elevator_by_floor_scale120.webp) | ![High demand by hour](./assets/elevator_by_hour_scale120.webp) |

[Open the full chart collection](./assets/)

</details>

## Run the simulation

Use Python 3.12 from the project folder. Keep both Excel input files beside the script with their original names, `OnCounts(1).xlsx` and `OffCounts(1).xlsx`.

```bash
python -m pip install -r requirements.txt
python elevator_simulation_code_group10.py
```

The script writes a new Excel workbook and ten Matplotlib PNG charts to the working directory. The original workbook and WebP charts remain in `results/` and `assets/`.
