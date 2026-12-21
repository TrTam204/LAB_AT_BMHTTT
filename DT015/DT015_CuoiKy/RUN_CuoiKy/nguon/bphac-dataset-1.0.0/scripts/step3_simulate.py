"""
Step 3 - build the plant and run the simulation (BPHAC dataset generator).

SCALE NOTE (read this before questioning the numbers below): the guideline
targets 50,000-100,000 total rows over 28 days. A literal one-row-per-physical
-cycle log for 40 robots at Step 1's calibrated 10-40s cycle times would
produce on the order of several MILLION rows during active hours alone --
two orders of magnitude over budget. That mismatch is real and has to be
resolved honestly rather than silently. The resolution used here: robots
physically cycle at their Step-1-calibrated rate (that governs jitter and
periodicity), but this is an ACCESS-CONTROL log, not a robot telemetry feed
-- real access-control layers log session/checkpoint-level authorization
events, not every individual actuation. So each robot logs one row every
`batch_factor` physical cycles, where batch_factor is solved (per robot
type, from a target rows/day figure) rather than hand-picked, and is stored
in data/step3_logging_notes.json for full transparency. The Step-1 gamma
SHAPE (and therefore coefficient of variation / periodicity signature) is
preserved exactly; only loc/scale are scaled by batch_factor.

Three things for the paper's Methodology/Limitations section, stated
explicitly rather than left implicit:

1. FRAME AS DESIGN, NOT COMPROMISE. The dataset logs access-control
   checkpoints -- the natural unit for an access-control system -- rather
   than raw process telemetry. That is a legitimate systems-design choice
   about what an access-control log records, not a workaround apologized
   for.

2. WHAT IS AND ISN'T RECOVERABLE. Because CV is preserved and every logged
   row still advances the task_program by exactly one step in order, the
   FULL transition structure a phase-conditioned Markov chain depends on is
   intact and uncorrupted. What is genuinely lost: the raw sub-checkpoint
   cadence. The released log's inter-event timestamps are a time-dilated
   (batch_factor-scaled) but distributionally faithful version of the
   underlying physical cadence; the raw sub-checkpoint timing itself is not
   recoverable from the dataset. State this plainly next to point 1, not as
   something a reviewer has to dig for.

3. batch_factor IS NOT AN EMPIRICAL QUANTITY. It was solved backwards from a
   target rows/day/unit chosen to hit this project's overall dataset-size
   goal (50k-100k rows). It is not a property of the robot, the PLC, or any
   measured system -- it is a dataset-construction parameter. Do not cite it
   as if it were derived from data.

SimPy genuinely drives the parts that are actually discrete-event in nature:
robot processes, the safety-PLC heartbeat, and the fault process (which
reacts to the live e_stop/active schedule). Human "shift_routine" /
"rounds_and_approvals" behaviour is calendar-driven, not reactive, and is
generated deterministically in human_schedule.py -- see that module's
docstring. Technician fault-response rows ARE derived from this SimPy fault
process's live output, so the one place humans react to the simulation is
still genuinely simulation-grounded.
"""

import json

import numpy as np
import pandas as pd
import simpy

from agent_actions import choose_robot_resource, resource_pools
from human_schedule import build_human_rows, human_present_at, intra_gaps, stable_seed
from plant_layout import zone_of
from production_schedule import ProductionSchedule
from config import (
    SEED, DATA_DIR, NUM_DAYS, START_DATE, TARGET_ROWS_PER_DAY_ROBOT, TARGET_ROWS_PER_DAY_PLC,
    ACTIVE_SECONDS_PER_DAY, FULL_SECONDS_PER_DAY, ROBOT_RETRY_PROB,
    MEAN_FAULT_INTERARRIVAL_SECONDS, FAULT_RESPONSE_DELAY_RANGE,
)


def solve_batch_factor(cycle_time_mean: float, target_rows_per_day: float, day_seconds: float) -> float:
    return (day_seconds / target_rows_per_day) / cycle_time_mean


def logged_gap_params(raw_params: dict, batch_factor: float) -> dict:
    return {
        "shape": raw_params["shape"],
        "loc": raw_params["loc"] * batch_factor,
        "scale": raw_params["scale"] * batch_factor,
    }


def sample_gap(rng, params: dict) -> float:
    return max(params["loc"] + rng.gamma(params["shape"], params["scale"]), 1.0)


