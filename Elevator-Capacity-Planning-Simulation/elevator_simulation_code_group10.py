"""
================================================================================
BDA450 – Elevator Simulation  (Discrete-Event, SimPy)
================================================================================

HOW TO RUN:
    1. Install dependencies:  pip install simpy pandas openpyxl matplotlib scipy
    2. !! CHANGE THE TWO FILE PATHS BELOW to match your machine !!
    3. Run:  python elevator_simulation.py

OUTPUT:
    - Console summary for each elevator count (1-4)
    - elevator_results.xlsx  – detailed stats per scenario
    - Several .png histogram / chart files saved to the working directory
================================================================================
"""

import random
import statistics
import simpy
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ──────────────────────────────────────────────────────────────────────────────
# !! CHANGE THESE TWO PATHS to wherever your Excel files actually live !!
# ──────────────────────────────────────────────────────────────────────────────
ON_FILE  = r"OnCounts(1).xlsx"
OFF_FILE = r"OffCounts(1).xlsx"


CAPACITY     = 8       # max passengers per elevator car
FLOORS       = [0, 1, 2, 3, 4]   # 0 = underground parking, 1-4 = building floors
TRAVEL_TIME  = 6       # seconds to move one floor  (industry norm: 4-8 s)
DOOR_TIME    = 5       # seconds doors stay open at a stop (industry norm: 3-7 s)
REPS         = 10      # simulation replications per scenario (more = tighter CI)
SEED         = 42      # base random seed; each rep gets SEED+rep for independence
SIM_END      = 24 * 3600 + 3 * 3600   # run until end-of-day plus 3 h clearing time

# Traffic scaling factors to study sensitivity (1.0 = baseline from Excel data)
TRAFFIC_SCALES = [0.8, 1.0, 1.2]

# Cost per elevator in dollars  (from project brief)
ELEVATOR_COST = 100_000


# ──────────────────────────────────────────────────────────────────────────────
# HELPER: custom percentile (avoids numpy dependency)
# ──────────────────────────────────────────────────────────────────────────────
def percentile(values, p):
    """Return the p-th percentile of a sorted list using linear interpolation."""
    if not values:
        return 0.0
    values = sorted(values)
    k  = (len(values) - 1) * p / 100
    lo = int(k)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (k - lo)


# ──────────────────────────────────────────────────────────────────────────────
# HELPER: fix column names coming out of pd.read_excel
# ──────────────────────────────────────────────────────────────────────────────
def clean_columns(df):
    """
    Excel files sometimes produce 'Unnamed: X' column headers.
    This function drops those and converts digit-string column names to ints
    so we can look up floor numbers as integers.
    """
    new_cols = []
    for c in df.columns:
        s = str(c)
        if s.startswith("Unnamed"):
            new_cols.append(None)
        elif s.isdigit():
            new_cols.append(int(s))
        else:
            new_cols.append(c)
    df.columns = new_cols
    df.drop(columns=[None], errors="ignore", inplace=True)
    return df


# ──────────────────────────────────────────────────────────────────────────────
# PASSENGER GENERATION
# ──────────────────────────────────────────────────────────────────────────────
def choose_destination(origin, off_row):
    """
    Pick a destination floor for a passenger whose origin is `origin`.
    The probability of each destination is proportional to the OffCounts value
    for that floor in the same 15-minute window.
    """
    pool = []
    for f in FLOORS:
        if f == origin:
            continue
        weight = max(1, int(off_row.get(f, 0)))
        pool.extend([f] * weight)
    return random.choice(pool)


def make_passengers(on_file, off_file, traffic_scale=1.0):
    """
    Read the 15-minute interval OnCounts and OffCounts Excel files and produce
    a list of passenger dictionaries sorted by arrival time.
    """
    on_df  = clean_columns(pd.read_excel(on_file))
    off_df = clean_columns(pd.read_excel(off_file))

    passengers = []

    for i in range(len(on_df)):
        window_start = i * 900
        window_end   = (i + 1) * 900
        off_row      = off_df.loc[i]

        for floor in FLOORS:
            raw_count = on_df.loc[i, floor] if floor in on_df.columns else 0
            n = int(round(raw_count * traffic_scale))

            for _ in range(n):
                passengers.append({
                    "arrival"  : random.uniform(window_start, window_end),
                    "origin"   : floor,
                    "dest"     : choose_destination(floor, off_row),
                    "board_t"  : None,
                    "exit_t"   : None,
                })

    passengers.sort(key=lambda p: p["arrival"])
    return passengers


