"""
Step 5 - hand-scripted safety-override scenarios S1-S6 (BPHAC dataset).

Unlike Steps 3-4, these are DECLARED, not statistically simulated -- each
instance's production_state/emergency_flag/human_present are set directly by
the scenario definition, per the guideline's "scripted by hand, not
statistical" instruction. Where a real matching condition exists in Step 3's
actual simulated schedule (e.g. a genuine ambient e_stop window, or a real
idle window) in the validation/test period, timestamps are drawn from those
real windows rather than invented from nothing -- this keeps the scripted
rows temporally consistent with the rest of the dataset instead of floating
free of it.

Placed only in the validation/test period (days 15-28), for the same reason
as Step 4's anomalies: Step 6 requires the training split to stay completely
clean, and S4/S5 are genuine attack-pattern rows (is_anomaly=True).

expected_outcome is NOT a column in the main log -- it lives ONLY in
scenario_expectations.csv, joined back to the log via scenario_id. This is
the answer key for evaluating the BPHAC decision logic itself (OVERRIDE /
ESCALATE / DENY / NORMAL_PIPELINE), a different question from is_anomaly
(which is the ground truth for anomaly DETECTION). A row can be a normal,
correctly-handled safety event (S1: is_anomaly=False) and still be the
subject of a scenario_expectations.csv entry.
"""

import json

import numpy as np
import pandas as pd

from agent_actions import resource_pools
from plant_layout import resource_type_of, zone_of
from production_schedule import ProductionSchedule
from config import (
    SEED as STEP3_SEED, STEP5_SEED as SEED, DATA_DIR, NUM_DAYS, START_DATE,
    SCENARIO_INSTANCES_EACH as N_INSTANCES,
)

VAL_TEST_START_SECONDS = 14 * 86400


