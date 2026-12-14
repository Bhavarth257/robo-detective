# Level 08: The Nameless Laser
**New tools:** RViz error messages, `ros2 topic echo --field header`, `ros2 run tf2_tools view_frames`, `tf2_echo`
**Bugs:** 1

## The story
`wall_stopper` drives the robot forward and stops it **0.5 m before the wall**. To do that it
uses TF to work out where each laser point is relative to the robot's body
(`base_link`). It's a safe node: if it can't place the laser points, it won't move.

The robot just sits there. In RViz the laser scan is missing too.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/08_nameless_laser
colcon build --symlink-install
source install/setup.bash
ros2 launch wall_guard wall_guard.launch.py
```
A **Gazebo** window (the 3D world) and an **RViz** window (what ROS sees) open.
Use a second terminal for investigating, sourcing `core_ws/install/setup.bash` there too.
Grade your fix: `cd ~/robo-detective && ./game.sh check 08`

## Investigation checklist
- [ ] Read the `wall_stopper` warning in the launch output, word by word.
- [ ] In RViz, click the **LaserScan (/scan)** display. What does its *Status* say?
- [ ] What frame does the laser claim to be in? `ros2 topic echo /scan --field header --once`
- [ ] Which frames does TF actually know? `ros2 run tf2_tools view_frames` (opens `frames_*.pdf`)
- [ ] Do the scan's `frame_id` and the URDF's lidar frame match? Who decides the scan's frame_id?
- [ ] Look at `src/wall_guard/config/robot.yaml`. Read the comments carefully: is that claim true?

## Done when
The robot drives forward and stops about half a metre before the wall, without touching it.
