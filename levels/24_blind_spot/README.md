# Level 24: The Blind Spot
**New tools:** local/global costmap layers, observation sources, `marking` / `clearing`
**Bugs:** 1 (in two places)
**World:** the house, plus a **box that is not on the map** (orange, in the bottom-right room)

## The story
Someone left a box in the bottom-right room. The lidar sees it (red points in RViz), but
Nav2 plans straight through it and the robot **drives into it**.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/24_blind_spot
colcon build --symlink-install
source install/setup.bash
ros2 launch obstacle_nav obstacle_nav.launch.py
```
In RViz, click **Nav2 Goal** (top toolbar) and drag in the map to send the robot somewhere,
for example the top-right room. The grader sends a goal to the top-right (NE) room.
Grade your fix: `cd ~/robo-detective && ./game.sh check 24`
Send the robot to the bottom-right room, behind the box: around (6.8, -0.9).

## Investigation checklist
- [ ] In RViz, show the **Local Costmap** and the **Global Costmap**. Does the box appear in either?
- [ ] The laser data reaches Nav2: `ros2 topic info /scan -v` lists the costmaps as subscribers.
      So the data arrives but isn't used. Why?
- [ ] Find the obstacle layers in `config/nav2.yaml` (`voxel_layer`, `obstacle_layer`) and their
      `observation_sources`. What does each setting under `scan:` mean?
- [ ] `marking` = add obstacles from this sensor. `clearing` = remove obstacles by ray-tracing free space.

## Done when
The box shows up in the costmaps and the robot drives around it to the goal.
