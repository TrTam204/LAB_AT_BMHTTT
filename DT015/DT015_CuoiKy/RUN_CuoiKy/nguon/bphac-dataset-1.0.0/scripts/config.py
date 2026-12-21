"""
BPHAC dataset generator -- single source of truth for every parameter used
anywhere in the pipeline.

This file exists so a reviewer (or anyone reusing this generator) can see, at
a glance, every number the pipeline depends on, tagged with how well
evidenced it is. It replaces constants that were previously duplicated
(and had to be kept in sync by hand) across step2-5's own module-level
definitions -- values here are unchanged from what was already validated
across the whole conversation; this is a pure reorganization, not a
re-derivation. See scripts/README.md for the source-tag legend.

Robot cycle-time calibration itself (assembly/camera/inspection/transport
gamma params, with citations) is NOT duplicated here -- it lives in
calibration/robot_calibration.json, produced by step1_calibrate_robots.py,
which is the one place that data is allowed to be generated/edited.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CALIBRATION_DIR = ROOT / "calibration"
CALIBRATION_PATH = CALIBRATION_DIR / "robot_calibration.json"

# --- Seeds -------------------------------------------------------------------
# One master seed, plus small fixed offsets per step so each step's randomness
# is independent of the others' but still fully deterministic. Offsets are
# small ints, not re-derived per run -- changing them changes the dataset.
SEED = 20260727
STEP4_SEED = SEED + 4
STEP5_SEED = SEED + 5

# --- Simulation span -----------------------------------------------------------
NUM_DAYS = 28
VAL_TEST_START_DAY = 14          # days 1-14 train (normal only), 15-28 val+test
START_DATE = pd.Timestamp("2026-01-05")  # a Monday, so day-index-0 == Monday holds
ACTIVE_SECONDS_PER_DAY = 16 * 3600
FULL_SECONDS_PER_DAY = 24 * 3600

# --- Population (guideline-specified, not a free parameter) --------------------
ROBOT_COUNTS = {"assembly_robot": 16, "camera_robot": 10, "inspection_robot": 8, "transport_robot": 6}
HUMAN_COUNTS = {"operator": 14, "technician": 8, "supervisor": 3}
N_SAFETY_PLCS = 2

ASSEMBLY_PAIR = ("zone_assembly_a", "zone_assembly_b")
INSPECTION_PAIR = ("zone_inspection_a", "zone_inspection_b")
LOGISTICS_PAIR = ("zone_warehouse", "zone_shipping")
PRODUCTION_ZONES = [
    "zone_assembly_a", "zone_assembly_b", "zone_inspection_a",
    "zone_inspection_b", "zone_warehouse", "zone_shipping",
]

# --- Safety PLC timing (source: industry_practice_assumption -- see basis) -----
PLC_CYCLE_TIME = {
    "distribution": "gamma",
    "params": {"shape": 400.0, "loc": 4.0, "scale": 0.0025},
    "mean_seconds": 5.0,
    "std_seconds": 0.05,
    "source": "industry_practice_assumption",  # NOT "literature_typical" -- that tag is
    # reserved for the 4 robot types' Step 1 figures, which trace to a named, checkable
    # source. This number does not clear that bar.
    "basis": (
        "Represents the logged status-heartbeat interval reported to a SCADA/historian "
        "layer, not the internal safety scan rate (dedicated safety logic solvers scan "
        "in the 10-50ms range per IEC 61508/61511 practice -- a reaction-time "
        "requirement, not a logging-cadence one, and a different quantity from what is "
        "modeled here). No safety-domain-specific standard specifies a logging CADENCE "
        "for safety-status reporting to a historian, so no such citation is claimed. "
        "5s is informed by common SCADA/OPC-UA historian logging conventions, which "
        "place trending-type data in a 5-10s band and routine equipment "
        "status/diagnostics in a 30-60s band (both well above sub-second critical-value "
        "polling and well below the internal safety-scan rate); 5s was kept at the "
        "tighter end of the trending band given the safety relevance of the underlying "
        "sensor. This is disclosed as an industry-practice-informed assumption, not a "
        "citable domain-specific figure -- it should not be presented in Table D1 with "
        "the same evidentiary weight as the Step 1 robot cycle-time figures."
    ),
}

# --- Row-volume / logging-granularity model (dataset-construction parameters,
# NOT empirical quantities -- solved backwards from a target scale, see
# step3_simulate.py's module docstring) ----------------------------------------
TARGET_ROWS_PER_DAY_ROBOT = {
    "assembly_robot": 65, "camera_robot": 55, "inspection_robot": 48, "transport_robot": 32,
}
TARGET_ROWS_PER_DAY_PLC = 100

# --- Robot/PLC behavior (source: engineering assumption, disclosed) ------------
ROBOT_RETRY_PROB = 0.03
ROBOT_FAULT_RATE_PER_DAY = {
    "assembly_robot": 0.08, "camera_robot": 0.03, "inspection_robot": 0.06, "transport_robot": 0.12,
}
PLC_FAULT_RATE_PER_DAY = 0.001
MEAN_FAULT_INTERARRIVAL_SECONDS = 19200  # 16h/3 -> ~3 faults per active day, plant-wide
FAULT_RESPONSE_DELAY_RANGE = (120, 600)

# --- Human profile background attributes (source: engineering assumption) ------
EXPERIENCE_TRIANGULAR = {"operator": (1, 5, 15), "technician": (2, 8, 20), "supervisor": (8, 15, 25)}
ABSENCE_RATE_RANGE = {"operator": (0.03, 0.08), "technician": (0.02, 0.06), "supervisor": (0.01, 0.03)}
WORK_PATTERN = {"operator": "shift_routine", "technician": "work_order_driven", "supervisor": "rounds_and_approvals"}

# --- Human intra-session timing ------------------------------------------------
# Base shape (lognormal, not Gaussian) follows the project guideline's own
# directive, which characterizes this as consistent with the general pattern
# reported in insider-threat/authentication literature (e.g. CERT, LANL) --
# that specific claim was NOT independently re-verified against those primary
# sources in this project. The per-role mu/sigma values below are a
# role_differentiated_assumption -- NOT fit to CERT, LANL, or any dataset;
# chosen only to be qualitatively consistent with each role's own work_pattern
# (see human_schedule.py for the per-role rationale). Confirmed directly from
# code, not from memory, when asked.
INTRA_SESSION_GAP_MU = np.log(25)     # fallback only, used when no role is given
INTRA_SESSION_GAP_SIGMA = 0.9
INTRA_SESSION_GAP_MIN = 2.0
INTRA_SESSION_GAP_MAX = 400.0
ROLE_INTRA_GAP_PARAMS = {
    "operator": {"mu": np.log(18), "sigma": 0.7, "source": "role_differentiated_assumption"},
    "technician": {"mu": np.log(40), "sigma": 1.0, "source": "role_differentiated_assumption"},
    "supervisor": {"mu": np.log(30), "sigma": 1.15, "source": "role_differentiated_assumption"},
}
FAT_FINGER_PROB = 0.05
SHIFT_SWAP_PROB = {"operator": 0.03, "supervisor": 0.05}

# --- Anomaly injection (Step 4) -------------------------------------------------
ANOMALY_COUNTS = {
    "A1_compromised_robot": 15, "A2_cross_zone": 15, "A3_frequency_spike": 12,
    "A4_stolen_credentials": 10, "A5_insider_misuse": 15, "A6_off_shift_access": 15,
    "A7_coordinated": 20,
}
ROBOT_ACTION_FOR_TYPE = {
    "sensor": "read_sensor", "actuator": "execute_actuator", "tool": "execute_actuator",
    "database": "write_log", "dock": "move", "camera": "capture_image",
}

# --- Safety Override scenarios (Step 5) -----------------------------------------
SCENARIO_INSTANCES_EACH = 25
