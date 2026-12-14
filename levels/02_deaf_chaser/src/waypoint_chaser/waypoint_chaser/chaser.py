#!/usr/bin/env python3
"""Proportional go-to-point controller that chases /next_waypoint."""
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point, Twist
from turtlesim.msg import Pose

K_LIN = 1.5
K_ANG = 6.0
MAX_LIN = 2.5


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


class Chaser(Node):

    def __init__(self):
        super().__init__('chaser')
        self.pose = None
        self.target = None
        self.create_subscription(Pose, '/turtle1/pose', self.on_pose, 10)
        self.create_subscription(Point, '/next_waypoint', self.on_waypoint, 10)
        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.create_timer(0.05, self.control)

    def on_pose(self, msg):
        self.pose = msg

    def on_waypoint(self, msg):
        if self.target is None or (msg.x, msg.y) != (self.target.x, self.target.y):
            self.get_logger().info(f'New target: ({msg.x:.2f}, {msg.y:.2f})')
        self.target = msg

    def control(self):
        if self.target is None or self.pose is None:
            self.get_logger().info('Waiting for first waypoint on /next_waypoint...',
                                   throttle_duration_sec=2.0)
            return
        dx = self.target.x - self.pose.x
        dy = self.target.y - self.pose.y
        heading_err = wrap(math.atan2(dy, dx) - self.pose.theta)
        cmd = Twist()
        cmd.angular.z = K_ANG * heading_err
        if abs(heading_err) < 0.5:
            cmd.linear.x = min(MAX_LIN, K_LIN * math.hypot(dx, dy))
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = Chaser()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
