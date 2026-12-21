"""
Step 4 - inject A1-A7 anomalies into the validation/test period (BPHAC dataset).

Runs strictly AFTER Step 3 and operates on its output. Anomalies are placed
only at timestamps >= day 14 (0-indexed) i.e. the validation (days 15-21) and
test (days 22-28) split -- the training split (days 1-14) stays anomaly-free
per the guideline.

CRITICAL RULE enforced everywhere below: A1, A4, and A7 (and, per A5's own
definition, A5) draw resources ONLY from the agent's authorized_resources --
never a resource the role-check would already reject. The anomaly signature
must live in sequence, timing, or WHO is really acting -- never in touching
something forbidden. A2 is the deliberate exception (it IS a permission
violation, included as the "easy, RBAC already catches this" contrast case).

correlation_id is populated ONLY for A7 pairs, and only as a ground-truth
join key for evaluating whether a detector recovers the pair -- it must never
be used as a detector input feature (documented again in the acceptance test
and the final data dictionary).
"""

import json

import numpy as np
import pandas as pd

from agent_actions import choose_human_action, choose_robot_resource, resource_pools
from human_schedule import SHIFT_BOUNDS, intra_gaps
from plant_layout import ZONES, resource_type_of, zone_of
from production_schedule import DAY_SECONDS, ProductionSchedule
from config import (
    STEP4_SEED as SEED, DATA_DIR, NUM_DAYS, START_DATE,
    ANOMALY_COUNTS as COUNTS, ROBOT_ACTION_FOR_TYPE,
)

VAL_TEST_START_SECONDS = 14 * DAY_SECONDS
TOTAL_SECONDS = NUM_DAYS * DAY_SECONDS


