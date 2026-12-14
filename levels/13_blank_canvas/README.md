# Level 13: Blank Canvas
**New tools:** slam_toolbox, `ros2 node info`, `ros2 param get`, RViz Map display
**Bugs:** 2
**World:** the office loop (a corridor around a central block)

## The story
SLAM (Simultaneous Localization And Mapping) builds a map while the robot drives. A virtual
driver drives one lap of the office. As it drives, **RViz should show the map growing**: black
walls, white free space.

RViz shows **no map at all**: the map display just says "No map received".

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/13_blank_canvas
colcon build --symlink-install
source install/setup.bash
ros2 launch office_mapper map_office.launch.py
```
Grade your fix: `cd ~/robo-detective && ./game.sh check 13`

## Investigation checklist
- [ ] `ros2 node info /slam_toolbox`: which topics does it subscribe to? Does each one have a publisher?
      (`ros2 topic info <topic>`)
- [ ] `ros2 param get /slam_toolbox scan_topic` (and `odom_frame`, `base_frame`)
- [ ] Compare with reality: `ros2 topic list`, `ros2 run tf2_tools view_frames`
- [ ] SLAM needs THREE inputs: laser scans, the odom frame in TF, and the robot base frame in TF.
      Check each one.
- [ ] After a fix, watch the slam_toolbox log lines. A new error may appear.

## Done when
After one lap, RViz shows a clean map of the office loop.
