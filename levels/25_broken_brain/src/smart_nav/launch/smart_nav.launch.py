import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from nav2_common.launch import RewrittenYaml

PKG = get_package_share_directory('smart_nav')
SIM = get_package_share_directory('dojo_sim')
NAV2 = get_package_share_directory('nav2_bringup')


def generate_launch_description():
    # Use OUR behavior tree instead of Nav2's default one
    bt_xml = os.path.join(PKG, 'behavior_tree', 'navigate_to_pose.xml')
    params = RewrittenYaml(source_file=os.path.join(PKG, 'config', 'nav2.yaml'),
                           param_rewrites={'default_nav_to_pose_bt_xml': bt_xml},
                           convert_types=True)

    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(SIM, 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': 'dojo_rooms',
            'rviz_config': os.path.join(NAV2, 'rviz', 'nav2_default_view.rviz'),
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
        }.items())

    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(NAV2, 'launch', 'bringup_launch.py')),
        launch_arguments={
            'map': os.path.join(PKG, 'maps', 'house.yaml'),
            'params_file': params,
            'use_sim_time': 'True',
            'autostart': 'True',
            'use_composition': 'False',
        }.items())

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        sim, nav2,
    ])
