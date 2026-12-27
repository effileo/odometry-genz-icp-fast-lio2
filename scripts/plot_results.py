#!/usr/bin/env python3
"""Plot Figs. 2-3 of the report: recorded RViz run and headless run against ground truth."""

import copy
from pathlib import Path

import matplotlib.pyplot as plt
from evo.core import metrics, sync
from evo.tools import file_interface

plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "font.size": 9, "axes.linewidth": 0.6})

RESULTS = Path(__file__).resolve().parent.parent / "results"
RUNS = [
    ("Recorded run (0.5x, RViz)", "est_genz_icp_rviz_run.tum", dict(color="#2c4a70", lw=0.9, zorder=2)),
    ("Headless run (0.8x)", "est_genz_icp_long_corridor.tum", dict(color="#d95f02", lw=2.0, alpha=0.6, zorder=1)),
]


def evaluate(gt, name):
    est = file_interface.read_tum_trajectory_file(RESULTS / name)
    ref, est = sync.associate_trajectories(gt, est, max_diff=0.05)
    est = copy.deepcopy(est)
    est.align(ref, correct_scale=False)
    ape = metrics.APE(metrics.PoseRelation.translation_part)
    ape.process_data((ref, est))
    rpe = metrics.RPE(metrics.PoseRelation.translation_part, delta=1,
                      delta_unit=metrics.Unit.frames, all_pairs=False)
    rpe.process_data((ref, est))
    return est, ref.timestamps - gt.timestamps[0], ape, rpe


def main() -> None:
    gt = file_interface.read_tum_trajectory_file(RESULTS / "gt_long_corridor.tum")
    runs = [(label, style, *evaluate(gt, name)) for label, name, style in RUNS]

    # Fig. 2: whole route, and a close-up of the far end where the error peaks.
    fig, (ax, zoom) = plt.subplots(1, 2, figsize=(6.9, 2.5), gridspec_kw={"width_ratios": [2.1, 1.0]})
    for a in (ax, zoom):
        a.plot(gt.positions_xyz[:, 0], gt.positions_xyz[:, 1], "--", color="#444444", lw=0.9, label="Ground truth", zorder=3)
        for label, style, est, *_ in runs:
            a.plot(est.positions_xyz[:, 0], est.positions_xyz[:, 1], label=label, **style)
        a.set_xlabel("x [m]")
        a.set_ylabel("y [m]")
    ax.set_ylim(-5, 92)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("(a) Full route", fontsize=9)
    zoom.set(xlim=(225, 252), ylim=(-1, 15))
    zoom.set_title("(b) Far end of the corridor", fontsize=9)
    fig.tight_layout()
    fig.savefig(RESULTS / "fig2_trajectory.png", dpi=300)

    # Fig. 3: ATE (top) and RPE (bottom) over time, one column per run.
    fig, axes = plt.subplots(2, 2, figsize=(6.9, 3.5), sharex=True, sharey="row")
    for col, (label, style, _, t, *errors) in enumerate(runs):
        for row, (metric, name, digits) in enumerate(zip(errors, ("ATE", "RPE"), (2, 3))):
            a = axes[row, col]
            stats = metric.get_all_statistics()
            a.plot(t[-len(metric.error):], metric.error, color=style["color"], lw=0.6)
            a.axhline(stats["rmse"], color="black", ls="--", lw=0.7, label=f"RMSE {stats['rmse']:.{digits}f} m")
            a.legend(frameon=False, fontsize=8, loc="upper right")
            print(label, name, {k: round(float(v), 4) for k, v in stats.items()})
        axes[0, col].set_title(label, fontsize=9)
        axes[1, col].set_xlabel("Time [s]")
    axes[0, 0].set(ylabel="ATE [m]", ylim=(0, 5.5))
    axes[1, 0].set(ylabel="RPE [m]", ylim=(0, 1.1))
    fig.tight_layout()
    fig.savefig(RESULTS / "fig3_errors.png", dpi=300)


if __name__ == "__main__":
    main()
