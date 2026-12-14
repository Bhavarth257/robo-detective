import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    cfg = os.path.join(get_package_share_directory('spiral_art'), 'config', 'spiral.yaml')
    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node', name='sim', output='screen'),
        Node(package='spiral_art', executable='spiral_driver', name='spiral_artist',
             output='screen', parameters=[cfg]),
    ])
