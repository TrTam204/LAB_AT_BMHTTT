"""
Step 2 - agent population and profiles (BPHAC dataset generator).

Builds 40 robots + 25 humans + 2 safety-critical PLCs, each as a structured
role profile (permission list + typical-use list + role-specific fields).
No hand-authored "predictability" label is included anywhere -- that is only
ever computed AFTER the log data exists (Step 6), never assigned upfront.

authorized_resources vs typical_resources is built from actual role/zone
structure (e.g. "certified for both assembly cells, but normally only works
in one"), never sampled from a distribution -- it is a role-permission
design decision, which is exactly what the guideline asks for.

Randomness is used ONLY for background numeric attributes that are not
themselves behavioral log data (experience_years, absence_rate, fault_rate
jitter) -- never for the authorized/typical resource split, never for
task_program, and there is no "predictability" or similar behavioral score
computed here.
"""

import json

import numpy as np

from plant_layout import ZONES, all_resources_in
from config import (
    SEED, CALIBRATION_PATH, DATA_DIR, ASSEMBLY_PAIR, INSPECTION_PAIR, LOGISTICS_PAIR,
    PRODUCTION_ZONES, PLC_CYCLE_TIME, ROBOT_FAULT_RATE_PER_DAY, PLC_FAULT_RATE_PER_DAY,
    EXPERIENCE_TRIANGULAR, ABSENCE_RATE_RANGE, WORK_PATTERN,
)


def certification_level(experience_years: float) -> str:
    if experience_years < 3:
        return "level_1"
    if experience_years <= 8:
        return "level_2"
    return "level_3"


def load_calibration() -> dict:
    return json.loads(CALIBRATION_PATH.read_text())["robot_types"]


def robot_cycle_time(calibration: dict, robot_type: str) -> dict:
    info = calibration[robot_type]
    return {
        "distribution": info["distribution"],
        "params": info["params"],
        "mean_seconds": info["mean_seconds"],
        "std_seconds": info["std_seconds"],
        "source": "literature_typical",
    }


def resources_by_type(zone: str, types) -> list:
    out = []
    for rtype in types:
        out.extend(ZONES[zone].get(rtype, []))
    return out


def make_assembly_robots(rng) -> list:
    agents = []
    for i in range(1, 17):
        home = "zone_assembly_a" if i <= 8 else "zone_assembly_b"
        other = ASSEMBLY_PAIR[1] if home == ASSEMBLY_PAIR[0] else ASSEMBLY_PAIR[0]
        typical = resources_by_type(home, ["actuator", "sensor", "tool"]) + [
            "database_production_log"
        ]
        authorized = typical + resources_by_type(other, ["actuator", "sensor", "tool"])
        rate = float(np.clip(rng.normal(ROBOT_FAULT_RATE_PER_DAY["assembly_robot"], 0.016), 0.01, 0.2))
        agents.append(
            {
                "entity_id": f"robot_assembly_{i:02d}",
                "entity_type": "robot",
                "subtype": "assembly_robot",
                "home_zone": home,
                "shift": "production_hours",
                "authorized_resources": authorized,
                "typical_resources": typical,
                "safety_critical": False,
                "task_program": ["read_sensor", "execute_actuator", "read_sensor", "write_log"],
                "cycle_time": None,  # filled by caller with calibration
                "mobility": "fixed",
                "fault_rate": round(rate, 4),
            }
        )
    return agents


