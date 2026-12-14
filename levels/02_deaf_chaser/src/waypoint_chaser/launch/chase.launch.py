import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    route = os.path.join(get_package_share_directory('waypoint_chaser'), 'config', 'route.yaml')
    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node', name='sim', output='screen'),
        Node(package='waypoint_chaser', executable='waypoint_server', output='screen',
             parameters=[route]),
        Node(package='waypoint_chaser', executable='chaser', output='screen'),
    ])
