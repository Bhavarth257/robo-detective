#!/usr/bin/env python3
"""Open-loop square patrol for turtle1.

Drives forward for SIDE_TIME seconds, turns 90 degrees, repeats forever.
"""
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

LINEAR_SPEED = 1.0          # m/s
ANGULAR_SPEED = math.pi / 2  # rad/s  -> 90 deg turn takes 1 s
SIDE_TIME = 3.0             # s
TURN_TIME = 1.0             # s
RATE_HZ = 10.0


class SquareDriver(Node):

    def __init__(self):
        super().__init__('square_driver')
        self.cmd_pub = self.create_publisher(Twist, '/turtle_1/cmd_vel', 10)
        self.timer = self.create_timer(1.0 / RATE_HZ, self.tick)
        self.phase = 'forward'
        self.side = 1
        self.phase_start = self.get_clock().now()
        self.get_logger().info('Square patrol started. Driving side 1...')

    def elapsed(self):
        return (self.get_clock().now() - self.phase_start).nanoseconds * 1e-9

    def switch(self, phase):
        self.phase = phase
        self.phase_start = self.get_clock().now()

    def tick(self):
        cmd = Twist()
        if self.phase == 'forward':
            cmd.linear.x = LINEAR_SPEED
            if self.elapsed() >= SIDE_TIME:
                self.switch('turn')
        else:
            cmd.angular.z = ANGULAR_SPEED
            if self.elapsed() >= TURN_TIME:
                self.side = self.side % 4 + 1
                self.get_logger().info(f'Corner done. Driving side {self.side}...')
                self.switch('forward')
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = SquareDriver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
