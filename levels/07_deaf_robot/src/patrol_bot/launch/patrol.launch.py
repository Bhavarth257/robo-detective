import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

PKG = get_package_share_directory('patrol_bot')
SIM = get_package_share_directory('dojo_sim')


def generate_launch_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(SIM, 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': 'dojo_box',
            'bridge_config': os.path.join(PKG, 'config', 'bridge.yaml'),
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
        }.items())

    # The "virtual driver" plays the human with the joystick: it publishes /cmd_vel
    patrol = Node(package='dojo_sim', executable='route_driver', name='virtual_driver',
                  output='screen',
                  parameters=[{'use_sim_time': True,
                               'route': [2.6, 0.0, 2.6, 0.5, 0.0, 0.5, 0.0, 0.0],
                               'loop': True, 'speed': 0.2, 'start_delay': 3.0}])

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        sim,
        patrol,
    ])