# ──────────────────────────────────────────────────────────────────────────────
# ELEVATOR CLASS  –  SCAN / "look" algorithm
# ──────────────────────────────────────────────────────────────────────────────
class Elevator:
    """
    Implements a realistic SCAN elevator controller:
      • The car travels in one direction, stopping at every requested floor.
      • When no more requests exist in the current direction, it reverses.
      • This prevents the starvation problem of naive FCFS implementations.

    FIX 1: A full car no longer stops to open doors for waiting passengers —
            it only stops when it has drop-offs OR has capacity to board.

    FIX 2: Elevators are staggered across floors at startup (via eid) so
            multiple cars don't bunch together and waste coverage at launch.

    FIX 3: calls_ahead() now checks how many OTHER elevators are already
            committed to a floor before deciding to travel there, reducing
            phantom trips when running 3–4 elevators.
    """

    # Class-level registry so elevators can see each other's state (FIX 3)
    _all_elevators = []

    def __init__(self, env, eid, queues, results):
        self.env        = env
        self.eid        = eid
        # FIX 2: stagger starting floors evenly across the building
        self.floor      = FLOORS[eid % len(FLOORS)]
        self.direction  = 1
        self.queues     = queues
        self.results    = results
        self.passengers = []

        Elevator._all_elevators.append(self)
        env.process(self.run())

    # ── Internal helpers ────────────────────────────────────────────────────

    def has_work(self):
        """Return True if there is anyone waiting or riding."""
        return bool(self.passengers) or any(self.queues[f] for f in FLOORS)

    def _other_elevators_headed_to(self, floor):
        """
        FIX 3: Count how many OTHER elevators are already travelling toward
        `floor` (i.e. it lies ahead of them in their current direction).
        Used to avoid redundant phantom trips.
        """
        count = 0
        for elev in Elevator._all_elevators:
            if elev is self:
                continue
            # The other elevator is heading toward this floor if the floor is
            # in the direction the other car is already moving.
            going_there = (
                (elev.direction == 1  and floor > elev.floor) or
                (elev.direction == -1 and floor < elev.floor)
            )
            if going_there:
                count += 1
        return count

    def calls_ahead(self):
        """
        Returns True if there is a meaningful reason to keep moving in the
        current direction — either a drop-off target or a waiting passenger
        that isn't already being covered by another elevator (FIX 3).
        """
        for f in FLOORS:
            if (self.direction == 1 and f > self.floor) or \
               (self.direction == -1 and f < self.floor):

                # Always honour our own passengers' destinations
                if any(p["dest"] == f for p in self.passengers):
                    return True

                # FIX 3: Only count a waiting queue as a reason to continue
                # if no other elevator is already on its way there.
                if self.queues[f]:
                    others_going = self._other_elevators_headed_to(f)
                    queue_size   = len(self.queues[f])
                    # Travel there if the queue is larger than what other
                    # elevators can collectively handle (rough capacity check)
                    if queue_size > others_going * CAPACITY:
                        return True

        return False

    def stop_and_service(self):
        """
        Service the current floor:
          1. Drop off any passengers whose destination is this floor.
          2. Pick up waiting passengers (up to remaining capacity).
        """
        now = self.env.now

        remaining = []
        for p in self.passengers:
            if p["dest"] == self.floor:
                p["exit_t"] = now
                self.results.append({
                    "wait"    : p["board_t"] - p["arrival"],
                    "transit" : p["exit_t"]  - p["arrival"],
                    "origin"  : p["origin"],
                    "dest"    : p["dest"],
                    "hour"    : int(p["arrival"] // 3600),
                })
            else:
                remaining.append(p)
        self.passengers = remaining

        queue = self.queues[self.floor]
        while queue and len(self.passengers) < CAPACITY:
            p = queue.pop(0)
            p["board_t"] = now
            self.passengers.append(p)

    # ── Main SimPy process ───────────────────────────────────────────────────

    def run(self):
        """
        The elevator's infinite control loop.
        Each `yield env.timeout(...)` pauses the process for the given duration.
        """
        while True:
            # FIX 1: Only stop if we have drop-offs OR capacity to board.
            #         Previously the car stopped whenever anyone was waiting,
            #         even when it was completely full — wasting DOOR_TIME
            #         and inflating wait times for single-elevator scenarios.
            has_dropoff  = any(p["dest"] == self.floor for p in self.passengers)
            can_board    = bool(self.queues[self.floor]) and len(self.passengers) < CAPACITY
            needs_stop   = has_dropoff or can_board

            if needs_stop:
                self.stop_and_service()
                yield self.env.timeout(DOOR_TIME)
                continue

            if not self.has_work():
                yield self.env.timeout(1)
                continue

            if not self.calls_ahead():
                self.direction *= -1

            next_floor = self.floor + self.direction

            if next_floor < min(FLOORS):
                self.direction = 1
                next_floor = self.floor + 1
            elif next_floor > max(FLOORS):
                self.direction = -1
                next_floor = self.floor - 1

            self.floor = next_floor
            yield self.env.timeout(TRAVEL_TIME)


# ──────────────────────────────────────────────────────────────────────────────
# ARRIVAL PROCESS
# ──────────────────────────────────────────────────────────────────────────────
def arrival_process(env, passengers, queues):
    """
    SimPy generator that, for each passenger in arrival-time order,
    waits until their arrival time and then adds them to their floor's queue.
    """
    for p in passengers:
        delay = p["arrival"] - env.now
        if delay > 0:
            yield env.timeout(delay)
        queues[p["origin"]].append(p)


# ──────────────────────────────────────────────────────────────────────────────
# SINGLE SIMULATION RUN
# ──────────────────────────────────────────────────────────────────────────────
def run_simulation(n_elevators, traffic_scale=1.0, seed=SEED):
    """
    Build and run one complete simulation.

    Returns:
        results  – list of dicts, one per completed passenger trip
        n_total  – total passengers generated (for verification)
    """
    random.seed(seed)

    # FIX 2: Reset the class-level elevator registry before each run so
    #         elevators from a previous replication don't bleed into this one.
    Elevator._all_elevators = []

    env       = simpy.Environment()
    queues    = {f: [] for f in FLOORS}
    results   = []

    passengers = make_passengers(ON_FILE, OFF_FILE, traffic_scale)
    n_total    = len(passengers)

    env.process(arrival_process(env, passengers, queues))

    for i in range(n_elevators):
        Elevator(env, eid=i, queues=queues, results=results)

    env.run(until=SIM_END)

    return results, n_total


# ──────────────────────────────────────────────────────────────────────────────
# STATISTICS SUMMARY
# ──────────────────────────────────────────────────────────────────────────────
def summarize(rows):
    """
    Compute aggregate statistics from all completed trip records across
    all replications.
    """
    if not rows:
        return {}

    waits    = [r["wait"]    for r in rows]
    transits = [r["transit"] for r in rows]

    by_floor = {}
    for f in FLOORS:
        vals = [r["wait"] for r in rows if r["origin"] == f]
        by_floor[f] = {
            "avg" : round(statistics.mean(vals),   2) if vals else 0,
            "std" : round(statistics.stdev(vals),  2) if len(vals) > 1 else 0,
            "p90" : round(percentile(vals, 90),    2),
            "n"   : len(vals),
        }

    by_hour = {}
    for h in range(24):
        vals = [r["wait"] for r in rows if r["hour"] == h]
        by_hour[h] = round(statistics.mean(vals), 2) if vals else 0

    return {
        "n"          : len(waits),
        "avg_wait"   : round(statistics.mean(waits),     2),
        "std_wait"   : round(statistics.stdev(waits),    2) if len(waits) > 1 else 0,
        "max_wait"   : round(max(waits),                 2),
        "p50_wait"   : round(percentile(waits, 50),      2),
        "p90_wait"   : round(percentile(waits, 90),      2),
        "p95_wait"   : round(percentile(waits, 95),      2),
        "avg_transit": round(statistics.mean(transits),  2),
        "p95_transit": round(percentile(transits, 95),   2),
        "by_floor"   : by_floor,
        "by_hour"    : by_hour,
        "raw_waits"  : waits,
    }


# ──────────────────────────────────────────────────────────────────────────────
# VERIFICATION
# ──────────────────────────────────────────────────────────────────────────────
def verify(results, n_generated, n_elevators, scale):
    """
    Basic sanity checks to confirm the simulation ran correctly.
    """
    n_served   = len(results)
    completion = 100 * n_served / n_generated if n_generated else 0
    neg_waits  = sum(1 for r in results if r["wait"] < 0)
    neg_trans  = sum(1 for r in results if r["transit"] < 0)

    print(f"  [VERIFY] Generated={n_generated}  Served={n_served}  "
          f"Completion={completion:.1f}%  "
          f"Negative waits={neg_waits}  Negative transits={neg_trans}")

    if completion < 90:
        print(f"  [WARN] Low completion rate – consider increasing SIM_END or "
              f"adding more elevators.")
    if neg_waits or neg_trans:
        print(f"  [ERROR] Negative times detected – check arrival/board/exit logic.")


# ──────────────────────────────────────────────────────────────────────────────
# PLOTTING
# ──────────────────────────────────────────────────────────────────────────────
def plot_wait_histogram(all_stats, scale):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    axes = axes.flatten()

    for idx, (n_elev, stats) in enumerate(all_stats.items()):
        ax = axes[idx]
        waits = stats["raw_waits"]
        ax.hist(waits, bins=40, color="steelblue", edgecolor="white")
        ax.axvline(stats["avg_wait"], color="red",    linestyle="--", label=f"Mean={stats['avg_wait']}s")
        ax.axvline(stats["p90_wait"], color="orange", linestyle="--", label=f"P90={stats['p90_wait']}s")
        ax.set_title(f"{n_elev} Elevator(s)  –  Traffic scale {scale:.0%}")
        ax.set_xlabel("Wait time (seconds)")
        ax.set_ylabel("Frequency")
        ax.legend(fontsize=8)

    plt.tight_layout()
    fname = f"elevator_wait_hist_scale{int(scale*100):03d}.png"
    plt.savefig(fname, dpi=120)
    plt.close()
    print(f"  Saved histogram: {fname}")


def plot_by_hour(all_stats, scale):
    fig, ax = plt.subplots(figsize=(12, 5))
    hours = list(range(24))

    for n_elev, stats in all_stats.items():
        y = [stats["by_hour"].get(h, 0) for h in hours]
        ax.plot(hours, y, marker="o", label=f"{n_elev} elevator(s)")

    ax.set_title(f"Average Wait by Hour  –  Traffic scale {scale:.0%}")
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Avg wait (seconds)")
    ax.xaxis.set_major_locator(mticker.MultipleLocator(2))
    ax.legend()
    ax.grid(alpha=0.3)

    plt.tight_layout()
    fname = f"elevator_by_hour_scale{int(scale*100):03d}.png"
    plt.savefig(fname, dpi=120)
    plt.close()
    print(f"  Saved hourly chart: {fname}")


def plot_by_floor(all_stats, scale):
    n_floors = len(FLOORS)
    x        = range(n_floors)
    width    = 0.18
    fig, ax  = plt.subplots(figsize=(10, 5))

    for idx, (n_elev, stats) in enumerate(all_stats.items()):
        avgs   = [stats["by_floor"][f]["avg"] for f in FLOORS]
        offset = (idx - 1.5) * width
        ax.bar([xi + offset for xi in x], avgs, width, label=f"{n_elev} elevator(s)")

    ax.set_title(f"Average Wait by Origin Floor  –  Traffic scale {scale:.0%}")
    ax.set_xlabel("Origin floor  (0 = parking)")
    ax.set_ylabel("Avg wait (seconds)")
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"Floor {f}" for f in FLOORS])
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    fname = f"elevator_by_floor_scale{int(scale*100):03d}.png"
    plt.savefig(fname, dpi=120)
    plt.close()
    print(f"  Saved floor chart: {fname}")


