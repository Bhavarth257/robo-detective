#!/usr/bin/env python3
"""Spawn the dojo TurtleBot3 Burger into a running Gazebo Fortress world.

All robot hardware settings come from ROS parameters (usually a level's
robot.yaml), so a level can ship a robot with "wrong" settings.
"""
import os
import string
import subprocess
import sys
import tempfile

import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_share_directory

FRONT_LASER = """
    <link name="front_laser">
      <pose>0.07 0 0.11 0 0 0</pose>
      <inertial><mass>0.02</mass><inertia><ixx>1e-5</ixx><iyy>1e-5</iyy><izz>1e-5</izz><ixy>0</ixy><ixz>0</ixz><iyz>0</iyz></inertia></inertial>
      <visual name="v"><geometry><cylinder><radius>0.02</radius><length>0.03</length></cylinder></geometry>
        <material><ambient>0.9 0.1 0.1 1</ambient><diffuse>0.9 0.1 0.1 1</diffuse></material></visual>
      <sensor name="front_lidar" type="gpu_lidar">
        <always_on>1</always_on>
        <visualize>true</visualize>
        <update_rate>10</update_rate>
        <topic>front_scan</topic>
        <ignition_frame_id>front_laser</ignition_frame_id>
        <ray>
          <scan><horizontal><samples>181</samples><resolution>1</resolution>
            <min_angle>-1.5708</min_angle><max_angle>1.5708</max_angle></horizontal></scan>
          <range><min>0.05</min><max>3.0</max><resolution>0.01</resolution></range>
        </ray>
      </sensor>
    </link>
    <joint name="front_laser_joint" type="fixed"><parent>base_link</parent><child>front_laser</child></joint>
"""

PARAMS = {
    'world': 'dojo_box',
    'name': 'burger',
    'x': 0.0, 'y': 0.0, 'yaw': 0.0,
    'wheel_separation': 0.160,
    'wheel_radius': 0.033,
    'left_joint': 'wheel_left_joint',
    'right_joint': 'wheel_right_joint',
    'cmd_topic': '/cmd_vel',
    'odom_topic': '/odom',
    'tf_topic': '/tf',
    'imu_topic': '/imu',
    'scan_topic': '/scan',
    'scan_frame_id': 'base_scan',
    'scan_rate': 5,
    'scan_range_max': 3.5,
    'front_laser': False,
}


class Spawner(Node):

    def __init__(self):
        super().__init__('dojo_spawner')
        for k, v in PARAMS.items():
            self.declare_parameter(k, v)

    def p(self, k):
        return self.get_parameter(k).value

    def sdf(self):
        tpl_path = os.path.join(get_package_share_directory('dojo_sim'), 'models',
                                'burger.sdf.template')
        with open(tpl_path) as f:
            tpl = string.Template(f.read())
        frame = self.p('scan_frame_id')
        return tpl.substitute(
            name=self.p('name'),
            wheel_separation=self.p('wheel_separation'),
            wheel_radius=self.p('wheel_radius'),
            left_joint=self.p('left_joint'),
            right_joint=self.p('right_joint'),
            left_link='wheel_left_link',
            right_link='wheel_right_link',
            cmd_topic=self.p('cmd_topic'),
            odom_topic=self.p('odom_topic'),
            tf_topic=self.p('tf_topic'),
            imu_topic=self.p('imu_topic'),
            scan_topic=self.p('scan_topic'),
            scan_frame_xml=f'<ignition_frame_id>{frame}</ignition_frame_id>' if frame else '',
            scan_rate=self.p('scan_rate'),
            scan_range_max=self.p('scan_range_max'),
            extra_links=FRONT_LASER if self.p('front_laser') else '',
        )


def main(args=None):
    rclpy.init(args=args)
    node = Spawner()
    sdf = node.sdf()
    fd, path = tempfile.mkstemp(prefix='dojo_robot_', suffix='.sdf')
    with os.fdopen(fd, 'w') as f:
        f.write(sdf)
    cmd = ['ros2', 'run', 'ros_gz_sim', 'create', '-world', node.p('world'), '-file', path,
           '-name', node.p('name'), '-x', str(node.p('x')), '-y', str(node.p('y')),
           '-z', '0.01', '-Y', str(node.p('yaw'))]
    node.get_logger().info(f"Spawning '{node.p('name')}' in world '{node.p('world')}' "
                           f"at ({node.p('x')}, {node.p('y')}, yaw {node.p('yaw')})")
    rc = subprocess.call(cmd)
    if rc == 0:
        node.get_logger().info('Robot spawned')
    else:
        node.get_logger().error(f'Spawning failed (exit code {rc})')
    node.destroy_node()
    rclpy.try_shutdown()
    sys.exit(rc)


if __name__ == '__main__':
    main()
