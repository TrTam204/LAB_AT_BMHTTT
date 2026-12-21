"""
BPHAC dataset generator -- single entry point.

Runs Steps 1-6 in order, exactly as validated interactively throughout
development (each step's own acceptance test still exists standalone as
stepN_acceptance_test.py, for anyone who wants to re-verify one stage in
isolation without regenerating everything).

Usage:
    python run_all.py

Output: data/access_logs_final.csv (the dataset), data/scenario_expectations.csv
(Safety Override ground truth), data/anomaly_ground_truth.json (A1-A7 ground
truth), calibration/robot_calibration.json + data/agent_profiles.json
(parameters, for the paper's Table D1), and a full Step 6 pass/fail report
printed at the end.
"""

import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent

STEPS = [
    ("Step 1: robot timing calibration", "step1_calibrate_robots.py"),
    ("Step 1: schematic diagrams", "step1_plot_schematics.py"),
    ("Step 2: agent population", "step2_generate_agents.py"),
    ("Step 3: SimPy plant simulation", "step3_simulate.py"),
    ("Step 4: inject A1-A7 anomalies", "step4_inject_anomalies.py"),
    ("Step 5: safety override scenarios", "step5_safety_scenarios.py"),
    ("Step 6: full validation", "step6_validate_all.py"),
]


def main() -> int:
    for label, script in STEPS:
        print(f"\n{'=' * 70}\n{label}  ({script})\n{'=' * 70}")
        result = subprocess.run([sys.executable, str(SCRIPTS_DIR / script)], cwd=SCRIPTS_DIR)
        if result.returncode != 0:
            print(f"\nSTOPPED: {script} exited with code {result.returncode}")
            return result.returncode
    print(f"\n{'=' * 70}\nAll 6 steps completed and Step 6 validation passed.\n{'=' * 70}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
