# Level 07: The Deaf Robot
**New tools:** `ign topic` (the Gazebo-side topic CLI), `ros2 topic info -v`, the bridge config
**Bugs:** 2 (fix one and the robot still won't move; then find the second)

## The story
In the new Gazebo, the robot lives **inside Gazebo**, and ROS 2 talks to it through a
translator called the **bridge** (`ros_gz_bridge`). Every topic that crosses over has to
be listed in the bridge config, along with which way it flows:

```
   ROS 2 world                     bridge                     Gazebo world
 virtual_driver ──/cmd_vel──▶ [ROS_TO_GZ] ──/cmd_vel──▶ robot's wheels (DiffDrive)
 RViz, Nav2...  ◀──/scan──── [GZ_TO_ROS] ◀──/scan───── lidar sensor
```

A virtual driver is trying to patrol a rectangle in the room. The robot **doesn't move at all.**

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/07_deaf_robot
colcon build --symlink-install
source install/setup.bash
ros2 launch patrol_bot patrol.launch.py
```
A **Gazebo** window (the 3D world) and an **RViz** window (what ROS sees) open.
Use a second terminal for investigating, sourcing `core_ws/install/setup.bash` there too.
Grade your fix: `cd ~/robo-detective && ./game.sh check 07`

## Investigation checklist
- [ ] `ros2 topic info /cmd_vel --verbose`: who **publishes** /cmd_vel and who **subscribes**?
      Is the bridge on the side you'd expect?
- [ ] Read the bridge lines in the launch output: `Creating ... Bridge: [A] -> [B]`. Which way does each arrow point?
- [ ] Open the bridge config: `src/patrol_bot/config/bridge.yaml`. Compare the `/cmd_vel` entry with `/scan`.
- [ ] Look at the Gazebo side: `ign topic -l` lists every Gazebo topic.
- [ ] `ign topic -e -t /cmd_vel` prints what reaches the robot's wheels topic (Ctrl+C to stop).
      `ign topic -i -t /cmd_vel` shows who listens on it.
- [ ] Where does the robot's wheel plugin actually listen? `ign topic -l | grep cmd_vel`

## Done when
The robot drives a rectangle around the room, forever.
