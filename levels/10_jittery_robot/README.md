# Level 10: The Jittery Robot
**New tools:** `ros2 topic info /tf -v`, `ros2 topic echo /tf`, `tf2_monitor`, robot_localization (EKF)
**Bugs:** 1

## The story
Wheel odometry on this robot isn't calibrated: it under-reports turns. So the team added
an **EKF** (`robot_localization`) that combines wheel speed with the IMU's turn rate, giving
a better estimate. The EKF publishes `/odometry/filtered` and the `odom -> base_footprint`
transform.

Since then, the robot in RViz **flickers and jumps** between two positions, and the
jumps get bigger the longer it drives. Gazebo shows the real robot driving smoothly.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/10_jittery_robot
colcon build --symlink-install
source install/setup.bash
ros2 launch fused_odom fused_odom.launch.py
```
A **Gazebo** window (the 3D world) and an **RViz** window (what ROS sees) open.
Use a second terminal for investigating, sourcing `core_ws/install/setup.bash` there too.
Grade your fix: `cd ~/robo-detective && ./game.sh check 10`

## Investigation checklist
- [ ] Watch RViz for a minute. Does the jumping get worse over time? Why might that be?
- [ ] `ros2 topic info /tf --verbose`: list every node that publishes on /tf.
- [ ] `ros2 run tf2_ros tf2_monitor odom base_footprint`: what is the publishing rate?
      Compare with the EKF's `frequency` in `config/ekf.yaml`.
- [ ] `ros2 topic echo /tf | grep -A12 base_footprint`: do you see two different sets of numbers?
- [ ] Rule of TF: **each transform must have exactly ONE publisher.** Who are the two here?
- [ ] Decide which one *should* own `odom -> base_footprint`, and turn the other off.

## Done when
Exactly one source publishes `odom -> base_footprint`, the robot moves smoothly in RViz,
and the EKF is still running.