def robot_process(env, agent, gap_params, schedule, occupancy, log_rows, rng):
    """
    Advances by one calibrated gap per iteration. If that gap lands the robot
    inside idle/changeover/e_stop, it waits out the pause and logs
    IMMEDIATELY on resuming -- it does NOT draw a second fresh gap on top of
    the wait. Drawing a second gap here was an earlier bug: any cycle whose
    draw happened to straddle the 14:00 shift-handover changeover ended up
    with an extra full gap stacked on the changeover wait, producing a
    spurious second mode in the inter-event gap distribution (a robot that is
    supposed to look tightly periodic started looking as noisy as human
    timing). Waiting out the pause and logging right away keeps exactly one
    calibrated gap per logged event, so periodicity reflects Step 1's
    calibration cleanly.
    """
    pools = resource_pools(agent["typical_resources"])
    task_program = agent["task_program"]
    step_idx = 0
    while True:
        now = env.now
        if now >= schedule.total_seconds - 1:
            return
        state = schedule.state_at(now)
        if state != "active":
            nxt = schedule.next_active_start_after(now)
            if nxt <= now:
                return
            yield env.timeout(nxt - now)
            now = env.now
            state = schedule.state_at(now)
        else:
            gap = sample_gap(rng, gap_params)
            yield env.timeout(gap)
            now = env.now
            if now >= schedule.total_seconds - 1:
                return
            state = schedule.state_at(now)
            if state != "active":
                nxt = schedule.next_active_start_after(now)
                if nxt <= now:
                    return
                yield env.timeout(nxt - now)
                now = env.now
                state = schedule.state_at(now)

        if state != "active":
            continue  # safety fallback; should not normally trigger

        retry = rng.random() < ROBOT_RETRY_PROB
        action = task_program[step_idx % len(task_program)]
        resource, rtype = choose_robot_resource(rng, pools, action)
        if resource is not None:
            log_rows.append({
                "timestamp": now,
                "session_id": f"sess_{agent['entity_id']}_{schedule.day_index_at(now):02d}",
                "user_id": agent["entity_id"],
                "agent_type": "robot",
                "robot_type": agent["subtype"],
                "human_role": "",
                "action": action,
                "resource": resource,
                "resource_type": rtype,
                "human_present": human_present_at(occupancy, agent["home_zone"], now),
                "emergency_flag": state == "e_stop",
                "location": zone_of(resource),
                "is_anomaly": False,
                "anomaly_type": "",
                "scenario_id": "",
                "production_state": state,
                "shift_id": schedule.shift_id_at(now),
                "correlation_id": "",
            })
        if not retry:
            step_idx += 1


def plc_process(env, agent, gap_params, schedule, log_rows, rng):
    pools = resource_pools(agent["typical_resources"])
    task_program = agent["task_program"]
    step_idx = 0
    while True:
        now = env.now
        if now >= schedule.total_seconds - 1:
            return
        gap = sample_gap(rng, gap_params)
        yield env.timeout(gap)
        now = env.now
        if now >= schedule.total_seconds - 1:
            return
        state = schedule.state_at(now)
        action = task_program[step_idx % len(task_program)]
        resource, rtype = choose_robot_resource(rng, pools, action)
        if resource is not None:
            log_rows.append({
                "timestamp": now,
                "session_id": f"sess_{agent['entity_id']}_{schedule.day_index_at(now):02d}",
                "user_id": agent["entity_id"],
                "agent_type": "robot",
                "robot_type": agent["subtype"],
                "human_role": "",
                "action": action,
                "resource": resource,
                "resource_type": rtype,
                "human_present": False,
                "emergency_flag": state == "e_stop",
                "location": zone_of(resource),
                "is_anomaly": False,
                "anomaly_type": "",
                "scenario_id": "",
                "production_state": state,
                "shift_id": schedule.shift_id_at(now),
                "correlation_id": "",
            })
        step_idx += 1


def is_on_shift(technician_shift_windows, entity_id, t):
    for eid, start, end in technician_shift_windows:
        if eid == entity_id and start <= t < end:
            return True
    return False


