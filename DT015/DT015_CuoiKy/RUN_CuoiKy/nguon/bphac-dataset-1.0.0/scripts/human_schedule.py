"""
Deterministic calendar-driven generation of human log rows (Step 3).

Human "shift_routine" / "rounds_and_approvals" work is fundamentally
calendar-driven, not something that needs to react to plant physics in real
time, so it is generated here as a precomputed pass rather than as SimPy
processes (SimPy is used in step3_simulate.py for the parts that genuinely
are discrete-event: robots, the safety PLCs, and the fault process).
Technician fault-RESPONSE rows are the one place humans react to the live
simulation -- those are appended afterwards from the fault process's own
SimPy-generated events, in step3_simulate.py, not here.

Timing model, per the guideline's explicit requirement: intra-session gaps
are log-normal (bursty), never Gaussian; inter-session gaps emerge from
placing sessions at shift-anchored points (start-of-shift, periodic,
lunch-avoiding, end-of-shift / rounds / approvals) which are naturally tens
of minutes to hours apart -- i.e. "long inter-session gaps" falls out of the
shift structure itself rather than a second hand-tuned heavy-tail formula.
"""

import zlib

import numpy as np

from agent_actions import choose_human_action, resource_pools
from plant_layout import zone_of
from production_schedule import DAY_SECONDS, SHIFT_A_START, SHIFT_A_END, SHIFT_B_END
from config import (
    INTRA_SESSION_GAP_MU, INTRA_SESSION_GAP_SIGMA, INTRA_SESSION_GAP_MIN, INTRA_SESSION_GAP_MAX,
    ROLE_INTRA_GAP_PARAMS, FAT_FINGER_PROB, SHIFT_SWAP_PROB,
)


def stable_seed(base_seed: int, entity_id: str) -> int:
    """Deterministic per-agent seed. Python's builtin hash() is randomized
    per-process (PYTHONHASHSEED), which would silently break reproducibility."""
    return base_seed + (zlib.crc32(entity_id.encode()) % 1_000_000)


SHIFT_BOUNDS = {
    "shift_A": (SHIFT_A_START, SHIFT_A_END),
    "shift_B": (SHIFT_A_END, SHIFT_B_END),
}


def intra_gaps(rng, n: int, role: str = None) -> np.ndarray:
    params = ROLE_INTRA_GAP_PARAMS.get(role)
    mu = params["mu"] if params else INTRA_SESSION_GAP_MU
    sigma = params["sigma"] if params else INTRA_SESSION_GAP_SIGMA
    gaps = rng.lognormal(mu, sigma, size=n)
    return np.clip(gaps, INTRA_SESSION_GAP_MIN, INTRA_SESSION_GAP_MAX)


def emit_session(rows, rng, agent, anchor_t, n_actions, session_id, benign_tag,
                  schedule, day, use_authorized_for_fatfinger=True):
    typical_pool = resource_pools(agent["typical_resources"])
    authorized_pool = resource_pools(agent["authorized_resources"]) if use_authorized_for_fatfinger else typical_pool
    not_typical = {
        rtype: [r for r in resources if r not in agent["typical_resources"]]
        for rtype, resources in authorized_pool.items()
    }

    t = anchor_t
    for i in range(n_actions):
        if i > 0:
            t += float(intra_gaps(rng, 1, role=agent["subtype"])[0])

        row_benign = benign_tag
        is_fatfinger = rng.random() < FAT_FINGER_PROB
        if is_fatfinger and any(not_typical.values()):
            candidate_types = [rt for rt, resources in not_typical.items() if resources]
            rtype = candidate_types[rng.integers(0, len(candidate_types))]
            resource = not_typical[rtype][rng.integers(0, len(not_typical[rtype]))]
            action, _, _ = choose_human_action(rng, {rtype: [resource]}, agent["subtype"])
            row_benign = "benign_irregular"
        else:
            action, resource, rtype = choose_human_action(rng, typical_pool, agent["subtype"])
        if action is None:
            continue

        rows.append({
            "timestamp": t,
            "session_id": session_id,
            "user_id": agent["entity_id"],
            "agent_type": "human",
            "robot_type": "",
            "human_role": agent["subtype"],
            "action": action,
            "resource": resource,
            "resource_type": rtype,
            "human_present": True,
            "emergency_flag": schedule.state_at(t) == "e_stop",
            "location": zone_of(resource),
            "is_anomaly": False,
            "anomaly_type": row_benign or "",
            "scenario_id": "",
            "production_state": schedule.state_at(t),
            "shift_id": schedule.shift_id_at(t),
            "correlation_id": "",
        })