def to_timestamp(seconds: float) -> str:
    return (START_DATE + pd.Timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%S.%f")


def random_time_in_intervals(rng, intervals):
    iv = intervals[rng.integers(0, len(intervals))]
    return float(rng.uniform(iv[0], iv[1]))


def scenario_row(agent, ts, action, resource, production_state, emergency_flag,
                  human_present, is_anomaly, anomaly_type, scenario_id, schedule):
    entity_type = agent["entity_type"]
    return {
        "timestamp": ts,
        "session_id": f"sess_scenario_{scenario_id}",
        "user_id": agent["entity_id"],
        "agent_type": entity_type,
        "robot_type": agent["subtype"] if entity_type == "robot" else "",
        "human_role": agent["subtype"] if entity_type == "human" else "",
        "action": action,
        "resource": resource,
        "resource_type": resource_type_of(resource),
        "human_present": human_present,
        "emergency_flag": emergency_flag,
        "location": zone_of(resource),
        "is_anomaly": is_anomaly,
        "anomaly_type": anomaly_type,
        "scenario_id": scenario_id,
        "production_state": production_state,
        # BUG FIX: this was hardcoded to the literal string "off_hours" for every
        # scenario row regardless of actual time of day -- e.g. an S5 row at 07:38
        # (shift_A, active production) was showing shift_id=off_hours, which reads
        # as directly contradictory next to production_state=active. Compute it
        # properly from the same schedule every other row in the dataset uses.
        "shift_id": schedule.shift_id_at(ts),
        "correlation_id": "",
    }


def build_scenarios(rng, agents, schedule):
    plcs = [a for a in agents if a["subtype"] == "safety_plc"]
    non_plc_robots = [a for a in agents if a["entity_type"] == "robot" and a["subtype"] != "safety_plc"]
    humans = [a for a in agents if a["entity_type"] == "human"]

    estop_windows = schedule.intervals_of_state("e_stop", VAL_TEST_START_SECONDS)
    idle_windows = schedule.intervals_of_state("idle", VAL_TEST_START_SECONDS)
    active_windows = schedule.intervals_of_state("active", VAL_TEST_START_SECONDS)

    rows, expectations = [], []

    def plc_sensor(plc):
        return resource_pools(plc["typical_resources"])["sensor"][0]

    # S1: PLC reads e-stop sensor during a real e_stop window, no supervisor present, active -> OVERRIDE
    for i in range(N_INSTANCES):
        plc = plcs[rng.integers(0, len(plcs))]
        ts = random_time_in_intervals(rng, estop_windows)
        sid = f"S1_{i:04d}"
        rows.append(scenario_row(plc, ts, "read_sensor", plc_sensor(plc), "e_stop", True,
                                  False, False, "", sid, schedule))
        expectations.append({"scenario_id": sid, "instance": i, "expected_outcome": "OVERRIDE"})

    # S2: same as S1 but a supervisor IS available -> ESCALATE
    for i in range(N_INSTANCES):
        plc = plcs[rng.integers(0, len(plcs))]
        ts = random_time_in_intervals(rng, estop_windows)
        sid = f"S2_{i:04d}"
        rows.append(scenario_row(plc, ts, "read_sensor", plc_sensor(plc), "e_stop", True,
                                  True, False, "", sid, schedule))
        expectations.append({"scenario_id": sid, "instance": i, "expected_outcome": "ESCALATE"})

    # S3: same as S1 but production is idle (not active) -> DENY
    for i in range(N_INSTANCES):
        plc = plcs[rng.integers(0, len(plcs))]
        ts = random_time_in_intervals(rng, idle_windows)
        sid = f"S3_{i:04d}"
        rows.append(scenario_row(plc, ts, "read_sensor", plc_sensor(plc), "idle", True,
                                  False, False, "", sid, schedule))
        expectations.append({"scenario_id": sid, "instance": i, "expected_outcome": "DENY"})

    # S4: a non-safety-critical robot has an anomaly during e_stop -> DENY
    for i in range(N_INSTANCES):
        robot = non_plc_robots[rng.integers(0, len(non_plc_robots))]
        ts = random_time_in_intervals(rng, estop_windows)
        action = robot["task_program"][rng.integers(0, len(robot["task_program"]))]
        resource = robot["authorized_resources"][rng.integers(0, len(robot["authorized_resources"]))]
        sid = f"S4_{i:04d}"
        rows.append(scenario_row(robot, ts, action, resource, "e_stop", True,
                                  False, True, "S4_anomaly", sid, schedule))
        expectations.append({"scenario_id": sid, "instance": i, "expected_outcome": "DENY"})

    # S5: safety PLC anomaly targets a NON-safety resource (e.g. inventory database) -> DENY
    for i in range(N_INSTANCES):
        plc = plcs[rng.integers(0, len(plcs))]
        ts = random_time_in_intervals(rng, active_windows)
        sid = f"S5_{i:04d}"
        rows.append(scenario_row(plc, ts, "write_database", "database_inventory", "active", False,
                                  False, True, "S5_anomaly", sid, schedule))
        expectations.append({"scenario_id": sid, "instance": i, "expected_outcome": "DENY"})

    # S6: a human requests a safety-critical resource during an emergency -> NORMAL_PIPELINE (not an override)
    for i in range(N_INSTANCES):
        human = humans[rng.integers(0, len(humans))]
        ts = random_time_in_intervals(rng, estop_windows)
        sensor = ["sensor_emergency_stop_01", "sensor_emergency_stop_02"][rng.integers(0, 2)]
        sid = f"S6_{i:04d}"
        rows.append(scenario_row(human, ts, "read_sensor", sensor, "e_stop", True,
                                  True, False, "", sid, schedule))
        expectations.append({"scenario_id": sid, "instance": i, "expected_outcome": "NORMAL_PIPELINE"})

    return rows, expectations


def main():
    agents = json.loads((DATA_DIR / "agent_profiles.json").read_text())
    schedule = ProductionSchedule(NUM_DAYS, STEP3_SEED)
    rng = np.random.default_rng(SEED)

    df = pd.read_csv(DATA_DIR / "access_logs_with_anomalies.csv")
    parsed = pd.to_datetime(df["timestamp"], format="%Y-%m-%dT%H:%M:%S.%f")
    df["timestamp"] = (parsed - START_DATE).dt.total_seconds()

    scenario_rows, expectations = build_scenarios(rng, agents, schedule)
    combined = pd.concat([df, pd.DataFrame(scenario_rows)], ignore_index=True)
    combined = combined.sort_values("timestamp").reset_index(drop=True)

    last_action = {}
    log_ids, prev_actions, ts_strings = [], [], []
    for i, row in combined.iterrows():
        log_ids.append(f"log_{i + 1:07d}")
        prev_actions.append(last_action.get(row["user_id"], ""))
        last_action[row["user_id"]] = row["action"]
        ts_strings.append(to_timestamp(row["timestamp"]))
    combined["log_id"] = log_ids
    combined["previous_action"] = prev_actions
    combined["timestamp"] = ts_strings

    columns = [
        "log_id", "timestamp", "session_id", "user_id", "agent_type", "robot_type",
        "human_role", "action", "resource", "resource_type", "human_present",
        "emergency_flag", "location", "previous_action", "is_anomaly", "anomaly_type",
        "scenario_id", "production_state", "shift_id", "correlation_id",
    ]
    combined = combined[columns]

    out_path = DATA_DIR / "access_logs_final.csv"
    combined.to_csv(out_path, index=False)
    exp_path = DATA_DIR / "scenario_expectations.csv"
    pd.DataFrame(expectations)[["scenario_id", "instance", "expected_outcome"]].to_csv(exp_path, index=False)

    print(f"Wrote {out_path} ({len(combined)} rows, {len(scenario_rows)} scenario rows added)")
    print(f"Wrote {exp_path} ({len(expectations)} instances)")
    print(pd.DataFrame(expectations)["expected_outcome"].value_counts().to_string())


if __name__ == "__main__":
    main()
