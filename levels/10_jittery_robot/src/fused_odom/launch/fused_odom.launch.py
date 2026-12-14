import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

PKG = get_package_share_directory('fused_odom')
SIM = get_package_share_directory('dojo_sim')


def generate_launch_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(SIM, 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': 'dojo_box',
            'bridge_config': os.path.join(PKG, 'config', 'bridge.yaml'),
            'robot_config': os.path.join(PKG, 'config', 'robot.yaml'),
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
        }.items())
    ekf = Node(package='robot_localization', executable='ekf_node', name='ekf_filter_node',
               output='screen', parameters=[os.path.join(PKG, 'config', 'ekf.yaml')])
    driver = Node(package='dojo_sim', executable='route_driver', name='virtual_driver',
                  output='screen',
                  parameters=[{'use_sim_time': True, 'loop': True, 'speed': 0.2,
                               'route': [2.6, 0.0, 2.6, 0.5, 0.0, 0.5, 0.0, 0.0]}])
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        sim, ekf, driver,
    ])
