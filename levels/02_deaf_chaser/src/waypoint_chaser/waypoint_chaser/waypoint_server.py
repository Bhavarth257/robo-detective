#!/usr/bin/env python3
"""Publishes the turtle's current target waypoint and advances through a route."""
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import Point
from turtlesim.msg import Pose


class WaypointServer(Node):

    def __init__(self):
        super().__init__('waypoint_server')
        self.declare_parameter('waypoints_x', [5.0])
        self.declare_parameter('waypoints_y', [5.0])
        self.declare_parameter('reach_tolerance', 0.3)
        xs = self.get_parameter('waypoints_x').value
        ys = self.get_parameter('waypoints_y').value
        self.route = list(zip(xs, ys))
        self.tol = self.get_parameter('reach_tolerance').value
        self.idx = 0

        # Waypoints are streamed continuously, so dropping one is harmless.
        self.wp_pub = self.create_publisher(Point, '/next_waypoint', qos_profile_sensor_data)
        self.create_subscription(Pose, '/turtle1/pose', self.on_pose, 10)
        self.create_timer(0.2, self.publish_target)
        self.get_logger().info(f'Loaded route with {len(self.route)} waypoints')

    def publish_target(self):
        x, y = self.route[self.idx]
        self.wp_pub.publish(Point(x=float(x), y=float(y), z=0.0))

    def on_pose(self, pose):
        x, y = self.route[self.idx]
        if math.hypot(x - pose.x, y - pose.y) < self.tol:
            self.get_logger().info(f'Waypoint {self.idx} reached ({x:.1f}, {y:.1f})')
            self.idx = (self.idx + 1) % len(self.route)


def main(args=None):
    rclpy.init(args=args)
    node = WaypointServer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
