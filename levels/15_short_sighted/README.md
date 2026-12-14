# Level 15: The Short-Sighted Mapper
**New tools:** reading SLAM parameters, the RViz Map display, `ros2 topic echo /map --field info`
**Bugs:** 2
**World:** a big warehouse with shelf rows

## The story
The robot drives through the aisles of a warehouse. The lidar sees the shelves 2 m away
(look at the red laser points in RViz), but the map stays **almost empty**, and the little
that does appear is made of **huge blocky squares**.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/15_short_sighted
colcon build --symlink-install
source install/setup.bash
ros2 launch warehouse_mapper map_warehouse.launch.py
```
Grade your fix: `cd ~/robo-detective && ./game.sh check 15`

## Investigation checklist
- [ ] The laser clearly sees the shelves (red points). So why aren't they put on the map?
- [ ] Measure: in RViz use the **Measure** tool from the robot to a shelf. How far is it?
- [ ] `ros2 param get /slam_toolbox max_laser_range`: what does slam_toolbox do with points further away?
- [ ] How big is one map cell? `ros2 topic echo /map --field info --once --qos-durability transient_local`
- [ ] The robot is 18 cm wide and the aisles are about 1.6 m. Can a map with that cell size be used for navigation?
- [ ] Read the comments in `config/slam.yaml`. Are the "reasons" good ones?

## Done when
The shelves and walls of the warehouse appear on a detailed (5 cm) map.