def make_camera_robots(rng) -> list:
    zone_counts = [
        ("zone_assembly_a", 2, ASSEMBLY_PAIR[1]),
        ("zone_assembly_b", 2, ASSEMBLY_PAIR[0]),
        ("zone_inspection_a", 2, INSPECTION_PAIR[1]),
        ("zone_inspection_b", 2, INSPECTION_PAIR[0]),
        ("zone_warehouse", 1, LOGISTICS_PAIR[1]),
        ("zone_shipping", 1, LOGISTICS_PAIR[0]),
    ]
    agents = []
    idx = 1
    for zone, count, paired_zone in zone_counts:
        mounts = ZONES[zone]["camera"]
        own_dock = ZONES[zone]["dock"][:1]  # task_program's "move" step needs a dock-type resource
        for slot in range(count):
            own_mount = [mounts[slot]]
            typical = own_mount + own_dock + ["database_footage"]
            authorized = (
                typical
                + ZONES[paired_zone]["camera"]
                + ["database_alerts"]
            )
            rate = float(np.clip(rng.normal(ROBOT_FAULT_RATE_PER_DAY["camera_robot"], 0.006), 0.005, 0.1))
            agents.append(
                {
                    "entity_id": f"robot_camera_{idx:02d}",
                    "entity_type": "robot",
                    "subtype": "camera_robot",
                    "home_zone": zone,
                    "shift": "production_hours",
                    "authorized_resources": authorized,
                    "typical_resources": typical,
                    "safety_critical": False,
                    "task_program": ["move", "capture_image", "write_log", "move"],
                    "cycle_time": None,
                    "mobility": "mobile",
                    "fault_rate": round(rate, 4),
                }
            )
            idx += 1
    return agents


def make_inspection_robots(rng) -> list:
    home_secondary = [
        ("zone_inspection_a", "zone_assembly_a"),
        ("zone_inspection_a", "zone_assembly_a"),
        ("zone_inspection_b", "zone_assembly_b"),
        ("zone_inspection_b", "zone_assembly_b"),
        ("zone_assembly_a", "zone_inspection_a"),
        ("zone_assembly_a", "zone_inspection_a"),
        ("zone_assembly_b", "zone_inspection_b"),
        ("zone_assembly_b", "zone_inspection_b"),
    ]
    agents = []
    for i, (home, secondary) in enumerate(home_secondary, start=1):
        own_dock = ZONES[home]["dock"][:1]  # task_program's "move" step needs a dock-type resource
        typical = resources_by_type(home, ["sensor"]) + own_dock + ["database_quality_control"]
        authorized = typical + resources_by_type(secondary, ["sensor"])
        rate = float(np.clip(rng.normal(ROBOT_FAULT_RATE_PER_DAY["inspection_robot"], 0.012), 0.01, 0.15))
        agents.append(
            {
                "entity_id": f"robot_inspection_{i:02d}",
                "entity_type": "robot",
                "subtype": "inspection_robot",
                "home_zone": home,
                "shift": "production_hours",
                "authorized_resources": authorized,
                "typical_resources": typical,
                "safety_critical": False,
                "task_program": ["move", "read_sensor", "write_log", "move"],
                "cycle_time": None,
                "mobility": "mobile",
                "fault_rate": round(rate, 4),
            }
        )
    return agents


def make_transport_robots(rng) -> list:
    destinations = [
        "zone_assembly_a",
        "zone_assembly_b",
        "zone_inspection_a",
        "zone_inspection_b",
        "zone_shipping",
        "zone_shipping",
    ]
    all_docks = all_resources_in("zone_warehouse") + [
        d for z in PRODUCTION_ZONES for d in ZONES[z].get("dock", [])
    ]
    agents = []
    for i, dest in enumerate(destinations, start=1):
        # task_program's "read_sensor" step needs a sensor-type resource: the AGV scans the
        # load at its home warehouse dock (inventory scanner), consistent with "move,
        # read_sensor, write_log" describing pick-up-scan-confirm rather than a bare transit.
        typical = (
            ["agv_dock_warehouse", "sensor_inventory_scanner_01"]
            + ZONES[dest]["dock"]
            + ["database_inventory"]
        )
        authorized = list(dict.fromkeys(typical + all_docks + ["database_production_log"]))
        rate = float(np.clip(rng.normal(ROBOT_FAULT_RATE_PER_DAY["transport_robot"], 0.024), 0.02, 0.3))
        agents.append(
            {
                "entity_id": f"robot_transport_{i:02d}",
                "entity_type": "robot",
                "subtype": "transport_robot",
                "home_zone": "zone_warehouse",
                "shift": "production_hours",
                "authorized_resources": authorized,
                "typical_resources": typical,
                "safety_critical": False,
                "task_program": ["move", "read_sensor", "write_log"],
                "cycle_time": None,
                "mobility": "mobile",
                "fault_rate": round(rate, 4),
            }
        )
    return agents


