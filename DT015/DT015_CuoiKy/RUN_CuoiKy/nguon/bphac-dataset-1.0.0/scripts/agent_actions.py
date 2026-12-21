"""Shared action-vocabulary helpers used by both human and robot/PLC generation."""

from plant_layout import resource_type_of

ACTUATOR_TOOL_MODIFY_PROB = 0.05   # kept LOW deliberately: Step 4's A5 (insider misuse)
                                    # signature is an ELEVATED modify rate, which is only a
                                    # meaningful signal if the normal baseline rate is low.
DB_WRITE_PROB = 0.20
SUPERVISOR_APPROVE_PROB = 0.08


def resource_pools(resource_list: list) -> dict:
    pools = {}
    for resource in resource_list:
        rtype = resource_type_of(resource)
        pools.setdefault(rtype, []).append(resource)
    return pools


def choose_human_action(rng, pools: dict, role: str):
    types = [t for t, resources in pools.items() if resources]
    if not types:
        return None, None, None
    rtype = types[rng.integers(0, len(types))]
    resources = pools[rtype]
    resource = resources[rng.integers(0, len(resources))]

    if rtype in ("actuator", "tool"):
        action = "modify_config" if rng.random() < ACTUATOR_TOOL_MODIFY_PROB else "execute_actuator"
    elif rtype == "sensor":
        action = "read_sensor"
    elif rtype == "database":
        r = rng.random()
        if role == "supervisor" and r < SUPERVISOR_APPROVE_PROB:
            action = "approve"
        elif r < DB_WRITE_PROB:
            action = "write_database"
        else:
            action = "read_database"
    elif rtype == "workstation":
        action = "access_workstation"
    else:
        action = "access_resource"
    return action, resource, rtype


ROBOT_ACTION_RESOURCE_TYPES = {
    "read_sensor": ("sensor",),
    "execute_actuator": ("actuator", "tool"),
    "write_log": ("database",),
    "move": ("dock",),
    "capture_image": ("camera",),
}


def choose_robot_resource(rng, pools: dict, action: str):
    candidate_types = [t for t in ROBOT_ACTION_RESOURCE_TYPES.get(action, ()) if pools.get(t)]
    if not candidate_types:
        return None, None
    rtype = candidate_types[rng.integers(0, len(candidate_types))]
    resources = pools[rtype]
    resource = resources[rng.integers(0, len(resources))]
    return resource, rtype
