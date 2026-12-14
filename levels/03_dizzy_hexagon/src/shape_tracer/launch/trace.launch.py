from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node', name='sim', output='screen'),
        Node(package='shape_tracer', executable='polygon_tracer', output='screen',
             parameters=[{'sides': 6, 'radius': 3.0}]),
    ])
