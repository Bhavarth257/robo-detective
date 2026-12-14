"""Start a dojo simulation: Gazebo Fortress world + TurtleBot3 Burger + ROS bridge.

  ros2 launch dojo_sim sim.launch.py world:=dojo_rooms gui:=true rviz:=true

Arguments
  world          world name in dojo_sim/worlds (or a full path to an .sdf)
  x, y, yaw      spawn pose (world frame)
  robot_config   YAML with the robot hardware settings (dojo_spawner params)
  bridge_config  YAML for ros_gz_bridge
  urdf           URDF/xacro for robot_state_publisher (default: TurtleBot3 burger)
  gui            start the Gazebo window
  rviz           start RViz
  rviz_config    RViz config file
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch.substitutions import Command

SHARE = get_package_share_directory('dojo_sim')
TB3_MODELS = os.path.join(get_package_share_directory('turtlebot3_gazebo'), 'models')
TB3_URDF = os.path.join(get_package_share_directory('turtlebot3_description'), 'urdf',
                        'turtlebot3_burger.urdf')

# A terminal inside the VS Code *snap* leaks snap library paths that make RViz crash
# ("symbol lookup error ... libpthread"). Give GUI programs a clean environment.
SNAP_VARS = ['GTK_PATH', 'GTK_EXE_PREFIX', 'GIO_MODULE_DIR', 'GSETTINGS_SCHEMA_DIR',
             'GDK_PIXBUF_MODULE_FILE', 'GDK_PIXBUF_MODULEDIR', 'GTK_IM_MODULE_FILE', 'LOCPATH']


def clean_gui_env():
    env = dict(os.environ)
    if 'SNAP' not in env:
        return None
    for k in SNAP_VARS:
        env.pop(k, None)
    for k in ('XDG_DATA_DIRS', 'XDG_CONFIG_DIRS'):
        orig = env.get(k + '_VSCODE_SNAP_ORIG')
        if orig:
            env[k] = orig
    return env


def truthy(s):
    return str(s).lower() in ('1', 'true', 'yes', 'on')


def setup(context):
    lc = lambda n: LaunchConfiguration(n).perform(context)  # noqa: E731
    world = lc('world')
    world_path = world if world.endswith('.sdf') else os.path.join(SHARE, 'worlds', world + '.sdf')
    world_name = os.path.splitext(os.path.basename(world_path))[0]
    urdf = lc('urdf') or TB3_URDF

    actions = [
        ExecuteProcess(cmd=['ign', 'gazebo', '-s', '-r', '-v', '1', world_path],
                       name='gz_server', output='screen'),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='ros_gz_bridge',
             output='screen', parameters=[{'config_file': lc('bridge_config')}]),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             output='screen',
             parameters=[{'use_sim_time': True,
                          'robot_description': ParameterValue(
                              Command(['xacro ', urdf, ' namespace:=']), value_type=str)}]),
        Node(package='dojo_sim', executable='spawn_robot', name='dojo_spawner', output='screen',
             parameters=[lc('robot_config'),
                         {'world': world_name, 'x': float(lc('x')), 'y': float(lc('y')),
                          'yaw': float(lc('yaw'))}]),
    ]
    if truthy(lc('gui')):
        actions.append(ExecuteProcess(cmd=['ign', 'gazebo', '-g', '-v', '1'],
                                      name='gz_gui', output='log'))
    if truthy(lc('rviz')):
        actions.append(Node(package='rviz2', executable='rviz2', name='rviz2', output='log',
                            arguments=['-d', lc('rviz_config')],
                            parameters=[{'use_sim_time': True}], env=clean_gui_env()))
    return actions


def generate_launch_description():
    res_path = os.environ.get('IGN_GAZEBO_RESOURCE_PATH', '')
    return LaunchDescription([
        SetEnvironmentVariable('IGN_GAZEBO_RESOURCE_PATH',
                               ':'.join(p for p in [res_path, TB3_MODELS] if p)),
        DeclareLaunchArgument('world', default_value='dojo_box'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
        DeclareLaunchArgument('robot_config', default_value=os.path.join(SHARE, 'config', 'robot.yaml')),
        DeclareLaunchArgument('bridge_config', default_value=os.path.join(SHARE, 'config', 'bridge.yaml')),
        DeclareLaunchArgument('urdf', default_value=''),
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('rviz_config', default_value=os.path.join(SHARE, 'rviz', 'robot.rviz')),
        OpaqueFunction(function=setup),
    ])
