"""Step 2 acceptance test: validate data/agent_profiles.json."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILES_PATH = ROOT / "data" / "agent_profiles.json"

EXPECTED_SUBTYPE_COUNTS = {
    "assembly_robot": 16,
    "camera_robot": 10,
    "inspection_robot": 8,
    "transport_robot": 6,
    "safety_plc": 2,
    "operator": 14,
    "technician": 8,
    "supervisor": 3,
}
SHARED_FIELDS = {
    "entity_id", "entity_type", "subtype", "home_zone", "shift",
    "authorized_resources", "typical_resources", "safety_critical",
}
ROBOT_ONLY_FIELDS = {"task_program", "cycle_time", "mobility", "fault_rate"}
HUMAN_ONLY_FIELDS = {"work_pattern", "certification_level", "experience_years", "absence_rate"}
FORBIDDEN_FIELDS = {"predictability"}


def main() -> int:
    failures = []
    agents = json.loads(PROFILES_PATH.read_text())

    if len(agents) != 67:
        failures.append(f"expected 67 total agents, got {len(agents)}")

    counts = {}
    seen_ids = set()
    for agent in agents:
        counts[agent["subtype"]] = counts.get(agent["subtype"], 0) + 1

        eid = agent["entity_id"]
        if eid in seen_ids:
            failures.append(f"duplicate entity_id {eid}")
        seen_ids.add(eid)

        missing_shared = SHARED_FIELDS - agent.keys()
        if missing_shared:
            failures.append(f"{eid}: missing shared fields {missing_shared}")

        present_forbidden = FORBIDDEN_FIELDS & agent.keys()
        if present_forbidden:
            failures.append(f"{eid}: has forbidden hand-authored field(s) {present_forbidden}")

        if agent["entity_type"] == "robot":
            missing = ROBOT_ONLY_FIELDS - agent.keys()
            if missing:
                failures.append(f"{eid}: robot missing fields {missing}")
            if not isinstance(agent.get("task_program"), list) or not agent["task_program"]:
                failures.append(f"{eid}: task_program must be a non-empty ordered list")
        elif agent["entity_type"] == "human":
            missing = HUMAN_ONLY_FIELDS - agent.keys()
            if missing:
                failures.append(f"{eid}: human missing fields {missing}")
        else:
            failures.append(f"{eid}: unexpected entity_type {agent['entity_type']!r}")

        authorized = set(agent["authorized_resources"])
        typical = set(agent["typical_resources"])
        if not typical.issubset(authorized):
            failures.append(f"{eid}: typical_resources is not a subset of authorized_resources")
        if typical == authorized:
            failures.append(f"{eid}: typical_resources is identical to authorized_resources (must be a real subset)")
        if not typical:
            failures.append(f"{eid}: typical_resources is empty")

    for subtype, expected in EXPECTED_SUBTYPE_COUNTS.items():
        actual = counts.get(subtype, 0)
        if actual != expected:
            failures.append(f"subtype {subtype}: expected {expected}, got {actual}")

    # PLCs must never be authorized for a non-safety resource (needed for Step 5's S5 scenario to mean anything)
    for agent in agents:
        if agent["subtype"] == "safety_plc":
            non_safety = [
                r for r in agent["authorized_resources"]
                if not (r.startswith("sensor_emergency_stop") or r.startswith("actuator_safety_relay") or r == "database_alerts")
            ]
            if non_safety:
                failures.append(f"{agent['entity_id']}: safety PLC authorized for non-safety resource(s) {non_safety}")

    print("=" * 70)
    print("STEP 2 ACCEPTANCE TEST -- agent_profiles.json")
    print("=" * 70)
    print(f"Total agents: {len(agents)}")
    for subtype, expected in EXPECTED_SUBTYPE_COUNTS.items():
        print(f"  {subtype:16s} expected={expected:3d}  actual={counts.get(subtype, 0):3d}")
    print("-" * 70)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} issue(s))")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("RESULT: PASS - counts correct, shared/role-specific fields present, "
          "no forbidden fields, typical_resources is a genuine subset of "
          "authorized_resources for every agent, PLCs hold no non-safety authorization.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
