"""Our own Nav2 bringup.

Localization comes from nav2_bringup (map_server + AMCL). The navigation servers are
started here by hand so we can tune each node separately (adapted from nav2_bringup's
navigation_launch.py).
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

PKG = get_package_share_directory('custom_nav')
SIM = get_package_share_directory('dojo_sim')
NAV2 = get_package_share_directory('nav2_bringup')


def generate_launch_description():
    params = os.path.join(PKG, 'config', 'nav2.yaml')
    common = [params, {'use_sim_time': True}]

    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(SIM, 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': 'dojo_rooms',
            'rviz_config': os.path.join(NAV2, 'rviz', 'nav2_default_view.rviz'),
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
        }.items())

    localization = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(NAV2, 'launch', 'localization_launch.py')),
        launch_arguments={
            'map': os.path.join(PKG, 'maps', 'house.yaml'),
            'params_file': params,
            'use_sim_time': 'True',
            'autostart': 'True',
            'use_composition': 'False',
        }.items())

    lifecycle_nodes = ['controller_server', 'smoother_server', 'planner_server',
                       'behavior_server', 'bt_navigator', 'waypoint_follower',
                       'velocity_smoother']

    navigation = [
        # The controller's raw output goes to /cmd_vel_nav; the velocity smoother
        # takes that, limits acceleration, and drives the robot.
        Node(package='nav2_controller', executable='controller_server', output='screen',
             parameters=common, remappings=[('cmd_vel', 'cmd_vel_nav')]),
        Node(package='nav2_smoother', executable='smoother_server', name='smoother_server',
             output='screen', parameters=common),
        Node(package='nav2_planner', executable='planner_server', name='planner_server',
             output='screen', parameters=common),
        Node(package='nav2_behaviors', executable='behavior_server', name='behavior_server',
             output='screen', parameters=common),
        Node(package='nav2_bt_navigator', executable='bt_navigator', name='bt_navigator',
             output='screen', parameters=common),
        Node(package='nav2_waypoint_follower', executable='waypoint_follower',
             name='waypoint_follower', output='screen', parameters=common),
        Node(package='nav2_velocity_smoother', executable='velocity_smoother',
             name='velocity_smoother', output='screen', parameters=common,
             remappings=[('cmd_vel', 'cmd_vel_nav')]),
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_navigation', output='screen',
             parameters=[{'use_sim_time': True, 'autostart': True,
                          'node_names': lifecycle_nodes}]),
    ]

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        sim, localization, *navigation,
    ])
