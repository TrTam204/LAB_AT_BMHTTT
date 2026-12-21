"""
Shared plant layout: zones and the physical/logical resources in each zone.

This is deliberately factored out of step2 so Step 3 (SimPy plant + shift
schedule + fault process) can import the exact same zone/resource catalog
that Step 2's agent profiles were built against, instead of a second
hand-typed copy drifting out of sync with it.

resource_type is one of: sensor, actuator, tool, database, workstation, dock.
"""

ZONES = {
    "zone_assembly_a": {
        "sensor": ["sensor_force_a1", "sensor_force_a2", "sensor_motion_a1"],
        "actuator": ["actuator_arm_a1", "actuator_arm_a2"],
        "tool": ["tool_gripper_a1", "tool_gripper_a2"],
        "dock": ["agv_dock_assembly_a"],
        "camera": ["camera_mount_a1", "camera_mount_a2"],
    },
    "zone_assembly_b": {
        "sensor": ["sensor_force_b1", "sensor_force_b2", "sensor_motion_b1"],
        "actuator": ["actuator_arm_b1", "actuator_arm_b2"],
        "tool": ["tool_gripper_b1", "tool_gripper_b2"],
        "dock": ["agv_dock_assembly_b"],
        "camera": ["camera_mount_b1", "camera_mount_b2"],
    },
    "zone_inspection_a": {
        "sensor": ["sensor_vision_a1", "sensor_vision_a2", "sensor_dimension_a1"],
        "dock": ["agv_dock_inspection_a"],
        "camera": ["camera_mount_ia1", "camera_mount_ia2"],
    },
    "zone_inspection_b": {
        "sensor": ["sensor_vision_b1", "sensor_vision_b2", "sensor_dimension_b1"],
        "dock": ["agv_dock_inspection_b"],
        "camera": ["camera_mount_ib1", "camera_mount_ib2"],
    },
    "zone_warehouse": {
        "sensor": ["sensor_inventory_scanner_01"],
        "tool": ["tool_pallet_lift_01"],
        "dock": ["agv_dock_warehouse"],
        "camera": ["camera_mount_w1"],
    },
    "zone_shipping": {
        "sensor": ["sensor_inventory_scanner_02"],
        "tool": ["tool_pallet_lift_02"],
        "dock": ["agv_dock_shipping"],
        "camera": ["camera_mount_s1"],
    },
    "zone_maintenance_shop": {
        "tool": ["tool_diagnostic_kit_01", "tool_diagnostic_kit_02"],
    },
    "zone_control_room": {
        "workstation": ["workstation_supervisor_01", "workstation_supervisor_02"],
    },
    "zone_server_room": {
        "database": [
            "database_production_log",
            "database_quality_control",
            "database_maintenance_workorders",
            "database_inventory",
            "database_access_control",
            "database_footage",
            "database_alerts",
        ],
    },
    "zone_safety_systems": {
        "sensor": ["sensor_emergency_stop_01", "sensor_emergency_stop_02"],
        "actuator": ["actuator_safety_relay_01", "actuator_safety_relay_02"],
    },
}


def resource_type_of(resource_id: str) -> str:
    for zone in ZONES.values():
        for rtype, resources in zone.items():
            if resource_id in resources:
                return rtype
    raise KeyError(f"unknown resource: {resource_id}")


def zone_of(resource_id: str) -> str:
    for zone_name, zone in ZONES.items():
        for resources in zone.values():
            if resource_id in resources:
                return zone_name
    raise KeyError(f"unknown resource: {resource_id}")


def all_resources_in(zone_name: str) -> list:
    resources = []
    for resources_of_type in ZONES[zone_name].values():
        resources.extend(resources_of_type)
    return resources


def all_resource_ids() -> list:
    ids = []
    for zone in ZONES.values():
        for resources in zone.values():
            ids.extend(resources)
    return ids
