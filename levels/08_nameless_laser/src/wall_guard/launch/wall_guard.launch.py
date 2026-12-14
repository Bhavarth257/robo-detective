import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

PKG = get_package_share_directory('wall_guard')
SIM = get_package_share_directory('dojo_sim')


def generate_launch_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(SIM, 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': 'dojo_box',
            'robot_config': os.path.join(PKG, 'config', 'robot.yaml'),
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
        }.items())
    stopper = Node(package='wall_guard', executable='wall_stopper', output='screen',
                   parameters=[{'use_sim_time': True, 'scan_topic': '/scan',
                                'stop_distance': 0.5, 'speed': 0.15}])
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        sim,
        stopper,
    ])
