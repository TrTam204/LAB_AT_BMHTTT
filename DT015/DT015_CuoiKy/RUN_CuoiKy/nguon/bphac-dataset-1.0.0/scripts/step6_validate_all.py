"""
Step 6 - validate everything (BPHAC dataset generator, final gate).

Runs every check the guideline lists against the FINAL dataset
(data/access_logs_final.csv), prints a clear pass/fail report, and confirms
the dataset/calibration/profiles/scenario-answer-key are all present in
data/. This re-checks things Steps 3-5's own acceptance tests already
covered individually -- that duplication is intentional: this is the single
end-to-end gate against the file that actually ships.
"""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CALIBRATION_SRC = ROOT / "calibration" / "robot_calibration.json"
FINAL_LOG_PATH = DATA_DIR / "access_logs_final.csv"
VAL_TEST_START_DAY = 14

EXPECTED_COLUMNS = [
    "log_id", "timestamp", "session_id", "user_id", "agent_type", "robot_type",
    "human_role", "action", "resource", "resource_type", "human_present",
    "emergency_flag", "location", "previous_action", "is_anomaly", "anomaly_type",
    "scenario_id", "production_state", "shift_id", "correlation_id",
]
A_TARGET_COUNTS = {
    "A1_compromised_robot": 15, "A2_cross_zone": 15, "A3_frequency_spike": 12,
    "A4_stolen_credentials": 10, "A5_insider_misuse": 15, "A6_off_shift_access": 15,
    "A7_coordinated": 20,
}
AUTHORIZED_ONLY_TYPES = ["A1_compromised_robot", "A4_stolen_credentials", "A7_coordinated"]


def load_log() -> pd.DataFrame:
    df = pd.read_csv(FINAL_LOG_PATH, dtype={"scenario_id": str, "correlation_id": str, "anomaly_type": str})
    for col in ("scenario_id", "correlation_id", "anomaly_type"):
        df[col] = df[col].fillna("")
    df["timestamp_dt"] = pd.to_datetime(df["timestamp"], format="%Y-%m-%dT%H:%M:%S.%f")
    day0 = df["timestamp_dt"].min().normalize()
    df["day_index"] = (df["timestamp_dt"] - day0).dt.days
    return df


def check_columns(df, failures):
    if list(df.columns[:len(EXPECTED_COLUMNS)]) != EXPECTED_COLUMNS:
        failures.append("column set/order does not match the guideline's exact schema")


def check_row_count(df, failures):
    n = len(df)
    if not (50_000 <= n <= 100_000):
        failures.append(f"row count {n} outside target range [50000, 100000]")
    return n


def check_no_negative_gaps(df, failures):
    total_neg = 0
    for user_id, g in df.sort_values("timestamp_dt").groupby("user_id"):
        gaps = g["timestamp_dt"].diff().dt.total_seconds().dropna()
        total_neg += int((gaps <= 0).sum())  # <=0, not <0: a zero-gap tie for one agent is impossible too
    if total_neg:
        failures.append(f"{total_neg} negative-or-zero time gaps found across per-user sequences")
    return total_neg


def check_train_split_clean(df, failures):
    train = df[df["day_index"] < VAL_TEST_START_DAY]
    if not (train["is_anomaly"] == False).all():  # noqa: E712
        failures.append("training split (days 1-14) contains is_anomaly=True rows")
    if (train["scenario_id"] != "").any():
        failures.append("training split (days 1-14) contains scripted S1-S6 scenario rows")


def check_anomaly_proportions(df, failures):
    counts = df[df["anomaly_type"].str.match(r"^A[1-7]_")]["anomaly_type"].value_counts()
    for atype in A_TARGET_COUNTS:
        if counts.get(atype, 0) == 0:
            failures.append(f"{atype}: zero rows present")
    return counts


def check_correlation_pairs(df, failures):
    a7 = df[df["correlation_id"] != ""]
    n_ok = 0
    for corr_id, pair in a7.groupby("correlation_id"):
        ok = (
            len(pair) == 2
            and set(pair["agent_type"]) == {"human", "robot"}
            and pair["location"].nunique() == 1
            and (pair["timestamp_dt"].max() - pair["timestamp_dt"].min()).total_seconds() <= 120
        )
        if ok:
            n_ok += 1
        else:
            failures.append(f"correlation_id {corr_id}: fails pair invariant (rows={len(pair)})")
    return n_ok


