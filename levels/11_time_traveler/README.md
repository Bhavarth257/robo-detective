# Level 11: The Time Traveler
**New tools:** `/clock`, `use_sim_time`, `ros2 param get <node> use_sim_time`, reading TF time errors
**Bugs:** 1

## The story
`tf_square_driver` drives a square. Every 0.1 s it asks TF *"where is the robot right now?"*
and steers towards the next corner.

The robot doesn't move. The node spams a warning about **extrapolation into the future**.

Background: Gazebo has its own clock, which starts at 0 when the simulation starts and is
published on `/clock`. Your computer's clock says something like 1,700,000,000 seconds
(seconds since 1970).

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/11_time_traveler
colcon build --symlink-install
source install/setup.bash
ros2 launch tf_square tf_square.launch.py
```
A **Gazebo** window (the 3D world) and an **RViz** window (what ROS sees) open.
Use a second terminal for investigating, sourcing `core_ws/install/setup.bash` there too.
Grade your fix: `cd ~/robo-detective && ./game.sh check 11`

## Investigation checklist
- [ ] Read the warning carefully: what time did the node ask for, and what is the latest data TF has?
      How far apart are those two numbers?
- [ ] `ros2 topic echo /clock --once`: what time is it in the simulation?
- [ ] For every node: `ros2 param get <node> use_sim_time`
      (`ros2 node list` to find them, e.g. `/robot_state_publisher`, `/tf_square_driver`)
- [ ] Which node is living in a different time from everyone else?
- [ ] Where are the other nodes given `use_sim_time`? (look at `dojo_sim`'s launch, then at this level's launch file)

## Done when
The robot drives its square in a loop.
