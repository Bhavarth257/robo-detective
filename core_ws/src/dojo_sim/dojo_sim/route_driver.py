#!/usr/bin/env python3
"""Virtual human driver: drives the robot along a list of world waypoints.

It steers with Gazebo's ground-truth pose (/dojo/ground_truth), like a person
watching the robot and holding a joystick. That means it still drives the right
route even when the robot's own odometry or localization is broken.

Params:
  route        [x0, y0, x1, y1, ...] in world coordinates
  speed        forward speed (m/s)
  start_delay  seconds (sim time) to wait before driving
  loop         repeat the route forever
Publishes /dojo/route_done (std_msgs/Bool, latched) when the route is finished.
"""
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


class RouteDriver(Node):

    def __init__(self):
        super().__init__('virtual_driver')
        self.declare_parameter('route', [0.0, 0.0])
        self.declare_parameter('speed', 0.2)
        self.declare_parameter('start_delay', 4.0)
        self.declare_parameter('loop', False)
        self.declare_parameter('cmd_topic', '/cmd_vel')
        r = list(self.get_parameter('route').value)
        self.route = [(r[i], r[i + 1]) for i in range(0, len(r) - 1, 2)]
        self.speed = self.get_parameter('speed').value
        self.delay = self.get_parameter('start_delay').value
        self.loop = self.get_parameter('loop').value
        self.idx = 0
        self.pose = None
        self.t_start = None
        self.done = False
        self.cmd_pub = self.create_publisher(Twist, self.get_parameter('cmd_topic').value, 10)
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.done_pub = self.create_publisher(Bool, '/dojo/route_done', latched)
        self.done_pub.publish(Bool(data=False))
        self.create_subscription(Odometry, '/dojo/ground_truth', self.on_gt, 10)
        self.create_timer(0.05, self.tick)
        self.get_logger().info(f'Virtual driver ready: {len(self.route)} waypoints')

    def on_gt(self, msg):
        p = msg.pose.pose
        self.pose = (p.position.x, p.position.y, yaw_of(p.orientation))

    def tick(self):
        if self.pose is None or self.done:
            return
        now = self.get_clock().now().nanoseconds * 1e-9
        if self.t_start is None:
            self.t_start = now
        if now - self.t_start < self.delay:
            return
        x, y, th = self.pose
        tx, ty = self.route[self.idx]
        dist = math.hypot(tx - x, ty - y)
        cmd = Twist()
        if dist < 0.12:
            self.idx += 1
            if self.idx >= len(self.route):
                if self.loop:
                    self.idx = 0
                else:
                    self.done = True
                    self.cmd_pub.publish(Twist())
                    self.done_pub.publish(Bool(data=True))
                    self.get_logger().info('Route finished')
                    return
            return
        err = wrap(math.atan2(ty - y, tx - x) - th)
        cmd.angular.z = max(-1.5, min(1.5, 2.5 * err))
        if abs(err) < 0.35:
            cmd.linear.x = min(self.speed, 0.6 * dist + 0.05) * (1.0 - abs(err) / 0.35 * 0.5)
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = RouteDriver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
