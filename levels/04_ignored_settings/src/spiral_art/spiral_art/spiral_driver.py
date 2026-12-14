#!/usr/bin/env python3
"""Draws an Archimedean-style spiral: constant turn rate, growing forward speed."""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.srv import SetPen


class SpiralDriver(Node):

    def __init__(self):
        super().__init__('spiral_driver')
        self.declare_parameter('linear_speed', 0)
        self.declare_parameter('angular_speed', 2.0)
        self.declare_parameter('growth_rate', 0.0)
        self.declare_parameter('duration', 25.0)
        self.declare_parameter('pen_r', 255)
        self.declare_parameter('pen_g', 255)
        self.declare_parameter('pen_b', 255)
        self.declare_parameter('pen_width', 2)

        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pen_cli = self.create_client(SetPen, '/turtle1/set_pen')
        self.start = None
        self.create_timer(0.05, self.tick)

    def p(self, name):
        return self.get_parameter(name).value

    def set_pen(self):
        req = SetPen.Request(r=self.p('pen_r'), g=self.p('pen_g'), b=self.p('pen_b'),
                             width=self.p('pen_width'), off=0)
        self.pen_cli.call_async(req)

    def tick(self):
        if self.start is None:
            if not self.pen_cli.service_is_ready():
                return
            self.set_pen()
            self.start = self.get_clock().now()
            self.get_logger().info(
                f"Drawing spiral: v0={self.p('linear_speed')} w={self.p('angular_speed')} "
                f"growth={self.p('growth_rate')}")
        t = (self.get_clock().now() - self.start).nanoseconds * 1e-9
        cmd = Twist()
        if t < self.p('duration'):
            cmd.linear.x = float(self.p('linear_speed') + self.p('growth_rate') * t)
            cmd.angular.z = float(self.p('angular_speed'))
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = SpiralDriver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