def fault_process(env, robot_agents, technician_agents, technician_zones,
                   technician_shift_windows, schedule, log_rows, rng, fault_log):
    weights = np.array([a["fault_rate"] for a in robot_agents])
    weights = weights / weights.sum()

    while True:
        now = env.now
        if now >= schedule.total_seconds - 1:
            return
        gap = rng.exponential(MEAN_FAULT_INTERARRIVAL_SECONDS)
        yield env.timeout(gap)
        now = env.now
        if now >= schedule.total_seconds - 1:
            return
        if schedule.state_at(now) != "active":
            nxt = schedule.next_active_start_after(now)
            if nxt <= now or nxt >= schedule.total_seconds:
                continue
            yield env.timeout(nxt - now)
            # Jitter after landing exactly on a pushed boundary: an overnight-idle
            # exponential draw always resolves to the SAME instant (that day's
            # market-open), and any robot whose own robot_process also crossed the
            # same overnight gap resolves to that identical instant too -- an exact
            # zero-gap tie for whichever robot fault_process happens to pick. Found
            # via a full negative/zero-gap scan (21 such ties). This breaks it.
            yield env.timeout(float(rng.uniform(1, 45)))
            now = env.now
            if schedule.state_at(now) != "active":
                continue

        robot = robot_agents[rng.choice(len(robot_agents), p=weights)]
        zone = robot["home_zone"]
        db_pool = resource_pools(robot["typical_resources"]).get("database")
        fault_resource = db_pool[0] if db_pool else robot["typical_resources"][0]
        log_rows.append({
            "timestamp": now,
            "session_id": f"sess_{robot['entity_id']}_fault_{len(fault_log):04d}",
            "user_id": robot["entity_id"],
            "agent_type": "robot",
            "robot_type": robot["subtype"],
            "human_role": "",
            "action": "write_log",
            "resource": fault_resource,
            "resource_type": "database",
            "human_present": False,
            "emergency_flag": False,
            "location": zone_of(fault_resource),
            "is_anomaly": False,
            "anomaly_type": "benign_irregular",
            "scenario_id": "",
            "production_state": "active",
            "shift_id": schedule.shift_id_at(now),
            "correlation_id": "",
        })

        candidates = [t for t in technician_agents if zone in technician_zones.get(t["entity_id"], set())]
        on_shift = [t for t in candidates if is_on_shift(technician_shift_windows, t["entity_id"], now)]
        if not on_shift:
            on_shift = [t for t in technician_agents if is_on_shift(technician_shift_windows, t["entity_id"], now)]
        off_shift_response = not on_shift
        technician = (on_shift or technician_agents)[rng.integers(0, len(on_shift or technician_agents))]

        response_delay = rng.uniform(*FAULT_RESPONSE_DELAY_RANGE)
        t = now + response_delay
        pools = resource_pools(technician["authorized_resources"])
        zone_pools = {rt: [r for r in resources if zone_of(r) == zone] for rt, resources in pools.items()}
        zone_pools = {rt: rs for rt, rs in zone_pools.items() if rs}
        if not zone_pools:
            zone_pools = pools
        n_actions = int(rng.integers(3, 7))
        session_id = f"sess_{technician['entity_id']}_faultresp_{len(fault_log):04d}"
        for i in range(n_actions):
            if i > 0:
                t += float(intra_gaps(rng, 1, role=technician["subtype"])[0])
            from agent_actions import choose_human_action
            action, resource, rtype = choose_human_action(rng, zone_pools, technician["subtype"])
            if action is None:
                continue
            log_rows.append({
                "timestamp": t,
                "session_id": session_id,
                "user_id": technician["entity_id"],
                "agent_type": "human",
                "robot_type": "",
                "human_role": technician["subtype"],
                "action": action,
                "resource": resource,
                "resource_type": rtype,
                "human_present": True,
                "emergency_flag": False,
                "location": zone_of(resource),
                "is_anomaly": False,
                "anomaly_type": "benign_irregular" if off_shift_response else "",
                "scenario_id": "",
                "production_state": schedule.state_at(t),
                "shift_id": schedule.shift_id_at(t),
                "correlation_id": "",
            })
        fault_log.append({"timestamp": now, "robot": robot["entity_id"], "zone": zone,
                           "technician": technician["entity_id"], "off_shift_response": off_shift_response})


