#!/usr/bin/env python3
"""Run GenZ-ICP + centered 1080p RViz2 + bag playback + GNOME screen recording."""

import argparse
import os
import signal
import subprocess
import time
from pathlib import Path

from gi.repository import Gio, GLib


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rate", type=float, default=0.5)
    parser.add_argument(
        "--rviz-config",
        default=str(
            Path(__file__).resolve().parent.parent
            / "configs"
            / "genz_icp_1080p.rviz"
        ),
    )
    parser.add_argument(
        "--output-tum",
        default=str(
            Path(__file__).resolve().parent.parent
            / "results"
            / "est_genz_icp_rviz_run.tum"
        ),
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    results_dir = root / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    bag_dir = root / "data" / "subt_mrs_long_corridor_ros2"

    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    screencast_proxy = Gio.DBusProxy.new_sync(
        bus,
        Gio.DBusProxyFlags.NONE,
        None,
        "org.gnome.Shell.Screencast",
        "/org/gnome/Shell/Screencast",
        "org.gnome.Shell.Screencast",
        None,
    )

    ros_setup = (
        f"source /opt/ros/jazzy/setup.bash && "
        f"source '{root}/ros2_ws/install/setup.bash'"
    )

    sc_template = str(results_dir / "genz_icp_long_corridor_%d_%t.webm")
    sc_res = screencast_proxy.call_sync(
        "Screencast",
        GLib.Variant("(sa{sv})", (sc_template, {"framerate": GLib.Variant("i", 15)})),
        Gio.DBusCallFlags.NONE,
        -1,
        None,
    )
    print("Screencast started:", sc_res.unpack())

    node_proc = None
    rviz_proc = None
    rec_proc = None
    try:
        node_cmd = (
            f"{ros_setup} && ros2 run genz_icp odometry_node --ros-args "
            f"-p config_file:=long_corridor.yaml -p visualize:=true "
            f"-p odom_frame:=odom -p publish_odom_tf:=true "
            f"--remap pointcloud_topic:=/velodyne_points"
        )
        node_proc = subprocess.Popen(
            ["bash", "-lc", node_cmd],
            preexec_fn=os.setsid,
        )
        time.sleep(2)

        rviz_log = open("/tmp/rviz_run.log", "w")
        rviz_cmd = f"{ros_setup} && QT_QPA_PLATFORM=xcb rviz2 -d '{args.rviz_config}'"
        rviz_proc = subprocess.Popen(
            ["bash", "-lc", rviz_cmd],
            stdout=rviz_log,
            stderr=subprocess.STDOUT,
            preexec_fn=os.setsid,
        )
        time.sleep(5)
        print("RViz2 running (poll):", rviz_proc.poll())

        rec_cmd = (
            f"{ros_setup} && python3 '{root}/scripts/record_odometry.py' "
            f"--topic /genz/odometry --output '{args.output_tum}'"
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
        time.sleep(3)
    finally:
        for proc in (rec_proc, rviz_proc, node_proc):
            if proc and proc.poll() is None:
                os.killpg(os.getpgid(proc.pid), signal.SIGINT)
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                    proc.wait()

        try:
            stop_res = screencast_proxy.call_sync(
                "StopScreencast", None, Gio.DBusCallFlags.NONE, -1, None
            )
            print("Screencast stopped:", stop_res.unpack())
        except Exception as exc:
            print("StopScreencast warning:", exc)


if __name__ == "__main__":
    main()
