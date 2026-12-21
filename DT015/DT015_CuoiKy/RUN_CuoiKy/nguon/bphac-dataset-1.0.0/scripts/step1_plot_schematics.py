"""
Step 1 - schematic task-cycle diagrams for the 4 robot types.

These are illustrative phase-timeline diagrams generated from the calibration
parameters in calibration/robot_calibration.json. They are explicitly labeled
as schematics because no physics-engine render exists on this machine (see
step1_calibrate_robots.py docstring for why) -- they must never be presented
as simulation screenshots.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
CALIBRATION_PATH = ROOT / "calibration" / "robot_calibration.json"
FIGURES_DIR = ROOT / "figures"

PHASE_COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B2", "#937860"]


def plot_robot_type(ax, robot_type: str, info: dict) -> None:
    mean_seconds = info["mean_seconds"]
    phases = info["phases"]
    t = 0.0
    for i, (name, frac) in enumerate(phases):
        duration = frac * mean_seconds
        ax.barh(
            0,
            duration,
            left=t,
            height=0.6,
            color=PHASE_COLORS[i % len(PHASE_COLORS)],
            edgecolor="white",
        )
        ax.text(
            t + duration / 2,
            0,
            f"{name}\n{duration:.1f}s",
            ha="center",
            va="center",
            fontsize=8,
            color="white",
            fontweight="bold",
        )
        t += duration
    ax.set_xlim(0, mean_seconds)
    ax.set_ylim(-0.6, 0.6)
    ax.set_yticks([])
    ax.set_xlabel("seconds")
    ax.set_title(
        f"{robot_type}  (mean cycle {mean_seconds:.1f}s, "
        f"std {info['std_seconds']:.1f}s, source=literature_typical)",
        fontsize=10,
    )


def main() -> None:
    calibration = json.loads(CALIBRATION_PATH.read_text())
    robot_types = calibration["robot_types"]

    fig, axes = plt.subplots(len(robot_types), 1, figsize=(9, 7))
    fig.suptitle(
        "SCHEMATIC task-cycle phase breakdown (illustrative diagram derived from\n"
        "literature-calibrated parameters -- NOT a physics-engine simulation render)",
        fontsize=11,
        fontweight="bold",
    )
    for ax, (robot_type, info) in zip(axes, robot_types.items()):
        plot_robot_type(ax, robot_type, info)

    fig.tight_layout(rect=(0, 0, 1, 0.92))
    FIGURES_DIR.mkdir(exist_ok=True)
    out_path = FIGURES_DIR / "step1_robot_task_cycle_schematics.png"
    fig.savefig(out_path, dpi=150)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
