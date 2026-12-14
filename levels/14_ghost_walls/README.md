# Level 14: Ghost Walls
**New tools:** comparing `/odom` with reality, `ros2 topic echo --field`, thinking about sensors
**Bugs:** 1 (one number, big consequences)
**World:** the house (4 rooms)

## The story
The house gets mapped while the virtual driver visits every room. Straight corridors look OK,
but after every turn the walls **smear, double, and twist**. The map looks drunk.
In RViz the robot's arrow (odometry) slowly points the wrong way compared with the laser.

Gazebo (the "real world") publishes the true robot pose on `/dojo/ground_truth`.
(A real robot doesn't have that, but in simulation it's a perfect reference.)

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/14_ghost_walls
colcon build --symlink-install
source install/setup.bash
ros2 launch house_mapper map_house.launch.py
```
Grade your fix: `cd ~/robo-detective && ./game.sh check 14`

## Investigation checklist
- [ ] Is the problem worse when driving **straight** or when **turning**?
- [ ] Compare the robot's belief with reality while it turns:
      `ros2 topic echo /odom --field pose.pose.orientation` vs
      `ros2 topic echo /dojo/ground_truth --field pose.pose.orientation`
- [ ] Simple experiment: stop the launch, start just the simulator
      (`ros2 launch dojo_sim sim.launch.py world:=dojo_rooms robot_config:=<this level's robot.yaml>`)
      and spin the robot exactly one turn: `ros2 topic pub -t 60 -r 10 /cmd_vel geometry_msgs/msg/Twist "{angular: {z: 0.5}}"`
      How far does `/odom` think it turned?
- [ ] Wheel odometry computes turning from the wheel speeds and ONE robot measurement. Which one?
- [ ] Read `config/robot.yaml` and its comment. Look up the real TurtleBot3 **Burger** specs.

## Done when
Odometry stays close to reality and the map has clean, single walls.
