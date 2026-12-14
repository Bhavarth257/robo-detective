# Level 18: SLAM Boss
**New tools:** everything from Tiers 2 and 3. Read logs, check TF, check params.
**Bugs:** 3, each with a different symptom
**World:** the house

## The story
The team's SLAM bringup "worked last month". Today:
1. slam_toolbox complains in the log
2. RViz (fixed frame `map`) can't place the robot
3. Even when things look OK, the map never appears or updates

Find all three. Each one is a single value in `config/slam.yaml`, but find them with
**tools first**, then confirm in the file.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/18_slam_boss
colcon build --symlink-install
source install/setup.bash
ros2 launch slam_bringup slam.launch.py
```
Grade your fix: `cd ~/robo-detective && ./game.sh check 18`

## Investigation checklist
- [ ] Read slam_toolbox's warnings/errors. Which frame does it fail to find?
      Compare with `ros2 run tf2_tools view_frames`.
- [ ] `ros2 run tf2_ros tf2_echo map odom`: does anyone publish map -> odom?
      Who *should*? (slam_toolbox, and its param says how often)
- [ ] `ros2 topic hz /map`: how often does the map arrive? What does the config say?
- [ ] `ros2 param dump /slam_toolbox | grep -E "frame|period|interval"`

## Done when
A map appears within seconds, grows as the robot drives, and RViz shows the robot on it.
