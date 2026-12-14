# Level 20: The Lost Robot
**New tools:** AMCL, `/amcl_pose`, RViz **2D Pose Estimate**, particle cloud, laser vs map
**Bugs:** 2
**World:** the house. The robot really starts at (0, 0), facing +x (right).

## The story
AMCL is supposed to work out where the robot is on the map by matching the laser against
the walls. Here it's either completely stuck or confidently wrong: the laser points don't
sit on the map walls, and the robot drives to the wrong places or into walls.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/20_lost_robot
colcon build --symlink-install
source install/setup.bash
ros2 launch amcl_house amcl_house.launch.py
```
In RViz, click **Nav2 Goal** (top toolbar) and drag in the map to send the robot somewhere,
for example the top-right room. The grader sends a goal to the top-right (NE) room.
Grade your fix: `cd ~/robo-detective && ./game.sh check 20`

## Investigation checklist
- [ ] In RViz: do the red laser points line up with the map's black walls?
- [ ] `ros2 node info /amcl`: which topics does it subscribe to, and does each have a publisher?
- [ ] `ros2 topic echo /amcl_pose --once`: where does AMCL think the robot is?
      Where is it really? (`ros2 topic echo /dojo/ground_truth --once --field pose.pose`)
- [ ] Look for the initial pose settings in `config/nav2.yaml` under `amcl:`.
- [ ] Quick test (not the fix): use **2D Pose Estimate** in RViz to tell AMCL the true pose. Does it work then?

## Done when
At startup AMCL knows where the robot is (within 0.3 m) and the robot navigates to the goal.
The fix must be in the config: the robot should start correctly without clicking anything.
