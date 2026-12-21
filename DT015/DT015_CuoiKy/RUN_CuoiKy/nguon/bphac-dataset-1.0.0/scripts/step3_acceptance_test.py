"""Step 3 acceptance test: validate data/access_logs.csv."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LOGS_PATH = ROOT / "data" / "access_logs.csv"

EXPECTED_COLUMNS = [
    "log_id", "timestamp", "session_id", "user_id", "agent_type", "robot_type",
    "human_role", "action", "resource", "resource_type", "human_present",
    "emergency_flag", "location", "previous_action", "is_anomaly", "anomaly_type",
    "scenario_id", "production_state", "shift_id", "correlation_id",
]


def main() -> int:
    failures = []
    df = pd.read_csv(LOGS_PATH)
    df["timestamp"] = pd.to_datetime(df["timestamp"], format="%Y-%m-%dT%H:%M:%S.%f")

    if list(df.columns) != EXPECTED_COLUMNS:
        failures.append(f"column mismatch: {list(df.columns)}")

    n = len(df)
    if not (50_000 <= n <= 100_000):
        failures.append(f"row count {n} outside target range [50000, 100000]")

    if not (df["is_anomaly"] == False).all():  # noqa: E712
        failures.append("Step 3 baseline must have zero is_anomaly=True rows (anomalies are injected in Step 4)")

    span_days = (df["timestamp"].max() - df["timestamp"].min()).total_seconds() / 86400
    if not (27.5 <= span_days <= 28.5):
        failures.append(f"timestamp span is {span_days:.2f} days, expected ~28")

    neg_gaps = 0
    for user_id, g in df.sort_values("timestamp").groupby("user_id"):
        gaps = g["timestamp"].diff().dt.total_seconds().dropna()
        neg_gaps += int((gaps <= 0).sum())  # <=0, not <0: a zero gap is an impossible tie for one agent too
    if neg_gaps:
        failures.append(f"{neg_gaps} negative-or-zero time gaps found across per-user sequences")

    prod_states = df["production_state"].value_counts(normalize=True)
    if prod_states.get("active", 0) < 0.5:
        failures.append(f"'active' should dominate production_state, got {prod_states.get('active', 0):.2%}")

    n_days = span_days
    day_span_train = df[df["timestamp"] < df["timestamp"].min() + pd.Timedelta(days=14)]
    if not (day_span_train["is_anomaly"] == False).all():  # noqa: E712
        failures.append("days 1-14 (future train split) contain non-normal rows already")

    # Robots pause ~8h overnight (idle/changeover), so raw gaps are bimodal:
    # many short intra-active gaps + one long overnight gap per day. Periodicity
    # is a claim about behaviour WITHIN active operation, so the ~8h
    # cross-idle-period gaps are excluded before computing CV.
    robot_row = df[(df["agent_type"] == "robot") & (df["robot_type"] == "assembly_robot")]
    sample_user = robot_row["user_id"].iloc[0] if len(robot_row) else None
    if sample_user:
        g = df[df["user_id"] == sample_user].sort_values("timestamp")
        gaps = g["timestamp"].diff().dt.total_seconds().dropna()
        intra_active_gaps = gaps[gaps < 3600]
        cv = intra_active_gaps.std() / intra_active_gaps.mean() if intra_active_gaps.mean() else float("nan")
        if not (0.05 < cv < 0.5):
            failures.append(f"{sample_user}: robot intra-active inter-event CV {cv:.2f} outside expected tight-periodicity range")
        n_long_gaps = (gaps >= 3600).sum()
        if n_long_gaps < 20:
            failures.append(f"{sample_user}: expected ~28 daily overnight pauses, found {n_long_gaps} gaps >=1h")

    human_row = df[df["agent_type"] == "human"]
    sample_human = human_row["user_id"].iloc[0] if len(human_row) else None
    if sample_human:
        g = df[df["user_id"] == sample_human].sort_values("timestamp")
        gaps = g["timestamp"].diff().dt.total_seconds().dropna()
        gaps = gaps[gaps > 0]
        skew = ((gaps - gaps.mean()) ** 3).mean() / (gaps.std() ** 3) if gaps.std() else 0
        if skew < 1.0:
            failures.append(f"{sample_human}: human inter-event gap skew {skew:.2f} too low for bursty/long-tailed pattern")

    n_faults = df["anomaly_type"].eq("benign_irregular").sum()
    if n_faults == 0:
        failures.append("no benign_irregular rows found at all")

    print("=" * 70)
    print("STEP 3 ACCEPTANCE TEST -- access_logs.csv")
    print("=" * 70)
    print(f"Rows: {n}  |  Span: {span_days:.2f} days  |  Users: {df['user_id'].nunique()}")
    print(df["agent_type"].value_counts().to_string())
    print(df["production_state"].value_counts(normalize=True).round(4).to_string())
    print(f"benign_irregular rows: {n_faults} ({n_faults/n:.2%})")
    print("-" * 70)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} issue(s))")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
