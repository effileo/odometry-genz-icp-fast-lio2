#!/usr/bin/env python3
"""Run GenZ-ICP + RViz2 + trajectory recorder + ROS 2 bag playback + screen recording."""

import os
import signal
import subprocess
import time
from pathlib import Path

from gi.repository import Gio, GLib


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    results_dir = root / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    bag_dir = root / "data" / "subt_mrs_long_corridor_ros2"
    est_tum = results_dir / "est_genz_icp_long_corridor.tum"
    screenshot_path = results_dir / "rviz_long_corridor.png"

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
    screenshot_proxy = Gio.DBusProxy.new_sync(
        bus,
        Gio.DBusProxyFlags.NONE,
        None,
        "org.gnome.Shell.Screenshot",
        "/org/gnome/Shell/Screenshot",
        "org.gnome.Shell.Screenshot",
        None,
    )

    ros_setup = (
        f"source /opt/ros/jazzy/setup.bash && "
        f"source '{root}/ros2_ws/install/setup.bash'"
    )

    # Start GNOME screencast
    sc_template = str(results_dir / "genz_icp_long_corridor_%d_%t.webm")
    sc_res = screencast_proxy.call_sync(
        "Screencast",
        GLib.Variant("(sa{sv})", (sc_template, {"framerate": GLib.Variant("i", 15)})),
        Gio.DBusCallFlags.NONE,
        -1,
        None,
    )
    print("Screencast started:", sc_res.unpack())

    launch_proc = None
    rec_proc = None
    try:
        # 1. Start GenZ-ICP + RViz2
        launch_cmd = (
            f"{ros_setup} && ros2 launch genz_icp odometry.launch.py "
            f"topic:=/velodyne_points config_file:=long_corridor.yaml visualize:=true"
        )
        launch_proc = subprocess.Popen(
            ["bash", "-lc", launch_cmd],
            preexec_fn=os.setsid,
        )
        time.sleep(6)

        # 2. Start trajectory recorder
        rec_cmd = (
            f"{ros_setup} && python3 '{root}/scripts/record_odometry.py' "
            f"--topic /genz/odometry --output '{est_tum}'"
        )
        rec_proc = subprocess.Popen(
            ["bash", "-lc", rec_cmd],
            preexec_fn=os.setsid,
        )
        time.sleep(2)

        # 3. Play ROS 2 bag at 1.0x
        play_cmd = f"{ros_setup} && ros2 bag play '{bag_dir}'"
        t0 = time.monotonic()
        subprocess.run(["bash", "-lc", play_cmd], check=True)
        elapsed = time.monotonic() - t0
        print(f"Bag playback finished in {elapsed:.2f}s")

        # Let final messages flush and capture RViz screenshot
        time.sleep(3)
        ss_res = screenshot_proxy.call_sync(
            "Screenshot",
            GLib.Variant("(bbs)", (True, False, str(screenshot_path))),
            Gio.DBusCallFlags.NONE,
            -1,
            None,
        )
        print("Screenshot saved:", ss_res.unpack())
        time.sleep(1)

    finally:
        if rec_proc and rec_proc.poll() is None:
            os.killpg(os.getpgid(rec_proc.pid), signal.SIGINT)
            try:
                rec_proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(rec_proc.pid), signal.SIGTERM)

        if launch_proc and launch_proc.poll() is None:
            os.killpg(os.getpgid(launch_proc.pid), signal.SIGINT)
            try:
                launch_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(launch_proc.pid), signal.SIGTERM)

        try:
            stop_res = screencast_proxy.call_sync(
                "StopScreencast", None, Gio.DBusCallFlags.NONE, -1, None
            )
            print("Screencast stopped:", stop_res.unpack())
        except Exception as exc:
            print("StopScreencast warning:", exc)


if __name__ == "__main__":
    main()

