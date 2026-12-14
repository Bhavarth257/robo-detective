import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

PKG = get_package_share_directory('office_map_check')
SIM = get_package_share_directory('dojo_sim')


def generate_launch_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(SIM, 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': 'dojo_office',
            'rviz_config': os.path.join(SIM, 'rviz', 'slam.rviz'),
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
        }.items())

    # The map we saved last week with slam_toolbox's map saver
    map_server = Node(package='nav2_map_server', executable='map_server', name='map_server',
                      output='screen',
                      parameters=[{'use_sim_time': True,
                                   'yaml_filename': os.path.join(PKG, 'maps', 'office_map.yaml')}])
    lifecycle = Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
                     name='lifecycle_manager_map', output='screen',
                     parameters=[{'use_sim_time': True, 'autostart': True,
                                  'node_names': ['map_server']}])

    # The robot starts exactly at the map origin pose, so map == odom at startup
    map_to_odom = Node(package='tf2_ros', executable='static_transform_publisher',
                       arguments=['--frame-id', 'map', '--child-frame-id', 'odom'])

    driver = Node(package='dojo_sim', executable='route_driver', name='virtual_driver',
                  output='screen',
                  parameters=[{'use_sim_time': True, 'loop': True, 'speed': 0.22,
                               'route': [6.0, 0.0, 6.0, 3.5, 0.0, 3.5, 0.0, 0.0]}])

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        sim, map_server, lifecycle, map_to_odom, driver,
    ])
