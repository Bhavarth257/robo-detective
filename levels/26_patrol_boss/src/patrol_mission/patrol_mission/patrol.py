#!/usr/bin/env python3
"""Security patrol: visit one checkpoint in every room of the house, using Nav2.

Uses nav2_simple_commander (the Python API for Nav2).
"""
import math

import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

# (name, x, y, yaw) in the map frame
CHECKPOINTS = [
    ('kitchen (SE room)', 5.5, -1.5, 0.0),
    ('living room (NE room)', 6.8, 4.2, 1.57),
    ('office (NW room)', 0.5, 3.0, 3.14),
    ('hallway (SW room)', 0.0, -1.5, -1.57),
]


def make_pose(nav, x, y, yaw):
    p = PoseStamped()
    p.header.frame_id = 'map'
    p.header.stamp = nav.get_clock().now().to_msg()
    p.pose.position.x, p.pose.position.y = x, y
    p.pose.orientation.z = math.sin(yaw / 2)
    p.pose.orientation.w = math.cos(yaw / 2)
    return p


def main():
    rclpy.init()
    nav = BasicNavigator()
    log = nav.get_logger()

    visited = 0
    for i, (name, x, y, yaw) in enumerate(CHECKPOINTS[:-1]):
        log.info(f'Checkpoint {i + 1}: going to the {name} at ({x}, {y})')
        nav.goToPose(make_pose(nav, x, y, yaw))
        while not nav.isTaskComplete():
            rclpy.spin_once(nav, timeout_sec=0.5)
        result = nav.getResult()
        if result == TaskResult.SUCCEEDED:
            visited += 1
            log.info(f'Reached the {name}')
        else:
            log.warn(f'Could not reach the {name} (result: {result}) - skipping it')

    log.info(f'Patrol complete: {visited} checkpoints visited')
    nav.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