def generate_operator_day(rows, rng, agent, day, schedule, session_counter):
    swapped = rng.random() < SHIFT_SWAP_PROB["operator"]
    effective_shift = _other_shift(agent["shift"]) if swapped else agent["shift"]
    start, end = SHIFT_BOUNDS[effective_shift]
    d0 = day * DAY_SECONDS
    shift_start, shift_end = d0 + start, d0 + end
    weekend = schedule.is_weekend(shift_start)
    day_tag = "benign_irregular" if swapped else None

    session_counter[0] += 1
    emit_session(rows, rng, agent, shift_start + rng.uniform(0, 900),
                 rng.integers(5, 12), f"sess_{agent['entity_id']}_{session_counter[0]:05d}",
                 day_tag, schedule, day)

    if not weekend:
        n_periodic = rng.integers(3, 6)
        duration = shift_end - shift_start
        for k in range(1, n_periodic + 1):
            t = shift_start + k * duration / (n_periodic + 1)
            if abs(t - (shift_start + 4 * 3600)) < 1800:
                t += 1900
            session_counter[0] += 1
            emit_session(rows, rng, agent, t, rng.integers(5, 12),
                         f"sess_{agent['entity_id']}_{session_counter[0]:05d}",
                         day_tag, schedule, day)

    if schedule.is_monday_catchup(shift_start):
        session_counter[0] += 1
        emit_session(rows, rng, agent, shift_start + rng.uniform(900, 1800),
                     rng.integers(6, 10), f"sess_{agent['entity_id']}_{session_counter[0]:05d}",
                     "benign_irregular", schedule, day)

    session_counter[0] += 1
    emit_session(rows, rng, agent, shift_end - rng.uniform(300, 1200),
                 rng.integers(5, 10), f"sess_{agent['entity_id']}_{session_counter[0]:05d}",
                 day_tag, schedule, day)


def generate_technician_baseline_day(rows, rng, agent, day, schedule, session_counter):
    start, end = SHIFT_BOUNDS[agent["shift"]]
    d0 = day * DAY_SECONDS
    shift_start, shift_end = d0 + start, d0 + end

    session_counter[0] += 1
    emit_session(rows, rng, agent, shift_start + rng.uniform(0, 900), rng.integers(5, 9),
                 f"sess_{agent['entity_id']}_{session_counter[0]:05d}", None, schedule, day)

    n_patrols = 3
    duration = shift_end - shift_start
    for k in range(1, n_patrols + 1):
        t = shift_start + k * duration / (n_patrols + 1)
        session_counter[0] += 1
        emit_session(rows, rng, agent, t, rng.integers(6, 10),
                     f"sess_{agent['entity_id']}_{session_counter[0]:05d}", None, schedule, day)


def generate_supervisor_day(rows, rng, agent, day, schedule, session_counter):
    swapped = rng.random() < SHIFT_SWAP_PROB["supervisor"]
    effective_shift = _other_shift(agent["shift"]) if swapped else agent["shift"]
    start, end = SHIFT_BOUNDS[effective_shift]
    d0 = day * DAY_SECONDS
    shift_start, shift_end = d0 + start, d0 + end
    day_tag = "benign_irregular" if swapped else None

    n_rounds = 3
    duration = shift_end - shift_start
    for k in range(n_rounds):
        t = shift_start + (k + 1) * duration / (n_rounds + 1)
        session_counter[0] += 1
        emit_session(rows, rng, agent, t, rng.integers(7, 13),
                     f"sess_{agent['entity_id']}_{session_counter[0]:05d}", day_tag, schedule, day)

    session_counter[0] += 1
    emit_session(rows, rng, agent, shift_start + rng.uniform(300, 900), rng.integers(4, 7),
                 f"sess_{agent['entity_id']}_{session_counter[0]:05d}", day_tag, schedule, day)

    if schedule.is_monday_catchup(shift_start):
        session_counter[0] += 1
        emit_session(rows, rng, agent, shift_start + rng.uniform(1800, 2700), rng.integers(5, 8),
                     f"sess_{agent['entity_id']}_{session_counter[0]:05d}", "benign_irregular", schedule, day)


def _other_shift(shift: str) -> str:
    return "shift_B" if shift == "shift_A" else "shift_A"


def build_human_rows(agents: list, schedule, seed: int):
    rows = []
    occupancy = {}  # zone -> list of (start, end)
    technician_shift_windows = []  # list of (entity_id, start, end, assigned_zones)

    for agent in agents:
        if agent["entity_type"] != "human":
            continue
        rng = np.random.default_rng(stable_seed(seed, agent["entity_id"]))
        session_counter = [0]
        agent_rows_start = len(rows)

        for day in range(schedule.num_days):
            if agent["subtype"] == "operator":
                generate_operator_day(rows, rng, agent, day, schedule, session_counter)
            elif agent["subtype"] == "technician":
                generate_technician_baseline_day(rows, rng, agent, day, schedule, session_counter)
                start, end = SHIFT_BOUNDS[agent["shift"]]
                technician_shift_windows.append(
                    (agent["entity_id"], day * DAY_SECONDS + start, day * DAY_SECONDS + end)
                )
            elif agent["subtype"] == "supervisor":
                generate_supervisor_day(rows, rng, agent, day, schedule, session_counter)

        for row in rows[agent_rows_start:]:
            occupancy.setdefault(row["location"], []).append((row["timestamp"] - 1, row["timestamp"] + 1))

    for zone in occupancy:
        occupancy[zone].sort()

    return rows, occupancy, technician_shift_windows


def human_present_at(occupancy: dict, zone: str, t: float, window: float = 60.0) -> bool:
    intervals = occupancy.get(zone)
    if not intervals:
        return False
    import bisect
    starts = [iv[0] for iv in intervals]
    idx = bisect.bisect_right(starts, t + window)
    for i in range(max(0, idx - 5), min(len(intervals), idx + 1)):
        s, e = intervals[i]
        if s - window <= t <= e + window:
            return True
    return False
