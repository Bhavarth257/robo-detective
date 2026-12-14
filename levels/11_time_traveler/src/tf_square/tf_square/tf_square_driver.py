#!/usr/bin/env python3
"""Drive a square in the odom frame, reading the robot pose from TF.

Every control tick asks TF: "where was base_footprint in odom 0.15 s ago?"
"""
import math

import rclpy
from rclpy.node import Node
from rclpy.duration import Duration
from geometry_msgs.msg import Twist
from tf2_ros import Buffer, TransformListener, TransformException

SQUARE = [(1.5, 0.0), (1.5, 0.6), (0.0, 0.6), (0.0, 0.0)]


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


class TfSquareDriver(Node):

    def __init__(self):
        super().__init__('tf_square_driver')
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.idx = 0
        self.create_timer(0.1, self.control)
        self.get_logger().info('TF square driver started')

    def robot_pose(self):
        # Ask for the pose 0.15 s ago: TF data always arrives with a little delay
        now = self.get_clock().now()
        if now.nanoseconds < 500_000_000:
            raise TransformException('clock not started yet')
        stamp = now - Duration(seconds=0.15)
        tf = self.tf_buffer.lookup_transform('odom', 'base_footprint', stamp)
        t, q = tf.transform.translation, tf.transform.rotation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        return t.x, t.y, yaw

    def control(self):
        try:
            x, y, th = self.robot_pose()
        except TransformException as ex:
            self.get_logger().warn(f'No robot pose: {ex}', throttle_duration_sec=2.0)
            self.cmd_pub.publish(Twist())
            return
        tx, ty = SQUARE[self.idx]
        dist = math.hypot(tx - x, ty - y)
        if dist < 0.1:
            self.get_logger().info(f'Corner {self.idx} reached')
            self.idx = (self.idx + 1) % len(SQUARE)
            return
        err = wrap(math.atan2(ty - y, tx - x) - th)
        cmd = Twist()
        cmd.angular.z = max(-1.2, min(1.2, 2.5 * err))
        if abs(err) < 0.3:
            cmd.linear.x = min(0.2, 0.6 * dist + 0.05)
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = TfSquareDriver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
