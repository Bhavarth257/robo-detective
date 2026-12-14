#!/usr/bin/env python3
"""Screensaver-style bouncer.

* A 20 Hz timer publishes velocity commands.
* The pose callback looks 1 m ahead; if that point is outside the safe box it
  changes the pen colour (turtlesim service) and starts turning.
"""
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from turtlesim.srv import SetPen

SAFE_MIN, SAFE_MAX = 1.0, 10.0
LOOKAHEAD = 1.0
SPEED = 2.0
TURN_RATE = 2.5
COLOURS = [(255, 80, 80), (80, 255, 80), (80, 160, 255), (255, 220, 60), (230, 90, 255)]


class Bouncer(Node):

    def __init__(self):
        super().__init__('bouncer')
        self.state = 'drive'
        self.bounces = 0
        self.pose = None
        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pen_cli = self.create_client(SetPen, '/turtle1/set_pen')
        self.create_subscription(Pose, '/turtle1/pose', self.on_pose, 10)
        self.create_timer(0.05, self.drive)
        self.get_logger().info('Bouncer ready')

    def lookahead_safe(self, pose):
        ax = pose.x + LOOKAHEAD * math.cos(pose.theta)
        ay = pose.y + LOOKAHEAD * math.sin(pose.theta)
        return SAFE_MIN < ax < SAFE_MAX and SAFE_MIN < ay < SAFE_MAX

    def change_pen(self):
        r, g, b = COLOURS[self.bounces % len(COLOURS)]
        req = SetPen.Request(r=r, g=g, b=b, width=3, off=0)
        result = self.pen_cli.call(req)
        return result is not None

    def on_pose(self, pose):
        self.pose = pose
        safe = self.lookahead_safe(pose)
        if self.state == 'drive' and not safe:
            self.bounces += 1
            self.get_logger().info(f'Wall ahead! Bounce #{self.bounces}, changing pen colour...')
            self.change_pen()
            self.get_logger().info('Pen changed, turning')
            self.state = 'turn'
        elif self.state == 'turn' and safe:
            self.state = 'drive'

    def drive(self):
        cmd = Twist()
        if self.state == 'drive':
            cmd.linear.x = SPEED
        else:
            cmd.angular.z = TURN_RATE
            cmd.linear.x = 0.3
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = Bouncer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
