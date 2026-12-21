"""Step 1 acceptance test: validate calibration/robot_calibration.json."""

import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
CALIBRATION_PATH = ROOT / "calibration" / "robot_calibration.json"
EXPECTED_ROBOT_TYPES = {"assembly_robot", "transport_robot", "inspection_robot", "camera_robot"}


def main() -> int:
    failures = []

    if not CALIBRATION_PATH.exists():
        print(f"FAIL: {CALIBRATION_PATH} does not exist")
        return 1

    calibration = json.loads(CALIBRATION_PATH.read_text())

    if calibration.get("source") != "literature_typical":
        failures.append(f"source tag is {calibration.get('source')!r}, expected 'literature_typical'")

    robot_types = calibration.get("robot_types", {})
    missing = EXPECTED_ROBOT_TYPES - robot_types.keys()
    if missing:
        failures.append(f"missing robot types: {missing}")

    rng = np.random.default_rng(calibration.get("seed", 0))
    for robot_type, info in robot_types.items():
        params = info["params"]
        dist = stats.gamma(a=params["shape"], loc=params["loc"], scale=params["scale"])
        sample = dist.rvs(size=2000, random_state=rng)

        if sample.min() <= 0:
            failures.append(f"{robot_type}: sampled a non-positive cycle time ({sample.min():.3f}s)")

        if sample.min() < params["loc"] - 1e-6:
            failures.append(f"{robot_type}: sample below the mechanical floor loc={params['loc']:.3f}")

        rel_err = abs(sample.mean() - info["mean_seconds"]) / info["mean_seconds"]
        if rel_err > 0.1:
            failures.append(
                f"{robot_type}: sampled mean {sample.mean():.2f}s deviates >10% from "
                f"declared mean {info['mean_seconds']:.2f}s"
            )

        phase_fracs = sum(frac for _, frac in info["phases"])
        if abs(phase_fracs - 1.0) > 1e-6:
            failures.append(f"{robot_type}: phase fractions sum to {phase_fracs}, expected 1.0")

        if not info.get("citations"):
            failures.append(f"{robot_type}: no citations recorded")

    print("=" * 70)
    print("STEP 1 ACCEPTANCE TEST -- robot_calibration.json")
    print("=" * 70)
    for robot_type, info in robot_types.items():
        print(
            f"  {robot_type:18s} mean={info['mean_seconds']:6.2f}s "
            f"std={info['std_seconds']:5.2f}s  dist={info['distribution']}  "
            f"source={calibration.get('source')}"
        )
    print("-" * 70)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} issue(s))")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("RESULT: PASS - all 4 robot types present, valid gamma params, "
          "positive samples, means within tolerance, citations recorded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
