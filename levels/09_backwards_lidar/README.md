# Level 09: The Backwards Lidar
**New tools:** running `xacro` by hand, `check_urdf`, `tf2_echo`, comparing RViz with Gazebo
**Bugs:** 2 (the first stops everything from starting)

## The story
The team bolted a small **red front lidar** onto the TurtleBot3 (look for it in Gazebo:
it's on the front of the robot, facing forward). They described it in their own robot
file: `urdf/front_lidar_bot.urdf.xacro`. `wall_stopper` uses **only** this front lidar
(`/front_scan`) to stop before the wall.

Right now the launch doesn't even start. Once it does, the robot **drives straight into the wall.**

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/09_backwards_lidar
colcon build --symlink-install
source install/setup.bash
ros2 launch front_lidar_bot front_lidar.launch.py
```
A **Gazebo** window (the 3D world) and an **RViz** window (what ROS sees) open.
Use a second terminal for investigating, sourcing `core_ws/install/setup.bash` there too.
Grade your fix: `cd ~/robo-detective && ./game.sh check 09`

## Investigation checklist
- [ ] Read the launch error from the bottom up. Which tool failed, and which name couldn't it find?
- [ ] Run the robot file through xacro yourself; it gives a much clearer error:
      `xacro src/front_lidar_bot/urdf/front_lidar_bot.urdf.xacro > /tmp/robot.urdf`
- [ ] When xacro succeeds: `check_urdf /tmp/robot.urdf` prints the link tree.
- [ ] Robot crashing? In RViz, set the fixed frame to `base_link` and watch the yellow
      `/front_scan` points as the robot approaches the wall. Are they in front of the robot?
- [ ] `ros2 run tf2_ros tf2_echo base_link front_laser`: read the rotation (RPY in degrees).
- [ ] Compare with reality: in Gazebo, which way does the red sensor face?

## Done when
The robot stops about half a metre before the wall, using the front lidar.
