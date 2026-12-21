"""Step 5 acceptance test: validate access_logs_final.csv + scenario_expectations.csv."""

import json
import sys
from pathlib import Path

import pandas as pd

from production_schedule import ProductionSchedule

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
VAL_TEST_START_DAY = 14
STEP3_SEED = 20260727
NUM_DAYS = 28
START_DATE = pd.Timestamp("2026-01-05")

EXPECTED_OUTCOME = {
    "S1": "OVERRIDE", "S2": "ESCALATE", "S3": "DENY",
    "S4": "DENY", "S5": "DENY", "S6": "NORMAL_PIPELINE",
}


def main() -> int:
    failures = []
    df = pd.read_csv(DATA_DIR / "access_logs_final.csv", dtype={"correlation_id": str})
    df["timestamp"] = pd.to_datetime(df["timestamp"], format="%Y-%m-%dT%H:%M:%S.%f")
    day0 = df["timestamp"].min().normalize()
    df["day_index"] = (df["timestamp"] - day0).dt.days

    exp = pd.read_csv(DATA_DIR / "scenario_expectations.csv")
    if list(exp.columns) != ["scenario_id", "instance", "expected_outcome"]:
        failures.append(f"scenario_expectations.csv columns are {list(exp.columns)}, expected exactly [scenario_id, instance, expected_outcome]")

    agents = {a["entity_id"]: a for a in json.loads((DATA_DIR / "agent_profiles.json").read_text())}

    scenario_rows = df[df["scenario_id"].notna() & (df["scenario_id"] != "")]
    for prefix, expected in EXPECTED_OUTCOME.items():
        n = (exp["scenario_id"].str.startswith(prefix)).sum()
        if n < 20:
            failures.append(f"{prefix}: only {n} instances, expected 20+")
        wrong = exp[exp["scenario_id"].str.startswith(prefix) & (exp["expected_outcome"] != expected)]
        if len(wrong):
            failures.append(f"{prefix}: {len(wrong)} row(s) with wrong expected_outcome")

    if (scenario_rows["day_index"] < VAL_TEST_START_DAY).any():
        failures.append("some scenario rows fall before day 14 (train split)")

    # Regression check for a real bug caught in review: shift_id was once hardcoded to the
    # literal string "off_hours" for every scenario row regardless of actual time of day.
    # Recompute shift_id independently from the timestamp and compare.
    schedule = ProductionSchedule(NUM_DAYS, STEP3_SEED)
    seconds = (scenario_rows["timestamp"] - START_DATE).dt.total_seconds()
    recomputed = seconds.apply(schedule.shift_id_at)
    mismatches = (recomputed.values != scenario_rows["shift_id"].values).sum()
    if mismatches:
        failures.append(f"{mismatches} scenario row(s) have shift_id inconsistent with their own timestamp "
                         f"(recomputed independently from production_schedule.shift_id_at)")

    log_scenario_ids = set(scenario_rows["scenario_id"])
    exp_scenario_ids = set(exp["scenario_id"])
    if log_scenario_ids != exp_scenario_ids:
        failures.append(f"log scenario_ids and scenario_expectations.csv scenario_ids don't match "
                         f"(log-only: {len(log_scenario_ids - exp_scenario_ids)}, exp-only: {len(exp_scenario_ids - log_scenario_ids)})")
    counts = scenario_rows.groupby("scenario_id").size()
    if (counts != 1).any():
        failures.append(f"{(counts != 1).sum()} scenario_id(s) have != 1 row")

    def check(mask, label):
        if not mask.all():
            failures.append(f"{label}: {int((~mask).sum())} row(s) fail this condition")

    s1 = df[df["scenario_id"].str.startswith("S1_", na=False)]
    check(s1["production_state"].eq("e_stop"), "S1 production_state==e_stop")
    check(s1["human_present"].eq(False), "S1 human_present==False")
    check(s1["is_anomaly"].eq(False), "S1 is_anomaly==False")
    check(s1["robot_type"].eq("safety_plc"), "S1 agent is safety_plc")

    s2 = df[df["scenario_id"].str.startswith("S2_", na=False)]
    check(s2["production_state"].eq("e_stop"), "S2 production_state==e_stop")
    check(s2["human_present"].eq(True), "S2 human_present==True")

    s3 = df[df["scenario_id"].str.startswith("S3_", na=False)]
    check(s3["production_state"].eq("idle"), "S3 production_state==idle")

    s4 = df[df["scenario_id"].str.startswith("S4_", na=False)]
    check(s4["production_state"].eq("e_stop"), "S4 production_state==e_stop")
    check(s4["is_anomaly"].eq(True), "S4 is_anomaly==True")
    check(s4["robot_type"].ne("safety_plc"), "S4 agent is NOT safety_plc")
    for _, row in s4.iterrows():
        agent = agents.get(row["user_id"])
        if agent and row["resource"] not in agent["authorized_resources"]:
            failures.append(f"S4 row for {row['user_id']}: resource not in authorized_resources")

    s5 = df[df["scenario_id"].str.startswith("S5_", na=False)]
    check(s5["is_anomaly"].eq(True), "S5 is_anomaly==True")
    check(s5["resource"].eq("database_inventory"), "S5 resource==database_inventory")
    for _, row in s5.iterrows():
        agent = agents.get(row["user_id"])
        if agent and row["resource"] in agent["authorized_resources"]:
            failures.append(f"S5 row for {row['user_id']}: database_inventory unexpectedly IS authorized (should be a violation)")

    s6 = df[df["scenario_id"].str.startswith("S6_", na=False)]
    check(s6["agent_type"].eq("human"), "S6 agent_type==human")
    check(s6["resource"].isin(["sensor_emergency_stop_01", "sensor_emergency_stop_02"]), "S6 resource is a safety sensor")

    print("=" * 70)
    print("STEP 5 ACCEPTANCE TEST -- access_logs_final.csv + scenario_expectations.csv")
    print("=" * 70)
    print(f"Total rows: {len(df)}  |  Scenario instances: {len(exp)}")
    print(exp["expected_outcome"].value_counts().to_string())
    print("-" * 70)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} issue(s))")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("RESULT: PASS - all 6 scenarios have 20+ correctly-labeled instances, "
          "conditions (production_state/human_present/is_anomaly) match each "
          "scenario's definition, S4 confirmed authorized-resources-only, S5 "
          "confirmed a genuine non-safety-resource violation, all scenario rows "
          "fall within validation/test.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
