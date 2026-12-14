#!/usr/bin/env python3
"""Covers the lawn with back-and-forth rows (boustrophedon coverage).

Uses RELATIVE topic names ('cmd_vel', 'pose') so it can be pointed at any
turtle with a namespace or remapping.
"""
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

X_MIN, X_MAX = 1.5, 9.5
Y_MIN, Y_MAX = 1.5, 9.5
ROW_SPACING = 2.0


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def lawn_rows():
    pts, y, left_to_right = [], Y_MIN, True
    while y <= Y_MAX + 1e-6:
        xs = (X_MIN, X_MAX) if left_to_right else (X_MAX, X_MIN)
        pts += [(xs[0], y), (xs[1], y)]
        y += ROW_SPACING
        left_to_right = not left_to_right
    return pts


class Mower(Node):

    def __init__(self):
        super().__init__('mower')
        self.route = lawn_rows()
        self.idx = 0
        self.pose = None
        self.create_subscription(Pose, 'pose', self.on_pose, 10)
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_timer(0.03, self.control)
        self.get_logger().info(f'Mowing {len(self.route) // 2} rows')

    def on_pose(self, msg):
        if self.pose is None:
            self.get_logger().info('Got first pose, engine started')
        self.pose = msg

    def control(self):
        if self.pose is None:
            self.get_logger().warn('No pose yet... is the mower connected to a turtle?',
                                   throttle_duration_sec=3.0)
            return
        if self.idx >= len(self.route):
            self.cmd_pub.publish(Twist())
            return
        tx, ty = self.route[self.idx]
        dx, dy = tx - self.pose.x, ty - self.pose.y
        if math.hypot(dx, dy) < 0.15:
            self.idx += 1
            if self.idx == len(self.route):
                self.get_logger().info('Lawn finished!')
            return
        err = wrap(math.atan2(dy, dx) - self.pose.theta)
        cmd = Twist()
        cmd.angular.z = max(-4.0, min(4.0, 6.0 * err))
        if abs(err) < 0.2:
            cmd.linear.x = min(3.0, 2.0 * math.hypot(dx, dy) + 0.3)
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = Mower()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
