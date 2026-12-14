#!/usr/bin/env python3
"""Traces a regular polygon (default: hexagon) with a turn-then-drive controller.

Debug topics (plot them!):
  /tracer/heading_error  std_msgs/Float64   [rad]
  /tracer/distance_error std_msgs/Float64   [m]
"""
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64
from turtlesim.msg import Pose

K_ANG = 3.0
MAX_ANG = 1.5        # rad/s
K_LIN = 1.2
MAX_LIN = 2.0        # m/s
ALIGN_TOL = 0.08     # rad: only drive forward when this well aligned
REACH_TOL = 0.12     # m


class PolygonTracer(Node):

    def __init__(self):
        super().__init__('polygon_tracer')
        self.declare_parameter('sides', 6)
        self.declare_parameter('radius', 3.0)
        self.declare_parameter('center_x', 5.544)
        self.declare_parameter('center_y', 5.544)
        n = self.get_parameter('sides').value
        r = self.get_parameter('radius').value
        cx = self.get_parameter('center_x').value
        cy = self.get_parameter('center_y').value
        self.vertices = [(cx + r * math.cos(2 * math.pi * k / n),
                          cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        self.idx = 0
        self.pose = None

        self.create_subscription(Pose, '/turtle1/pose', self.on_pose, 10)
        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.herr_pub = self.create_publisher(Float64, '/tracer/heading_error', 10)
        self.derr_pub = self.create_publisher(Float64, '/tracer/distance_error', 10)
        self.create_timer(0.02, self.control)
        self.get_logger().info(f'Tracing a {n}-gon, radius {r}')

    def on_pose(self, msg):
        self.pose = msg

    def control(self):
        if self.pose is None:
            return
        tx, ty = self.vertices[self.idx]
        dx, dy = tx - self.pose.x, ty - self.pose.y
        dist = math.hypot(dx, dy)

        if dist < REACH_TOL:
            self.get_logger().info(f'Vertex {self.idx} reached')
            self.idx = (self.idx + 1) % len(self.vertices)
            return

        desired_heading = math.atan2(dy, dx)
        heading_err = desired_heading - self.pose.theta

        cmd = Twist()
        cmd.angular.z = max(-MAX_ANG, min(MAX_ANG, K_ANG * heading_err))
        if abs(heading_err) < ALIGN_TOL:
            cmd.linear.x = min(MAX_LIN, K_LIN * dist + 0.2)
        self.cmd_pub.publish(cmd)
        self.herr_pub.publish(Float64(data=heading_err))
        self.derr_pub.publish(Float64(data=dist))


def main(args=None):
    rclpy.init(args=args)
    node = PolygonTracer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
