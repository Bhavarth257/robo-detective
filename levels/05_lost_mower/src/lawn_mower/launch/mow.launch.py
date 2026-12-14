from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node', name='sim', output='screen'),
        # Run the mower inside turtle1's namespace and wire it to turtle1's topics.
        Node(package='lawn_mower', executable='mower', name='mower', namespace='turtle1',
             output='screen',
             remappings=[('cmd_vel', 'turtle1/cmd_vel'),
                         ('pose', 'turtle1/pose')]),
    ])
