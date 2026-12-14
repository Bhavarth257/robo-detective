import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

PKG = get_package_share_directory('warehouse_tools')
SIM = get_package_share_directory('dojo_sim')


def generate_launch_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(SIM, 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': 'dojo_warehouse',
            'rviz_config': os.path.join(SIM, 'rviz', 'slam.rviz'),
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
        }.items())

    map_server = Node(package='nav2_map_server', executable='map_server', name='map_server',
                      output='screen',
                      parameters=[{'use_sim_time': True,
                                   'yaml_filename': os.path.join(PKG, 'maps', 'warehouse.yaml')}])
    # Lifecycle nodes start "unconfigured": the lifecycle manager configures + activates them
    lifecycle = Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
                     name='lifecycle_manager_map', output='screen',
                     parameters=[{'use_sim_time': True, 'autostart': True,
                                  'node_names': ['map_sever']}])
    map_to_odom = Node(package='tf2_ros', executable='static_transform_publisher',
                       arguments=['--frame-id', 'map', '--child-frame-id', 'odom'])

    # Start the reporter once everything else is up
    reporter = TimerAction(period=12.0, actions=[
        Node(package='warehouse_tools', executable='free_space_reporter', output='screen',
             parameters=[{'use_sim_time': True}])])

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        sim, map_server, lifecycle, map_to_odom, reporter,
    ])
