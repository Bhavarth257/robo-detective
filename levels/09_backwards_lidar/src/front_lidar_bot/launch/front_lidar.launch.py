import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

PKG = get_package_share_directory('front_lidar_bot')
SIM = get_package_share_directory('dojo_sim')


def generate_launch_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(SIM, 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': 'dojo_box',
            'robot_config': os.path.join(PKG, 'config', 'robot.yaml'),
            'urdf': os.path.join(PKG, 'urdf', 'front_lidar_bot.urdf.xacro'),
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
        }.items())
    # This demo uses ONLY the new front lidar for obstacle detection
    stopper = Node(package='front_lidar_bot', executable='wall_stopper', output='screen',
                   parameters=[{'use_sim_time': True, 'scan_topic': '/front_scan',
                                'stop_distance': 0.5, 'speed': 0.15}])
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        sim,
        stopper,
    ])
