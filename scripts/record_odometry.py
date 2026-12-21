#!/usr/bin/env python3
"""Subscribe to /genz/odometry and save poses in TUM format for evo evaluation."""

import argparse
import math
from pathlib import Path

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy


class OdomRecorder(Node):
    def __init__(self, topic: str, output_path: Path) -> None:
        super().__init__("odom_tum_recorder")
        self.output_path = output_path
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.output_path.open("w")
        self.count = 0
        self.total_dist = 0.0
        self.prev_xyz = None

        qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=200,
        )
        self.sub = self.create_subscription(Odometry, topic, self.callback, qos)
        self.get_logger().info(f"Recording {topic} -> {self.output_path}")

    def callback(self, msg: Odometry) -> None:
        t = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        self.file.write(
            f"{t:.9f} {p.x:.9f} {p.y:.9f} {p.z:.9f} "
            f"{q.x:.9f} {q.y:.9f} {q.z:.9f} {q.w:.9f}\n"
        )
        if self.prev_xyz is not None:
            dx = p.x - self.prev_xyz[0]
            dy = p.y - self.prev_xyz[1]
            dz = p.z - self.prev_xyz[2]
            self.total_dist += math.sqrt(dx * dx + dy * dy + dz * dz)
        self.prev_xyz = (p.x, p.y, p.z)
        self.count += 1
        if self.count % 200 == 0:
            self.file.flush()
            self.get_logger().info(
                f"Recorded {self.count} poses (path length: {self.total_dist:.2f} m)"
            )

    def close(self) -> None:
        self.file.flush()
        self.file.close()
        self.get_logger().info(
            f"Finished recording {self.count} poses (total path: {self.total_dist:.2f} m)"
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", default="/genz/odometry")
    parser.add_argument(
        "--output",
        default=str(
            Path(__file__).resolve().parent.parent
            / "results"
            / "est_genz_icp_long_corridor.tum"
        ),
    )
    args, unknown = parser.parse_known_args()

    rclpy.init(args=unknown)
    node = OdomRecorder(args.topic, Path(args.output))
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()