def make_safety_plcs() -> list:
    pairs = [
        ("sensor_emergency_stop_01", "actuator_safety_relay_01",
         "sensor_emergency_stop_02", "actuator_safety_relay_02"),
        ("sensor_emergency_stop_02", "actuator_safety_relay_02",
         "sensor_emergency_stop_01", "actuator_safety_relay_01"),
    ]
    agents = []
    for i, (own_sensor, own_actuator, backup_sensor, backup_actuator) in enumerate(pairs, start=1):
        typical = [own_sensor, own_actuator, "database_alerts"]
        authorized = typical + [backup_sensor, backup_actuator]
        agents.append(
            {
                "entity_id": f"plc_safety_{i:02d}",
                "entity_type": "robot",
                "subtype": "safety_plc",
                "home_zone": "zone_safety_systems",
                "shift": "continuous",
                "authorized_resources": authorized,
                "typical_resources": typical,
                "safety_critical": True,
                "task_program": ["read_sensor", "write_log"],
                "cycle_time": PLC_CYCLE_TIME,
                "mobility": "fixed",
                "fault_rate": PLC_FAULT_RATE_PER_DAY,
            }
        )
    return agents


def make_operators(rng) -> list:
    zone_counts = [
        ("zone_assembly_a", 3),
        ("zone_assembly_b", 3),
        ("zone_inspection_a", 2),
        ("zone_inspection_b", 2),
        ("zone_warehouse", 2),
        ("zone_shipping", 2),
    ]
    pair_of = {
        "zone_assembly_a": "zone_assembly_b",
        "zone_assembly_b": "zone_assembly_a",
        "zone_inspection_a": "zone_inspection_b",
        "zone_inspection_b": "zone_inspection_a",
        "zone_warehouse": "zone_shipping",
        "zone_shipping": "zone_warehouse",
    }
    agents = []
    idx = 1
    lo, mode, hi = EXPERIENCE_TRIANGULAR["operator"]
    lo_a, hi_a = ABSENCE_RATE_RANGE["operator"]
    for zone, count in zone_counts:
        for slot in range(count):
            paired = pair_of[zone]
            typical = all_resources_in(zone) + ["database_production_log"]
            # drop camera/dock resources humans don't operate day to day
            typical = [r for r in typical if resource_role_relevant(zone, r)]
            authorized = list(
                dict.fromkeys(
                    typical
                    + [r for r in all_resources_in(paired) if resource_role_relevant(paired, r)]
                    + ["database_quality_control"]
                )
            )
            exp = float(rng.triangular(lo, mode, hi))
            shift = "shift_A" if idx % 2 == 1 else "shift_B"
            agents.append(
                {
                    "entity_id": f"human_operator_{idx:02d}",
                    "entity_type": "human",
                    "subtype": "operator",
                    "home_zone": zone,
                    "shift": shift,
                    "authorized_resources": authorized,
                    "typical_resources": typical,
                    "safety_critical": False,
                    "work_pattern": WORK_PATTERN["operator"],
                    "certification_level": certification_level(exp),
                    "experience_years": round(exp, 1),
                    "absence_rate": round(float(rng.uniform(lo_a, hi_a)), 4),
                }
            )
            idx += 1
    return agents


def resource_role_relevant(zone: str, resource_id: str) -> bool:
    """Humans operate actuators/sensors/tools/workstations, not raw camera mounts or AGV docks directly."""
    for rtype, resources in ZONES[zone].items():
        if resource_id in resources:
            return rtype in ("actuator", "sensor", "tool", "workstation", "database")
    return True


