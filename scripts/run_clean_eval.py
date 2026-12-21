#!/usr/bin/env python3
"""Run GenZ-ICP cleanly (headless or RViz) at a configurable bag playback rate."""

import argparse
import os
import signal
import subprocess
import time
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rate", type=float, default=0.8)
    parser.add_argument("--visualize", default="false", choices=["true", "false"])
    parser.add_argument("--config", default="long_corridor.yaml")
    parser.add_argument(
        "--output",
        default=str(
            Path(__file__).resolve().parent.parent
            / "results"
            / "est_genz_icp_long_corridor.tum"
        ),
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    bag_dir = root / "data" / "subt_mrs_long_corridor_ros2"
    est_tum = Path(args.output)
    est_tum.parent.mkdir(parents=True, exist_ok=True)

    ros_setup = (
        f"source /opt/ros/jazzy/setup.bash && "
        f"source '{root}/ros2_ws/install/setup.bash'"
    )

    launch_proc = None
    rec_proc = None
    try:
        launch_cmd = (
            f"{ros_setup} && ros2 launch genz_icp odometry.launch.py "
            f"topic:=/velodyne_points config_file:='{args.config}' visualize:={args.visualize}"
        )
        launch_proc = subprocess.Popen(
            ["bash", "-lc", launch_cmd],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            preexec_fn=os.setsid,
        )
        time.sleep(5)

        rec_cmd = (
            f"{ros_setup} && python3 '{root}/scripts/record_odometry.py' "
            f"--topic /genz/odometry --output '{est_tum}'"
        )
        rec_proc = subprocess.Popen(
            ["bash", "-lc", rec_cmd],
            preexec_fn=os.setsid,
        )
        time.sleep(2)

        play_cmd = f"{ros_setup} && ros2 bag play '{bag_dir}' --rate {args.rate}"
        t0 = time.monotonic()
        subprocess.run(["bash", "-lc", play_cmd], check=True)
        elapsed = time.monotonic() - t0
        print(f"Bag playback at rate={args.rate} finished in {elapsed:.2f}s")
        time.sleep(2)
    finally:
        for proc in (rec_proc, launch_proc):
            if proc and proc.poll() is None:
                os.killpg(os.getpgid(proc.pid), signal.SIGINT)
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                    proc.wait()


if __name__ == "__main__":
    main()

