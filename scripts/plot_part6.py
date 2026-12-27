#!/usr/bin/env python3
"""Generate Part 6 parameter sensitivity comparison plot (planarity_threshold = 0.0, 0.2, 0.35)."""

from pathlib import Path
import copy
import numpy as np
import matplotlib.pyplot as plt
from evo.tools import file_interface
from evo.core import metrics, sync, trajectory


def align_to_ref(ref: trajectory.PoseTrajectory3D, est: trajectory.PoseTrajectory3D):
    ref_s, est_s = sync.associate_trajectories(ref, est, max_diff=0.05)
    est_a = copy.deepcopy(est_s)
    est_a.align(ref_s, correct_scale=False)
    return ref_s, est_a


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    gt = file_interface.read_tum_trajectory_file(root / "results" / "gt_long_corridor.tum")
    runs = [
        ("pt = 0.00 (Point-to-Point)", root / "results" / "part6" / "est_pt00.tum", "#d95f02"),
        ("pt = 0.20 (Default GenZ-ICP)", root / "results" / "est_genz_icp_long_corridor.tum", "#1b9e77"),
        ("pt = 0.35 (Planar-Dominant)", root / "results" / "part6" / "est_pt035.tum", "#7570b3"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={"width_ratios": [1.55, 1.0]})

    ax1.plot(gt.positions_xyz[:, 0], gt.positions_xyz[:, 1], "--", color="#444444", lw=1.6, label="Ground Truth")
    ate_rmse = []
    rpe_rmse = []
    for label, path, color in runs:
        est = file_interface.read_tum_trajectory_file(path)
        ref_a, est_a = align_to_ref(gt, est)
        ax1.plot(est_a.positions_xyz[:, 0], est_a.positions_xyz[:, 1], color=color, lw=1.35, alpha=0.9, label=label)

        ape_metric = metrics.APE(metrics.PoseRelation.translation_part)
        ape_metric.process_data((ref_a, est_a))
        ate_val = ape_metric.get_statistic(metrics.StatisticsType.rmse)
        ate_rmse.append(ate_val)

        rpe_metric = metrics.RPE(
            metrics.PoseRelation.translation_part,
            delta=1,
            delta_unit=metrics.Unit.frames,
            all_pairs=False,
        )
        rpe_metric.process_data((ref_a, est_a))
        rpe_val = rpe_metric.get_statistic(metrics.StatisticsType.rmse)
        rpe_rmse.append(rpe_val)
        print(f"{label}: ATE RMSE = {ate_val:.4f} m, RPE RMSE = {rpe_val:.4f} m")

    ax1.set_title("Top-Down (x-y) Trajectory vs. planarity_threshold", fontsize=10.5, fontweight="bold")
    ax1.set_xlabel("x [m]")
    ax1.set_ylabel("y [m]")
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8.2, loc="upper left")

    # Bar chart of ATE RMSE and RPE RMSE (separate twin axis)
    labels = ["0.00\n(P2P)", "0.20\n(Default)", "0.35\n(Planar)"]
    x = np.arange(len(labels))
    w = 0.36

    b1 = ax2.bar(x - w / 2, ate_rmse, width=w, color="#2c4a70", label="ATE RMSE [m]")
    ax2.set_ylabel("ATE RMSE [m]", color="#2c4a70")
    ax2.tick_params(axis="y", labelcolor="#2c4a70")
    ax2.set_ylim(0, 2.65)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.set_title("ATE vs. RPE RMSE Sensitivity", fontsize=10.5, fontweight="bold")
    ax2.grid(True, axis="y", alpha=0.25)

    ax2_r = ax2.twinx()
    b2 = ax2_r.bar(x + w / 2, rpe_rmse, width=w, color="#d95f02", label="RPE RMSE [m]")
    ax2_r.set_ylabel("RPE RMSE [m]", color="#d95f02")
    ax2_r.tick_params(axis="y", labelcolor="#d95f02")
    ax2_r.set_ylim(0, 0.16)

    for bar, val in zip(b1, ate_rmse):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 0.05, f"{val:.2f}", ha="center", va="bottom", fontsize=8, color="#2c4a70", fontweight="bold")
    for bar, val in zip(b2, rpe_rmse):
        ax2_r.text(bar.get_x() + bar.get_width() / 2, val + 0.003, f"{val:.3f}", ha="center", va="bottom", fontsize=8, color="#d95f02", fontweight="bold")

    lines = [b1, b2]
    ax2.legend(lines, ["ATE RMSE [m] (left)", "RPE RMSE [m] (right)"], fontsize=8, loc="upper left")

    plt.tight_layout()
    out = root / "results" / "part6" / "part6_ablation.png"
    plt.savefig(out, dpi=220)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
