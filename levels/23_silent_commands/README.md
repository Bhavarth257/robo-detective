# Level 23: Silent Commands
**New tools:** `rqt_graph` on Nav2, `ros2 topic info -v`, remapping in launch files
**Bugs:** 1
**World:** the house

## The story
The team writes their own Nav2 launch file to tune each server separately
(`launch/custom_nav.launch.py`). Everything starts and is active, a path is planned...
and the **robot never moves**. After a while Nav2 gives up: "Failed to make progress".

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/23_silent_commands
colcon build --symlink-install
source install/setup.bash
ros2 launch custom_nav custom_nav.launch.py
```
In RViz, click **Nav2 Goal** (top toolbar) and drag in the map to send the robot somewhere,
for example the top-right room. The grader sends a goal to the top-right (NE) room.
Grade your fix: `cd ~/robo-detective && ./game.sh check 23`

## Investigation checklist
- [ ] Follow the velocity commands from start to finish:
      controller_server → ? → velocity_smoother → ? → robot (`/cmd_vel`)
- [ ] `ros2 node info /controller_server` and `ros2 node info /velocity_smoother`:
      which topics does each publish and subscribe to?
- [ ] `ros2 topic info /cmd_vel -v`: who publishes? (The bridge subscribes and passes it on to Gazebo.)
- [ ] `ros2 topic list | grep cmd_vel`, `ros2 topic hz /cmd_vel_smoothed`
- [ ] Compare the remappings with Nav2's own `navigation_launch.py`:
      `$(ros2 pkg prefix nav2_bringup)/share/nav2_bringup/launch/navigation_launch.py`

## Done when
The robot drives to the goal.
