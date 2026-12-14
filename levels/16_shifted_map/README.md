# Level 16: The Shifted Map
**New tools:** map YAML files, `map_server`, echoing a latched topic (`--qos-durability transient_local`)
**Bugs:** 3 (all in one small file)
**World:** the office loop

## The story
Last week we mapped the office and saved the map (`maps/office_map.yaml` + `office_map.pgm`).
Now we load it with `map_server`. The robot starts exactly at the map origin, so the red
laser points **should land exactly on the black walls** of the map.

They don't. The map looks the wrong size, sits in the wrong place, and its colours look odd.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/16_shifted_map
colcon build --symlink-install
source install/setup.bash
ros2 launch office_map_check office_map.launch.py
```
Grade your fix: `cd ~/robo-detective && ./game.sh check 16`

## Investigation checklist
- [ ] In RViz: do the laser points line up with the map walls anywhere?
- [ ] `ros2 topic echo /map --field info --once --qos-durability transient_local`
      What are the resolution and origin? (Plain `ros2 topic echo /map` may print nothing. Why? Level 17 explains.)
- [ ] Open `maps/office_map.yaml`. Every line matters:
      - `resolution`: how many metres one pixel of the image represents
      - `origin`: where the bottom-left pixel of the image sits in the world
      - `negate`: whether black means occupied (0) or free (1)
- [ ] The image is 180 x 130 pixels and the office is 8 m x 5.5 m (plus a 0.5 m border).
      What resolution makes that fit?
- [ ] The office's bottom-left wall corner is at (-1.0, -1.0). The image has 0.5 m of border around the building.

## Done when
Laser points sit exactly on the map's walls, all the way around the loop.