def check_robot_periodicity(df, failures):
    results = {}
    for robot_type in ["assembly_robot", "camera_robot", "inspection_robot", "transport_robot"]:
        sub = df[(df["robot_type"] == robot_type) & (df["anomaly_type"] == "") & (df["scenario_id"] == "")]
        if sub.empty:
            failures.append(f"{robot_type}: no normal rows to check periodicity on")
            continue
        sample_user = sub["user_id"].iloc[0]
        g = df[df["user_id"] == sample_user].sort_values("timestamp_dt")
        gaps = g["timestamp_dt"].diff().dt.total_seconds().dropna()
        intra = gaps[gaps < 3600]
        cv = intra.std() / intra.mean() if intra.mean() else float("nan")
        results[robot_type] = cv
        if not (0.05 < cv < 0.6):
            failures.append(f"{robot_type} ({sample_user}): intra-active CV {cv:.2f} outside tight-periodicity range")
    return results


def check_human_burstiness(df, failures):
    results = {}
    for role in ["operator", "technician", "supervisor"]:
        sub = df[(df["human_role"] == role) & (df["anomaly_type"] == "") & (df["scenario_id"] == "")]
        if sub.empty:
            failures.append(f"{role}: no normal rows to check burstiness on")
            continue
        sample_user = sub["user_id"].iloc[0]
        g = df[df["user_id"] == sample_user].sort_values("timestamp_dt")
        gaps = g["timestamp_dt"].diff().dt.total_seconds().dropna()
        gaps = gaps[gaps > 0]
        skew = ((gaps - gaps.mean()) ** 3).mean() / (gaps.std() ** 3) if gaps.std() else 0
        results[role] = skew
        if skew < 1.0:
            failures.append(f"{role} ({sample_user}): inter-event gap skew {skew:.2f} too low for bursty pattern")
    return results


def check_authorized_resources_only(df, failures, agents):
    report = {}
    for atype in AUTHORIZED_ONLY_TYPES:
        rows = df[df["anomaly_type"] == atype]
        bad = 0
        for _, row in rows.iterrows():
            agent = agents.get(row["user_id"])
            if agent is None or row["resource"] not in agent["authorized_resources"]:
                bad += 1
        report[atype] = (len(rows), bad)
        if bad:
            failures.append(f"{atype}: {bad}/{len(rows)} row(s) use a resource NOT in authorized_resources")
    return report


def check_files_present(failures):
    required = {
        "data/access_logs_final.csv": FINAL_LOG_PATH,
        "data/agent_profiles.json": DATA_DIR / "agent_profiles.json",
        "data/scenario_expectations.csv": DATA_DIR / "scenario_expectations.csv",
    }
    for label, path in required.items():
        if not path.exists():
            failures.append(f"required deliverable missing: {label}")

    data_calibration_copy = DATA_DIR / "robot_calibration.json"
    if not data_calibration_copy.exists():
        if CALIBRATION_SRC.exists():
            shutil.copy(CALIBRATION_SRC, data_calibration_copy)
            print(f"Copied {CALIBRATION_SRC} -> {data_calibration_copy} (guideline requires it in data/ too)")
        else:
            failures.append("calibration/robot_calibration.json not found to copy into data/")


def main() -> int:
    failures = []
    df = load_log()
    agents = {a["entity_id"]: a for a in json.loads((DATA_DIR / "agent_profiles.json").read_text())}

    check_columns(df, failures)
    n = check_row_count(df, failures)
    neg_gaps = check_no_negative_gaps(df, failures)
    check_train_split_clean(df, failures)
    a_counts = check_anomaly_proportions(df, failures)
    n_pairs = check_correlation_pairs(df, failures)
    periodicity = check_robot_periodicity(df, failures)
    burstiness = check_human_burstiness(df, failures)
    auth_report = check_authorized_resources_only(df, failures, agents)
    check_files_present(failures)

    print("=" * 72)
    print("STEP 6 -- FINAL VALIDATION REPORT")
    print("=" * 72)
    print(f"Total rows: {n}")
    print(f"Negative time gaps: {neg_gaps}")
    print(f"Anomaly class counts (A1-A7):\n{a_counts.to_string()}")
    print(f"benign_irregular rows: {(df['anomaly_type'] == 'benign_irregular').sum()}")
    print(f"S1-S6 scenario instances logged: {(df['scenario_id'] != '').sum()}")
    print(f"Valid A7 correlation_id pairs: {n_pairs}")
    print("Robot intra-active periodicity (CV, lower=tighter):")
    for rtype, cv in periodicity.items():
        print(f"  {rtype:18s} CV={cv:.3f}")
    print("Human inter-event gap skew (higher=more bursty/long-tailed):")
    for role, skew in burstiness.items():
        print(f"  {role:12s} skew={skew:.2f}")
    print("Authorized-resources-only spot check (A1/A4/A7):")
    for atype, (total, bad) in auth_report.items():
        print(f"  {atype:24s} {total - bad}/{total} rows use only authorized resources")
    print("-" * 72)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} issue(s))")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("RESULT: PASS -- dataset is internally consistent end to end.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
