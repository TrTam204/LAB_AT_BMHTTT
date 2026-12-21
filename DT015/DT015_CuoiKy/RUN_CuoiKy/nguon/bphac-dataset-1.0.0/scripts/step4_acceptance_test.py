"""Step 4 acceptance test: validate data/access_logs_with_anomalies.csv."""

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
VAL_TEST_START_DAY = 14

AUTHORIZED_ONLY_TYPES = {"A1_compromised_robot", "A4_stolen_credentials", "A5_insider_misuse", "A7_coordinated"}


def main() -> int:
    failures = []
    df = pd.read_csv(DATA_DIR / "access_logs_with_anomalies.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"], format="%Y-%m-%dT%H:%M:%S.%f")
    day0 = df["timestamp"].min().normalize()
    df["day_index"] = (df["timestamp"] - day0).dt.days

    agents = {a["entity_id"]: a for a in json.loads((DATA_DIR / "agent_profiles.json").read_text())}

    n = len(df)
    if not (50_000 <= n <= 100_000):
        failures.append(f"row count {n} outside target range [50000, 100000]")

    train = df[df["day_index"] < VAL_TEST_START_DAY]
    if not (train["is_anomaly"] == False).all():  # noqa: E712
        failures.append("training split (days 1-14) contains anomalies -- must stay clean")

    anomalies = df[df["anomaly_type"].fillna("").ne("") & (df["anomaly_type"] != "benign_irregular")]
    if (anomalies["day_index"] < VAL_TEST_START_DAY).any():
        failures.append("some A1-A7 anomalies fall before day 14 (train split)")
    if not (anomalies["is_anomaly"] == True).all():  # noqa: E712
        failures.append("some A1-A7 rows have is_anomaly=False")

    # Regression check for a real bug caught in review: A1 and A2 timing were once flat
    # hardcoded fast constants (rng.uniform(2,8) / rng.uniform(10,60)) totally disconnected
    # from the robot's actual logged cadence -- a ~100-150x speed anomaly riding along with
    # the intended sequence/zone-violation signal, letting a detector "succeed" on a trivial
    # speed tell instead of the subtle signal A1/A2 are meant to isolate. Confirm inter-row
    # gaps within each A1/A2 instance are now close to that robot type's real logged mean
    # (data/step3_logging_notes.json), not a small fraction of it.
    logging_notes = json.loads((DATA_DIR / "step3_logging_notes.json").read_text())
    logged_gap_means = {rt: info["logged_gap_mean_seconds"] for rt, info in logging_notes["robot_types"].items()}
    for atype in ("A1_compromised_robot", "A2_cross_zone"):
        rows = df[df["anomaly_type"] == atype].sort_values("timestamp")
        for session_id, g in rows.groupby("session_id"):
            gaps = g["timestamp"].diff().dt.total_seconds().dropna()
            if gaps.empty:
                continue
            robot_type = g["robot_type"].iloc[0]
            baseline = logged_gap_means.get(robot_type)
            if baseline and gaps.mean() < 0.5 * baseline:
                failures.append(
                    f"{atype} session {session_id}: mean inter-row gap {gaps.mean():.1f}s is far "
                    f"below {robot_type}'s real logged baseline ({baseline:.1f}s) -- looks like an "
                    f"unintended speed anomaly riding along with the intended signal"
                )

    benign = df[df["anomaly_type"] == "benign_irregular"]
    if not (benign["is_anomaly"] == False).all():  # noqa: E712
        failures.append("benign_irregular rows must have is_anomaly=False")

    counts = anomalies["anomaly_type"].value_counts()
    for t in ["A1_compromised_robot", "A2_cross_zone", "A3_frequency_spike", "A4_stolen_credentials",
              "A5_insider_misuse", "A6_off_shift_access", "A7_coordinated"]:
        if counts.get(t, 0) == 0:
            failures.append(f"anomaly type {t} has zero rows")

    # CRITICAL RULE: A1, A4, A5, A7 must use only the agent's authorized_resources.
    for rtype in AUTHORIZED_ONLY_TYPES:
        rows = df[df["anomaly_type"] == rtype]
        bad = 0
        for _, row in rows.iterrows():
            agent = agents.get(row["user_id"])
            if agent is None or row["resource"] not in agent["authorized_resources"]:
                bad += 1
        if bad:
            failures.append(f"{rtype}: {bad} row(s) use a resource NOT in the agent's authorized_resources")

    # A2 is the deliberate exception: it MUST be a genuine authorization violation.
    a2 = df[df["anomaly_type"] == "A2_cross_zone"]
    a2_authorized = 0
    for _, row in a2.iterrows():
        agent = agents.get(row["user_id"])
        if agent and row["resource"] in agent["authorized_resources"]:
            a2_authorized += 1
    if a2_authorized:
        failures.append(f"A2_cross_zone: {a2_authorized} row(s) unexpectedly ARE within authorized_resources (should be a real violation)")

    # A7: correlation_id must appear on exactly 2 rows -- one robot, one human, same zone, <=120s apart.
    a7 = df[df["anomaly_type"] == "A7_coordinated"]
    for corr_id, pair in a7.groupby("correlation_id"):
        if len(pair) != 2:
            failures.append(f"correlation_id {corr_id}: expected 2 rows, got {len(pair)}")
            continue
        if set(pair["agent_type"]) != {"human", "robot"}:
            failures.append(f"correlation_id {corr_id}: pair is not one human + one robot")
        if pair["location"].nunique() != 1:
            failures.append(f"correlation_id {corr_id}: pair is not in the same zone")
        gap = (pair["timestamp"].max() - pair["timestamp"].min()).total_seconds()
        if gap > 120:
            failures.append(f"correlation_id {corr_id}: pair is {gap:.0f}s apart, expected <=120s")

    non_a7_with_corr = df[(df["correlation_id"].notna()) & (df["correlation_id"] != "") & (df["anomaly_type"] != "A7_coordinated")]
    if len(non_a7_with_corr):
        failures.append(f"{len(non_a7_with_corr)} non-A7 row(s) unexpectedly have a correlation_id set")

    print("=" * 70)
    print("STEP 4 ACCEPTANCE TEST -- access_logs_with_anomalies.csv")
    print("=" * 70)
    print(f"Rows: {n}")
    print(counts.to_string())
    print(f"A7 pairs: {a7['correlation_id'].nunique()}")
    print("-" * 70)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} issue(s))")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("RESULT: PASS - all anomaly classes present, train split clean, A1/A4/A5/A7 "
          "confirmed authorized-resources-only, A2 confirmed a genuine violation, "
          "every A7 correlation_id pairs exactly one human + one robot in the same "
          "zone within 120s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