def make_technicians(rng) -> list:
    lo, mode, hi = EXPERIENCE_TRIANGULAR["technician"]
    lo_a, hi_a = ABSENCE_RATE_RANGE["technician"]
    agents = []
    for i in range(1, 9):
        assigned = [PRODUCTION_ZONES[(2 * (i - 1)) % 6], PRODUCTION_ZONES[(2 * (i - 1) + 1) % 6]]
        typical = ["tool_diagnostic_kit_01", "tool_diagnostic_kit_02", "database_maintenance_workorders"]
        for zone in assigned:
            typical += [r for r in all_resources_in(zone) if resource_role_relevant(zone, r)]
        typical = list(dict.fromkeys(typical))
        authorized = list(
            dict.fromkeys(
                typical
                + [r for z in PRODUCTION_ZONES for r in all_resources_in(z) if resource_role_relevant(z, r)]
                + ["database_production_log"]
            )
        )
        exp = float(rng.triangular(lo, mode, hi))
        shift = "shift_A" if i % 2 == 1 else "shift_B"
        agents.append(
            {
                "entity_id": f"human_technician_{i:02d}",
                "entity_type": "human",
                "subtype": "technician",
                "home_zone": "zone_maintenance_shop",
                "shift": shift,
                "authorized_resources": authorized,
                "typical_resources": typical,
                "safety_critical": False,
                "work_pattern": WORK_PATTERN["technician"],
                "certification_level": certification_level(exp),
                "experience_years": round(exp, 1),
                "absence_rate": round(float(rng.uniform(lo_a, hi_a)), 4),
            }
        )
    return agents


def make_supervisors(rng) -> list:
    lo, mode, hi = EXPERIENCE_TRIANGULAR["supervisor"]
    lo_a, hi_a = ABSENCE_RATE_RANGE["supervisor"]
    rounds = [
        ["zone_assembly_a", "zone_assembly_b", "zone_inspection_a"],
        ["zone_inspection_b", "zone_warehouse", "zone_shipping"],
        ["zone_assembly_a", "zone_inspection_a", "zone_warehouse"],
    ]
    shifts = ["shift_A", "shift_A", "shift_B"]
    agents = []
    for i in range(1, 4):
        typical = ["workstation_supervisor_01", "database_production_log", "database_maintenance_workorders"]
        for zone in rounds[i - 1]:
            typical += [r for r in all_resources_in(zone) if resource_role_relevant(zone, r)]
        typical = list(dict.fromkeys(typical))
        authorized = list(
            dict.fromkeys(
                typical
                + ["database_access_control", "database_quality_control", "database_inventory"]
                + [r for z in PRODUCTION_ZONES for r in all_resources_in(z) if resource_role_relevant(z, r)]
            )
        )
        exp = float(rng.triangular(lo, mode, hi))
        agents.append(
            {
                "entity_id": f"human_supervisor_{i:02d}",
                "entity_type": "human",
                "subtype": "supervisor",
                "home_zone": "zone_control_room",
                "shift": shifts[i - 1],
                "authorized_resources": authorized,
                "typical_resources": typical,
                "safety_critical": False,
                "work_pattern": WORK_PATTERN["supervisor"],
                "certification_level": certification_level(exp),
                "experience_years": round(exp, 1),
                "absence_rate": round(float(rng.uniform(lo_a, hi_a)), 4),
            }
        )
    return agents


def main() -> None:
    rng = np.random.default_rng(SEED)
    calibration = load_calibration()

    agents = []
    for maker in (make_assembly_robots, make_camera_robots, make_inspection_robots, make_transport_robots):
        batch = maker(rng)
        for agent in batch:
            agent["cycle_time"] = robot_cycle_time(calibration, agent["subtype"])
        agents.extend(batch)
    agents.extend(make_safety_plcs())
    agents.extend(make_operators(rng))
    agents.extend(make_technicians(rng))
    agents.extend(make_supervisors(rng))

    DATA_DIR.mkdir(exist_ok=True)
    out_path = DATA_DIR / "agent_profiles.json"
    out_path.write_text(json.dumps(agents, indent=2))
    print(f"Wrote {out_path} ({len(agents)} agent profiles)")


if __name__ == "__main__":
    main()