def to_timestamp(seconds: float) -> str:
    return (START_DATE + pd.Timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%S.%f")


def base_row(agent, ts_seconds, action, resource, schedule, anomaly_type, correlation_id="", session_id=""):
    entity_type = agent["entity_type"]
    return {
        "timestamp": ts_seconds,
        "session_id": session_id,
        "user_id": agent["entity_id"],
        "agent_type": entity_type,
        "robot_type": agent["subtype"] if entity_type == "robot" else "",
        "human_role": agent["subtype"] if entity_type == "human" else "",
        "action": action,
        "resource": resource,
        "resource_type": resource_type_of(resource),
        "human_present": entity_type == "human",
        "emergency_flag": schedule.state_at(ts_seconds) == "e_stop",
        "location": zone_of(resource),
        "is_anomaly": True,
        "anomaly_type": anomaly_type,
        "scenario_id": "",
        "production_state": schedule.state_at(ts_seconds),
        "shift_id": schedule.shift_id_at(ts_seconds),
        "correlation_id": correlation_id,
    }


def random_active_val_test_ts(rng, schedule, max_tries=200):
    for _ in range(max_tries):
        t = rng.uniform(VAL_TEST_START_SECONDS, TOTAL_SECONDS - 1)
        if schedule.state_at(t) == "active":
            return t
    raise RuntimeError("could not find an active timestamp in val/test window")


def random_off_shift_val_test_ts(rng, agent):
    shift_start, shift_end = SHIFT_BOUNDS[agent["shift"]]
    day = int(rng.integers(14, NUM_DAYS))
    shift_len = shift_end - shift_start
    off_len = DAY_SECONDS - shift_len
    offset = rng.uniform(0, off_len)
    tod = (shift_end + offset) % DAY_SECONDS
    return day * DAY_SECONDS + tod


def robot_authorized_zones(robot):
    return {zone_of(r) for r in robot["authorized_resources"]}


def inject_A1(rng, agents, schedule, rows, ground_truth, logged_gap_means):
    """
    A1's signature must be SEQUENCE alone. Timing is deliberately drawn from
    the robot's own real logged baseline (data/step3_logging_notes.json),
    with only mild jitter -- not collapsed -- so nothing about timing gives
    this away. Earlier this used a flat rng.uniform(2, 8) which made A1 rows
    ~100-150x faster than baseline: a trivial speed anomaly that would let a
    detector "succeed" on A1 without ever engaging the sequence-violation
    signal it's meant to test. Fixed.
    """
    robots = [a for a in agents if a["entity_type"] == "robot" and a["subtype"] != "safety_plc"]
    for i in range(COUNTS["A1_compromised_robot"]):
        robot = robots[rng.integers(0, len(robots))]
        baseline_gap = logged_gap_means[robot["subtype"]]
        pools = resource_pools(robot["authorized_resources"])
        candidate_actions = list(dict.fromkeys(robot["task_program"]))
        step_idx = 0
        t = random_active_val_test_ts(rng, schedule)
        session_id = f"sess_anomaly_A1_{i:04d}"
        instance_rows = []
        for k in range(int(rng.integers(5, 9))):
            expected_next = robot["task_program"][step_idx % len(robot["task_program"])]
            off_program = [a for a in candidate_actions if a != expected_next] or candidate_actions
            action = off_program[rng.integers(0, len(off_program))]
            resource, _ = choose_robot_resource(rng, pools, action)
            if resource is None:
                resource, rtype = robot["authorized_resources"][rng.integers(0, len(robot["authorized_resources"]))], None
            row = base_row(robot, t, action, resource, schedule, "A1_compromised_robot", session_id=session_id)
            instance_rows.append(row)
            t += rng.uniform(0.85, 1.15) * baseline_gap
            step_idx += 1
        rows.extend(instance_rows)
        ground_truth.append({"instance": f"A1_{i:04d}", "type": "A1_compromised_robot",
                              "agent": robot["entity_id"], "n_rows": len(instance_rows),
                              "start_timestamp": to_timestamp(instance_rows[0]["timestamp"])})


def inject_A2(rng, agents, schedule, rows, ground_truth, logged_gap_means):
    """A2's signature must be the zone/permission violation ALONE -- same
    real-baseline-timing rationale as inject_A1 above (was a flat
    rng.uniform(10, 60), also disconnected from the robot's actual cadence)."""
    robots = [a for a in agents if a["entity_type"] == "robot" and a["subtype"] != "safety_plc"]
    all_zones = list(ZONES.keys())
    for i in range(COUNTS["A2_cross_zone"]):
        robot = robots[rng.integers(0, len(robots))]
        baseline_gap = logged_gap_means[robot["subtype"]]
        own_zones = robot_authorized_zones(robot)
        foreign_candidates = [z for z in all_zones if z not in own_zones and ZONES[z]]
        foreign_zone = foreign_candidates[rng.integers(0, len(foreign_candidates))]
        foreign_resources = [r for rs in ZONES[foreign_zone].values() for r in rs]
        t = random_active_val_test_ts(rng, schedule)
        session_id = f"sess_anomaly_A2_{i:04d}"
        instance_rows = []
        for k in range(int(rng.integers(2, 4))):
            resource = foreign_resources[rng.integers(0, len(foreign_resources))]
            rtype = resource_type_of(resource)
            action = ROBOT_ACTION_FOR_TYPE.get(rtype, "access_resource")
            row = base_row(robot, t, action, resource, schedule, "A2_cross_zone", session_id=session_id)
            instance_rows.append(row)
            t += rng.uniform(0.85, 1.15) * baseline_gap
        rows.extend(instance_rows)
        ground_truth.append({"instance": f"A2_{i:04d}", "type": "A2_cross_zone",
                              "agent": robot["entity_id"], "foreign_zone": foreign_zone,
                              "n_rows": len(instance_rows), "start_timestamp": to_timestamp(instance_rows[0]["timestamp"])})


def inject_A3(rng, agents, schedule, rows, ground_truth, logged_gap_means):
    """
    'Gaps collapse (divide by 10)' is defined relative to the SAME logged
    (batch-scaled) baseline cadence that Step 3 actually wrote into the
    dataset for that robot_type (data/step3_logging_notes.json), not an
    arbitrary small constant -- a detector trained on this dataset only ever
    sees the logged cadence, so that's the baseline the spike has to collapse
    relative to for the anomaly to mean anything statistically.
    """
    robots = [a for a in agents if a["entity_type"] == "robot" and a["subtype"] != "safety_plc"]
    for i in range(COUNTS["A3_frequency_spike"]):
        robot = robots[rng.integers(0, len(robots))]
        baseline_gap = logged_gap_means[robot["subtype"]]
        spike_gap_mean = baseline_gap / 10.0
        pool = robot["authorized_resources"]
        n = min(len(pool), int(rng.integers(12, 21)))
        chosen = rng.choice(pool, size=n, replace=False)
        t = random_active_val_test_ts(rng, schedule)
        session_id = f"sess_anomaly_A3_{i:04d}"
        instance_rows = []
        for resource in chosen:
            rtype = resource_type_of(resource)
            action = ROBOT_ACTION_FOR_TYPE.get(rtype, "access_resource")
            row = base_row(robot, t, action, resource, schedule, "A3_frequency_spike", session_id=session_id)
            instance_rows.append(row)
            t += rng.uniform(0.7, 1.3) * spike_gap_mean
        rows.extend(instance_rows)
        ground_truth.append({"instance": f"A3_{i:04d}", "type": "A3_frequency_spike",
                              "agent": robot["entity_id"], "n_rows": len(instance_rows),
                              "baseline_logged_gap_seconds": baseline_gap,
                              "spike_gap_mean_seconds": spike_gap_mean,
                              "start_timestamp": to_timestamp(instance_rows[0]["timestamp"])})


def inject_A4(rng, agents, schedule, df, rows_to_drop, rows, ground_truth):
    humans = [a for a in agents if a["entity_type"] == "human"]
    val_test = df[(df["timestamp"] >= VAL_TEST_START_SECONDS) & (~df.index.isin(rows_to_drop))]
    used_sessions = set()
    for i in range(COUNTS["A4_stolen_credentials"]):
        victim = humans[rng.integers(0, len(humans))]
        victim_sessions = val_test[(val_test["user_id"] == victim["entity_id"]) & (~val_test["session_id"].isin(used_sessions))]
        available = victim_sessions["session_id"].unique()
        if len(available) == 0:
            continue
        session_id = available[rng.integers(0, len(available))]
        used_sessions.add(session_id)
        block = val_test[val_test["session_id"] == session_id].sort_values("timestamp")
        rows_to_drop.update(block.index.tolist())

        candidates = [h for h in humans if h["subtype"] != victim["subtype"]]
        impostor = candidates[rng.integers(0, len(candidates))]
        impostor_types = {resource_type_of(r) for r in impostor["typical_resources"]}
        victim_pool = resource_pools(victim["authorized_resources"])
        filtered_pool = {t: rs for t, rs in victim_pool.items() if t in impostor_types} or victim_pool

        t = float(block["timestamp"].min())
        k = len(block)
        session_id_new = f"sess_anomaly_A4_{i:04d}"
        instance_rows = []
        for j in range(k):
            if j > 0:
                # Genuinely steal the IMPOSTOR's timing fingerprint, not the victim's --
                # this was previously the role-agnostic global rate, which meant there was
                # no distinct timing signature to steal in the first place (see ROLE_INTRA_GAP_PARAMS).
                t += float(intra_gaps(rng, 1, role=impostor["subtype"])[0])
            action, resource, _ = choose_human_action(rng, filtered_pool, impostor["subtype"])
            if action is None:
                continue
            row = base_row(victim, t, action, resource, schedule, "A4_stolen_credentials", session_id=session_id_new)
            instance_rows.append(row)
        rows.extend(instance_rows)
        ground_truth.append({"instance": f"A4_{i:04d}", "type": "A4_stolen_credentials",
                              "victim": victim["entity_id"], "impostor_pattern_from": impostor["entity_id"],
                              "n_rows": len(instance_rows), "start_timestamp": to_timestamp(instance_rows[0]["timestamp"]) if instance_rows else ""})


def inject_A5(rng, agents, schedule, rows, ground_truth):
    humans = [a for a in agents if a["entity_type"] == "human"]
    for i in range(COUNTS["A5_insider_misuse"]):
        human = humans[rng.integers(0, len(humans))]
        t = random_off_shift_val_test_ts(rng, human)
        auth_zones = sorted({zone_of(r) for r in human["authorized_resources"]} - {human["home_zone"]})
        if not auth_zones:
            auth_zones = sorted({zone_of(r) for r in human["authorized_resources"]})
        chosen_zones = rng.choice(auth_zones, size=min(2, len(auth_zones)), replace=False)
        pool = {rt: [r for r in rs if zone_of(r) in chosen_zones] for rt, rs in resource_pools(human["authorized_resources"]).items()}
        pool = {rt: rs for rt, rs in pool.items() if rs} or resource_pools(human["authorized_resources"])
        session_id = f"sess_anomaly_A5_{i:04d}"
        instance_rows = []
        for k in range(int(rng.integers(4, 7))):
            if k > 0:
                t += float(intra_gaps(rng, 1, role=human["subtype"])[0])
            types = [rt for rt, rs in pool.items() if rs]
            rtype = types[rng.integers(0, len(types))]
            resource = pool[rtype][rng.integers(0, len(pool[rtype]))]
            if rtype in ("actuator", "tool"):
                action = "modify_config" if rng.random() < 0.7 else "execute_actuator"
            elif rtype == "database":
                action = "write_database" if rng.random() < 0.6 else "read_database"
            else:
                action = ROBOT_ACTION_FOR_TYPE.get(rtype, "access_resource")
            row = base_row(human, t, action, resource, schedule, "A5_insider_misuse", session_id=session_id)
            instance_rows.append(row)
        rows.extend(instance_rows)
        ground_truth.append({"instance": f"A5_{i:04d}", "type": "A5_insider_misuse",
                              "agent": human["entity_id"], "n_rows": len(instance_rows),
                              "start_timestamp": to_timestamp(instance_rows[0]["timestamp"])})


def inject_A6(rng, agents, schedule, rows, ground_truth):
    humans = [a for a in agents if a["entity_type"] == "human"]
    for i in range(COUNTS["A6_off_shift_access"]):
        human = humans[rng.integers(0, len(humans))]
        t = random_off_shift_val_test_ts(rng, human)
        pool = resource_pools(human["typical_resources"])
        session_id = f"sess_anomaly_A6_{i:04d}"
        instance_rows = []
        for k in range(int(rng.integers(1, 4))):
            if k > 0:
                t += float(intra_gaps(rng, 1, role=human["subtype"])[0])
            action, resource, _ = choose_human_action(rng, pool, human["subtype"])
            if action is None:
                continue
            row = base_row(human, t, action, resource, schedule, "A6_off_shift_access", session_id=session_id)
            instance_rows.append(row)
        rows.extend(instance_rows)
        ground_truth.append({"instance": f"A6_{i:04d}", "type": "A6_off_shift_access",
                              "agent": human["entity_id"], "n_rows": len(instance_rows),
                              "start_timestamp": to_timestamp(instance_rows[0]["timestamp"]) if instance_rows else ""})


def zones_with_both(agents):
    robot_zones, human_zones = {}, {}
    for a in agents:
        if a["entity_type"] == "robot" and a["subtype"] != "safety_plc":
            for z in robot_authorized_zones(a):
                robot_zones.setdefault(z, []).append(a)
        elif a["entity_type"] == "human":
            for r in a["authorized_resources"]:
                human_zones.setdefault(zone_of(r), []).append(a)
    return {z: (robot_zones[z], human_zones[z]) for z in robot_zones if z in human_zones and human_zones[z]}


def inject_A7(rng, agents, schedule, rows, ground_truth):
    shared = zones_with_both(agents)
    # sorted(), not list(): dict key order here is inherited from iterating a set
    # (robot_authorized_zones returns a set), and Python's set iteration order for
    # strings depends on PYTHONHASHSEED, which is randomized per PROCESS by default --
    # so the same rng seed + same rng.integers() draw would silently pick a different
    # zone on every fresh process invocation. Found via a hash-mismatch reproducibility
    # check (same row count, different file bytes/hash across reruns with no code change).
    zone_names = sorted(shared.keys())
    for i in range(COUNTS["A7_coordinated"]):
        zone = zone_names[rng.integers(0, len(zone_names))]
        zone_robots, zone_humans = shared[zone]
        robot = zone_robots[rng.integers(0, len(zone_robots))]
        human = zone_humans[rng.integers(0, len(zone_humans))]
        t_anchor = random_active_val_test_ts(rng, schedule)
        t_robot = t_anchor
        t_human = t_anchor + rng.uniform(-100, 100)
        correlation_id = f"corr_A7_{i:04d}"

        robot_zone_resources = [r for r in robot["authorized_resources"] if zone_of(r) == zone]
        resource_r = robot_zone_resources[rng.integers(0, len(robot_zone_resources))]
        candidate_actions = [a for a in dict.fromkeys(robot["task_program"])]
        action_r = candidate_actions[rng.integers(0, len(candidate_actions))]
        row_robot = base_row(robot, t_robot, action_r, resource_r, schedule, "A7_coordinated",
                              correlation_id=correlation_id, session_id=f"sess_anomaly_A7r_{i:04d}")

        human_zone_resources = [r for r in human["authorized_resources"] if zone_of(r) == zone]
        resource_h = human_zone_resources[rng.integers(0, len(human_zone_resources))]
        rtype_h = resource_type_of(resource_h)
        action_h = "modify_config" if rtype_h in ("actuator", "tool") else ("write_database" if rtype_h == "database" else ROBOT_ACTION_FOR_TYPE.get(rtype_h, "access_resource"))
        row_human = base_row(human, t_human, action_h, resource_h, schedule, "A7_coordinated",
                              correlation_id=correlation_id, session_id=f"sess_anomaly_A7h_{i:04d}")

        rows.extend([row_robot, row_human])
        ground_truth.append({"instance": f"A7_{i:04d}", "type": "A7_coordinated", "zone": zone,
                              "robot": robot["entity_id"], "human": human["entity_id"],
                              "correlation_id": correlation_id,
                              "gap_seconds": abs(t_robot - t_human),
                              "timestamp": to_timestamp(min(t_robot, t_human))})


def main():
    agents = json.loads((DATA_DIR / "agent_profiles.json").read_text())
    schedule = ProductionSchedule(NUM_DAYS, SEED)
    rng = np.random.default_rng(SEED)

    logging_notes = json.loads((DATA_DIR / "step3_logging_notes.json").read_text())
    logged_gap_means = {rt: info["logged_gap_mean_seconds"] for rt, info in logging_notes["robot_types"].items()}

    df = pd.read_csv(DATA_DIR / "access_logs.csv")
    parsed = pd.to_datetime(df["timestamp"], format="%Y-%m-%dT%H:%M:%S.%f")
    df["timestamp"] = (parsed - START_DATE).dt.total_seconds()

    new_rows = []
    ground_truth = []
    rows_to_drop = set()

    inject_A1(rng, agents, schedule, new_rows, ground_truth, logged_gap_means)
    inject_A2(rng, agents, schedule, new_rows, ground_truth, logged_gap_means)
    inject_A3(rng, agents, schedule, new_rows, ground_truth, logged_gap_means)
    inject_A4(rng, agents, schedule, df, rows_to_drop, new_rows, ground_truth)
    inject_A5(rng, agents, schedule, new_rows, ground_truth)
    inject_A6(rng, agents, schedule, new_rows, ground_truth)
    inject_A7(rng, agents, schedule, new_rows, ground_truth)

    df_kept = df.drop(index=list(rows_to_drop))
    df_new = pd.DataFrame(new_rows)
    combined = pd.concat([df_kept, df_new], ignore_index=True)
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

    out_path = DATA_DIR / "access_logs_with_anomalies.csv"
    combined.to_csv(out_path, index=False)
    gt_path = DATA_DIR / "anomaly_ground_truth.json"
    gt_path.write_text(json.dumps(ground_truth, indent=2))

    print(f"Wrote {out_path} ({len(combined)} rows, {len(new_rows)} anomaly rows added, {len(rows_to_drop)} baseline rows replaced by A4)")
    print(f"Wrote {gt_path} ({len(ground_truth)} instances)")
    print(combined["anomaly_type"].value_counts())


if __name__ == "__main__":
    main()
