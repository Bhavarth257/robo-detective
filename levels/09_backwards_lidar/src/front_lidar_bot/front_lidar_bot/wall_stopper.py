#!/usr/bin/env python3
"""Drive forward and stop before the wall ahead.

Every scan point is transformed into base_link with TF (so the node works for
any lidar mounting), then the closest point inside the robot's forward corridor
decides whether we may keep driving. If TF fails, the robot does NOT move.
"""
import math

import rclpy
from rclpy.node import Node
from rclpy.duration import Duration
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener, TransformException


def quat_to_yaw(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


class WallStopper(Node):

    def __init__(self):
        super().__init__('wall_stopper')
        self.declare_parameter('scan_topic', '/scan')
        self.declare_parameter('base_frame', 'base_link')
        self.declare_parameter('stop_distance', 0.5)   # m from the robot's front bumper
        self.declare_parameter('speed', 0.15)
        self.base = self.get_parameter('base_frame').value
        self.stop_d = self.get_parameter('stop_distance').value
        self.speed = self.get_parameter('speed').value
        self.front_edge = 0.04                          # bumper is 4 cm ahead of base_link
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(LaserScan, self.get_parameter('scan_topic').value,
                                 self.on_scan, qos_profile_sensor_data)
        self.last_ok = None
        self.stopped_logged = False
        self.create_timer(0.1, self.watchdog)
        self.get_logger().info('Wall stopper ready: driving until a wall is '
                               f'{self.stop_d} m ahead')

    def on_scan(self, scan):
        try:
            tf = self.tf_buffer.lookup_transform(self.base, scan.header.frame_id, Time(),
                                                 timeout=Duration(seconds=0.1))
        except TransformException as ex:
            self.get_logger().warn(f'Cannot transform scan into {self.base}: {ex}',
                                   throttle_duration_sec=2.0)
            self.cmd_pub.publish(Twist())
            return
        t = tf.transform.translation
        yaw = quat_to_yaw(tf.transform.rotation)
        c, s = math.cos(yaw), math.sin(yaw)
        ahead = float('inf')
        for i, r in enumerate(scan.ranges):
            if not (scan.range_min < r < scan.range_max):
                continue
            a = scan.angle_min + i * scan.angle_increment
            lx, ly = r * math.cos(a), r * math.sin(a)
            bx = t.x + c * lx - s * ly
            by = t.y + s * lx + c * ly
            if bx > 0.0 and abs(by) < 0.15:
                ahead = min(ahead, bx - self.front_edge)
        cmd = Twist()
        if ahead > self.stop_d:
            cmd.linear.x = self.speed
            self.stopped_logged = False
        elif not self.stopped_logged:
            self.get_logger().info(f'Wall {ahead:.2f} m ahead - stopping')
            self.stopped_logged = True
        self.cmd_pub.publish(cmd)
        self.last_ok = self.get_clock().now()

    def watchdog(self):
        if self.last_ok is None:
            return
        if (self.get_clock().now() - self.last_ok) > Duration(seconds=1.0):
            self.cmd_pub.publish(Twist())


def main(args=None):
    rclpy.init(args=args)
    node = WallStopper()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
