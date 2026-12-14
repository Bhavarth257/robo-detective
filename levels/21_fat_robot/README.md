# Level 21: The Fat Robot
**New tools:** costmaps in RViz, `robot_radius` / footprint, inflation, "Failed to create plan"
**Bugs:** 2 (one copy-paste mistake, two numbers)
**World:** the house. Doors are about 85 cm wide; the Burger is about 18 cm wide (radius about 0.11 m).

## The story
Goals in the robot's own room work. Goals in **any other room fail** with planner errors.
The doors are wide open.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/21_fat_robot
colcon build --symlink-install
source install/setup.bash
ros2 launch door_nav door_nav.launch.py
```
In RViz, click **Nav2 Goal** (top toolbar) and drag in the map to send the robot somewhere,
for example the top-right room. The grader sends a goal to the top-right (NE) room.
Grade your fix: `cd ~/robo-detective && ./game.sh check 21`

## Investigation checklist
- [ ] In RViz, show the **Global Costmap**. What do the doorways look like?
- [ ] Read the planner's error message in the log.
- [ ] `ros2 param get /global_costmap/global_costmap robot_radius` (and the local costmap's)
- [ ] Read the costmap ERROR lines at startup: they compare two of these numbers.
- [ ] `inflation_radius`: how far the "keep away" cost spreads from walls. Is that sensible for an 18 cm robot?
- [ ] How wide does the robot think it is, compared with how wide the door is?
- [ ] Try changing it live (`ros2 param set ...`). Does the costmap change in RViz?

## Done when
The robot drives through the doors to the far room.
