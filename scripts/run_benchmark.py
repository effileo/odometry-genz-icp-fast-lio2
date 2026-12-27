#!/usr/bin/env python3
"""Record GenZ-ICP in RViz2 at 1920x1080: normal window, then fullscreen, then a smooth zoom to the whole route.

Everything runs on a nested X display (Xephyr), so desktop popups never reach the video.
Needs: sudo apt install xserver-xephyr xinput gstreamer1.0-plugins-good gstreamer1.0-tools
"""

import argparse
import ctypes as C
import os
import signal
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
F11 = 0xFFC8


class Pointer:
    """Minimal XTest mouse and keyboard control for the nested display."""

    def __init__(self, display: str) -> None:
        self.x11 = C.CDLL("libX11.so.6")
        self.xtst = C.CDLL("libXtst.so.6")
        self.x11.XOpenDisplay.restype = C.c_void_p
        self.x11.XDefaultRootWindow.restype = C.c_ulong
        self.dpy = C.c_void_p(self.x11.XOpenDisplay(display.encode()))
        if not self.dpy.value:
            raise RuntimeError(f"Cannot open display {display}")

    @staticmethod
    def block_real_input(display: str) -> None:
        """Detach the desktop mouse and keyboard; only XTest events then reach the recording."""
        env = dict(os.environ, DISPLAY=display)
        names = subprocess.run(["xinput", "list", "--name-only"], env=env, capture_output=True,
                               text=True, check=True).stdout.splitlines()
        for name in names:
            if "Xephyr" in name:
                subprocess.run(["xinput", "disable", name], env=env, check=True)

    def move(self, x: int, y: int) -> None:
        self.xtst.XTestFakeMotionEvent(self.dpy, -1, x, y, 0)
        self.x11.XFlush(self.dpy)

    def button(self, number: int, down: int) -> None:
        self.xtst.XTestFakeButtonEvent(self.dpy, number, down, 0)
        self.x11.XFlush(self.dpy)

    def fullscreen(self) -> None:
        root = C.c_ulong(self.x11.XDefaultRootWindow(self.dpy))
        root_ret, child, mask = C.c_ulong(), C.c_ulong(), C.c_uint()
        xy = [C.c_int() for _ in range(4)]
        self.x11.XQueryPointer(self.dpy, root, C.byref(root_ret), C.byref(child),
                               *[C.byref(v) for v in xy], C.byref(mask))
        self.x11.XSetInputFocus(self.dpy, child, 1, C.c_ulong(0))
        self.x11.XFlush(self.dpy)
        time.sleep(0.4)
        key = self.x11.XKeysymToKeycode(self.dpy, C.c_ulong(F11))
        self.xtst.XTestFakeKeyEvent(self.dpy, key, 1, 0)
        self.xtst.XTestFakeKeyEvent(self.dpy, key, 0, 0)
        self.x11.XFlush(self.dpy)

    def zoom_in(self, x: int, y: int, pixels: int, step_time: float) -> None:
        """Right-drag upwards; RViz zooms about 1% per pixel."""
        self.button(3, 1)
        for i in range(1, pixels + 1):
            self.move(x, y - i)
            time.sleep(step_time)
        self.button(3, 0)


def stop(proc: subprocess.Popen) -> None:
    if proc.poll() is None:
        os.killpg(proc.pid, signal.SIGINT)
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT, help="repository root")
    ap.add_argument("--rate", type=float, default=0.5)
    ap.add_argument("--rviz-config", type=Path)
    ap.add_argument("--output", type=Path, help="video file (.webm)")
    ap.add_argument("--output-tum", type=Path)
    ap.add_argument("--display", default=":77")
    ap.add_argument("--intro", type=float, default=8.0, help="seconds in the normal window")
    ap.add_argument("--duration", type=float, default=0, help="stop playback early after this many bag seconds")
    ap.add_argument("--zoom-pixels", type=int, default=115)
    args = ap.parse_args()
    root = args.root.resolve()
    rviz_cfg = args.rviz_config or root / "configs" / "genz_icp_recording.rviz"
    video = args.output or root / "results" / "genz_icp_long_corridor.webm"
    tum = args.output_tum or root / "results" / "est_genz_icp_rviz_run.tum"
    bag = root / "data" / "subt_mrs_long_corridor_ros2"

    env = dict(os.environ, ROS_DOMAIN_ID="77")
    gui = dict(env, DISPLAY=args.display, QT_QPA_PLATFORM="xcb")
    ros = f"source /opt/ros/jazzy/setup.bash && source '{root}/ros2_ws/install/setup.bash' && exec "
    procs = []

    def start(cmd: str, environment: dict, use_ros: bool = True) -> subprocess.Popen:
        proc = subprocess.Popen(["bash", "-c", (ros if use_ros else "exec ") + cmd], env=environment,
                                start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        procs.append(proc)
        return proc

    try:
        start(f"Xephyr {args.display} -screen 1920x1080 -ac -br -noreset", env, use_ros=False)
        time.sleep(2)
        pointer = Pointer(args.display)
        pointer.block_real_input(args.display)
        start("ros2 run genz_icp odometry_node --ros-args -p config_file:=long_corridor.yaml "
              "-p visualize:=true -p odom_frame:=odom -p publish_odom_tf:=true "
              "--remap pointcloud_topic:=/velodyne_points", env)
        start(f"rviz2 -d '{rviz_cfg}'", gui)
        start(f"python3 '{root}/scripts/record_odometry.py' --output '{tum}'", env)
        time.sleep(6)
        recorder = start("gst-launch-1.0 -e ximagesrc use-damage=0 show-pointer=false "
                         "! video/x-raw,framerate=15/1 ! videoconvert "
                         "! vp8enc deadline=1 cpu-used=8 threads=2 target-bitrate=6000000 "
                         f"! webmmux ! filesink location='{video}'", gui, use_ros=False)
        time.sleep(1)
        player = start(f"ros2 bag play '{bag}' --rate {args.rate}" + (f" --playback-duration {args.duration}" if args.duration else ""), env)
        pointer.move(1200, 700)
        time.sleep(args.intro)
        pointer.fullscreen()
        time.sleep(1.5)
        pointer.zoom_in(1200, 700, args.zoom_pixels, 0.04)
        code = player.wait()
        time.sleep(6)  # hold on the finished route
        stop(recorder)
        print(f"bag exit {code}; video {video}")
    finally:
        for proc in reversed(procs):
            stop(proc)


if __name__ == "__main__":
    main()
