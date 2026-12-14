# Level 12: The Robot With No Wheels
**New tools:** RViz RobotModel status, `ros2 topic echo /joint_states`, URDF joint names, `view_frames`
**Bugs:** 1

## The story
A new motor controller arrived, and the robot config was updated for it. The robot drives fine
in Gazebo. But in RViz the **wheels are missing** (or drawn in the wrong place), and the
RobotModel display shows errors.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/12_no_wheels
colcon build --symlink-install
source install/setup.bash
ros2 launch wheelie wheelie.launch.py
```
A **Gazebo** window (the 3D world) and an **RViz** window (what ROS sees) open.
Use a second terminal for investigating, sourcing `core_ws/install/setup.bash` there too.
Grade your fix: `cd ~/robo-detective && ./game.sh check 12`

## Investigation checklist
- [ ] In RViz, expand **RobotModel → Links**. Which links have an error, and what does it say?
- [ ] `ros2 run tf2_tools view_frames`: are the wheel frames in the tree?
- [ ] Who should publish the wheel transforms? (Hint: wheels spin, so they need **joint angles**.)
- [ ] `ros2 topic echo /joint_states --once`: which joint names arrive?
- [ ] Which joint names does the URDF use?
      `ros2 param get /robot_state_publisher robot_description | grep "joint name"`
- [ ] `robot_state_publisher` silently ignores joints it doesn't know.

## Done when
The wheels appear in RViz (and spin as the robot drives) and are in the TF tree.
