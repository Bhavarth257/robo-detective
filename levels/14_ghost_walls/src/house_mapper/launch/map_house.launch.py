import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

PKG = get_package_share_directory('house_mapper')
SIM = get_package_share_directory('dojo_sim')

def generate_launch_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(SIM, 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': 'dojo_rooms',
            'robot_config': os.path.join(PKG, 'config', 'robot.yaml'),
            'rviz_config': os.path.join(SIM, 'rviz', 'slam.rviz'),
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
        }.items())

    slam = Node(package='slam_toolbox', executable='async_slam_toolbox_node', name='slam_toolbox',
                output='screen', parameters=[os.path.join(PKG, 'config', 'slam.yaml')])

    # Virtual human driver: drives the mapping route (it steers by watching the real robot)
    driver = Node(package='dojo_sim', executable='route_driver', name='virtual_driver',
                  output='screen',
                  parameters=[{'use_sim_time': True, 'speed': 0.22, 'start_delay': 6.0,
                               'route': [0.5, -1.0, 3.8, -1.0, 5.5, -1.0, 5.5, 2.0, 5.5, 3.0, 3.8, 3.0, 1.0, 3.0, 0.5, 2.0, 0.5, 0.0]}])

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        sim, slam, driver,
    ])