def plot_cost_vs_wait(cost_wait_data):
    fig, ax = plt.subplots(figsize=(9, 5))

    for scale, points in cost_wait_data.items():
        costs = [p[0] for p in points]
        waits = [p[1] for p in points]
        ax.plot(costs, waits, marker="o", label=f"Traffic scale {scale:.0%}")
        for n_elev, (c, w) in enumerate(points, start=1):
            ax.annotate(f"{n_elev}E", (c, w), textcoords="offset points",
                        xytext=(5, 5), fontsize=8)

    ax.set_title("Cost vs P90 Wait Time (Cost-Benefit Trade-off)")
    ax.set_xlabel("Total elevator installation cost ($)")
    ax.set_ylabel("P90 Wait time (seconds)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax.legend()
    ax.grid(alpha=0.3)

    plt.tight_layout()
    fname = "elevator_cost_vs_wait.png"
    plt.savefig(fname, dpi=120)
    plt.close()
    print(f"  Saved cost-vs-wait chart: {fname}")


# ──────────────────────────────────────────────────────────────────────────────
# EXPORT RESULTS TO EXCEL
# ──────────────────────────────────────────────────────────────────────────────
def export_to_excel(master_table, floor_table, hour_table):
    fname = "elevator_results.xlsx"
    with pd.ExcelWriter(fname, engine="openpyxl") as writer:
        pd.DataFrame(master_table).to_excel(writer, sheet_name="Summary",  index=False)
        pd.DataFrame(floor_table ).to_excel(writer, sheet_name="ByFloor",  index=False)
        pd.DataFrame(hour_table  ).to_excel(writer, sheet_name="ByHour",   index=False)
    print(f"\n  Results exported to: {fname}")


# ──────────────────────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────────────────────
def main():
    master_table   = []
    floor_table    = []
    hour_table     = []
    cost_wait_data = {}

    for scale in TRAFFIC_SCALES:
        print(f"\n{'='*70}")
        print(f"  TRAFFIC SCALE: {scale:.0%}  (1.0 = baseline day from Excel data)")
        print(f"{'='*70}")

        all_stats      = {}
        cost_wait_data[scale] = []

        for n_elev in [1, 2, 3, 4]:
            print(f"\n  --- {n_elev} elevator(s) | {REPS} replications ---")

            all_rows        = []
            total_generated = 0

            for rep in range(REPS):
                rows, n_gen = run_simulation(
                    n_elevators   = n_elev,
                    traffic_scale = scale,
                    seed          = SEED + rep,
                )
                all_rows.extend(rows)
                total_generated += n_gen

            verify(all_rows, total_generated, n_elev, scale)

            s = summarize(all_rows)
            all_stats[n_elev] = s

            total_cost = n_elev * ELEVATOR_COST
            cost_wait_data[scale].append((total_cost, s["p90_wait"]))

            print(f"  Passengers served : {s['n']}")
            print(f"  Avg wait          : {s['avg_wait']} s  (std={s['std_wait']} s)")
            print(f"  Max wait          : {s['max_wait']} s")
            print(f"  P50/P90/P95 wait  : {s['p50_wait']} / {s['p90_wait']} / {s['p95_wait']} s")
            print(f"  Avg transit time  : {s['avg_transit']} s  (P95={s['p95_transit']} s)")
            print(f"  Installation cost : ${total_cost:,}")
            print(f"  Wait by floor     :")
            for f in FLOORS:
                fd = s["by_floor"][f]
                print(f"    Floor {f}: avg={fd['avg']}s  std={fd['std']}s  "
                      f"p90={fd['p90']}s  n={fd['n']}")

            master_table.append({
                "n_elevators"  : n_elev,
                "traffic_scale": scale,
                "n_served"     : s["n"],
                "avg_wait_s"   : s["avg_wait"],
                "std_wait_s"   : s["std_wait"],
                "max_wait_s"   : s["max_wait"],
                "p50_wait_s"   : s["p50_wait"],
                "p90_wait_s"   : s["p90_wait"],
                "p95_wait_s"   : s["p95_wait"],
                "avg_transit_s": s["avg_transit"],
                "p95_transit_s": s["p95_transit"],
                "install_cost" : total_cost,
            })

            for f in FLOORS:
                fd = s["by_floor"][f]
                floor_table.append({
                    "n_elevators"  : n_elev,
                    "traffic_scale": scale,
                    "floor"        : f,
                    "avg_wait_s"   : fd["avg"],
                    "std_wait_s"   : fd["std"],
                    "p90_wait_s"   : fd["p90"],
                    "n_served"     : fd["n"],
                })

            for h in range(24):
                hour_table.append({
                    "n_elevators"  : n_elev,
                    "traffic_scale": scale,
                    "hour"         : h,
                    "avg_wait_s"   : s["by_hour"].get(h, 0),
                })

        print(f"\n  Generating charts for scale {scale:.0%}...")
        plot_wait_histogram(all_stats, scale)
        plot_by_hour(all_stats, scale)
        plot_by_floor(all_stats, scale)

    print("\n  Generating cost-vs-wait chart...")
    plot_cost_vs_wait(cost_wait_data)

    export_to_excel(master_table, floor_table, hour_table)

    print("\nDone.  Check the current directory for .png and .xlsx output files.")


if __name__ == "__main__":
    main()