def main():
    agents = json.loads((DATA_DIR / "agent_profiles.json").read_text())
    schedule = ProductionSchedule(NUM_DAYS, SEED)

    print("Building human calendar-driven schedule...")
    human_rows, occupancy, technician_shift_windows = build_human_rows(agents, schedule, SEED)
    log_rows = list(human_rows)

    robot_agents = [a for a in agents if a["entity_type"] == "robot" and a["subtype"] != "safety_plc"]
    plc_agents = [a for a in agents if a["subtype"] == "safety_plc"]
    technician_agents = [a for a in agents if a["subtype"] == "technician"]
    technician_zones = {
        a["entity_id"]: {zone_of(r) for r in a["typical_resources"]} - {a["home_zone"]}
        for a in technician_agents
    }

    logging_notes = {"robot_types": {}, "safety_plc": {}}
    env = simpy.Environment()

    for agent in robot_agents:
        raw = agent["cycle_time"]["params"]
        factor = solve_batch_factor(agent["cycle_time"]["mean_seconds"],
                                     TARGET_ROWS_PER_DAY_ROBOT[agent["subtype"]], ACTIVE_SECONDS_PER_DAY)
        params = logged_gap_params(raw, factor)
        logging_notes["robot_types"].setdefault(agent["subtype"], {
            "batch_factor": factor,
            "raw_cycle_seconds": agent["cycle_time"]["mean_seconds"],
            "logged_gap_mean_seconds": params["loc"] + params["shape"] * params["scale"],
            "target_rows_per_day_per_unit": TARGET_ROWS_PER_DAY_ROBOT[agent["subtype"]],
        })
        rng = np.random.default_rng(stable_seed(SEED, agent["entity_id"]))
        env.process(robot_process(env, agent, params, schedule, occupancy, log_rows, rng))

    for agent in plc_agents:
        raw = agent["cycle_time"]["params"]
        factor = solve_batch_factor(agent["cycle_time"]["mean_seconds"], TARGET_ROWS_PER_DAY_PLC, FULL_SECONDS_PER_DAY)
        params = logged_gap_params(raw, factor)
        logging_notes["safety_plc"] = {
            "batch_factor": factor,
            "raw_cycle_seconds": agent["cycle_time"]["mean_seconds"],
            "logged_gap_mean_seconds": params["loc"] + params["shape"] * params["scale"],
            "target_rows_per_day_per_unit": TARGET_ROWS_PER_DAY_PLC,
        }
        rng = np.random.default_rng(stable_seed(SEED, agent["entity_id"]))
        env.process(plc_process(env, agent, params, schedule, log_rows, rng))

    fault_log = []
    fault_rng = np.random.default_rng(SEED + 999)
    env.process(fault_process(env, robot_agents, technician_agents, technician_zones,
                               technician_shift_windows, schedule, log_rows, fault_rng, fault_log))

    print("Running SimPy environment over 28 simulated days...")
    env.run(until=schedule.total_seconds)
    print(f"  {len(fault_log)} equipment faults generated and dispatched.")

    log_rows.sort(key=lambda r: r["timestamp"])
    last_action = {}
    for i, row in enumerate(log_rows, start=1):
        row["log_id"] = f"log_{i:07d}"
        row["previous_action"] = last_action.get(row["user_id"], "")
        last_action[row["user_id"]] = row["action"]
        row["timestamp"] = (START_DATE + pd.Timedelta(seconds=row["timestamp"])).strftime("%Y-%m-%dT%H:%M:%S.%f")

    columns = [
        "log_id", "timestamp", "session_id", "user_id", "agent_type", "robot_type",
        "human_role", "action", "resource", "resource_type", "human_present",
        "emergency_flag", "location", "previous_action", "is_anomaly", "anomaly_type",
        "scenario_id", "production_state", "shift_id", "correlation_id",
    ]
    df = pd.DataFrame(log_rows)[columns]

    DATA_DIR.mkdir(exist_ok=True)
    out_path = DATA_DIR / "access_logs.csv"
    df.to_csv(out_path, index=False)
    notes_path = DATA_DIR / "step3_logging_notes.json"
    notes_path.write_text(json.dumps(logging_notes, indent=2))

    print(f"Wrote {out_path} ({len(df)} rows)")
    print(f"Wrote {notes_path}")
    print(df["agent_type"].value_counts())
    print(df["is_anomaly"].value_counts())
    print(df["anomaly_type"].value_counts())


if __name__ == "__main__":
    main()
