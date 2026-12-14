# Level 25: The Broken Brain
**New tools:** behavior trees (BT XML), `bt_navigator` params, `RewrittenYaml`, `ros2 pkg prefix`
**Bugs:** 2
**World:** the house

## The story
The team tuned Nav2's behavior tree (the "brain" that decides plan → follow → recover) to
replan twice per second. Their copy lives in `behavior_trees/navigate_to_pose.xml`, and the launch
file points `bt_navigator` at it.

Since then **Nav2 never becomes active**.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/25_broken_brain
colcon build --symlink-install
source install/setup.bash
ros2 launch smart_nav smart_nav.launch.py
```
In RViz, click **Nav2 Goal** (top toolbar) and drag in the map to send the robot somewhere,
for example the top-right room. The grader sends a goal to the top-right (NE) room.
Grade your fix: `cd ~/robo-detective && ./game.sh check 25`

## Investigation checklist
- [ ] `ros2 lifecycle get /bt_navigator`: which state is it stuck in?
- [ ] Read bt_navigator's error lines in the log (search for `bt_navigator`).
- [ ] Does the BT file path it uses exist?
      `ros2 param get /bt_navigator default_nav_to_pose_bt_xml` then `ls` that path.
- [ ] After fixing the path: a new error. The tree mentions a node type Nav2 doesn't know.
      Compare with Nav2's original:
      `$(ros2 pkg prefix nav2_bt_navigator)/share/nav2_bt_navigator/behavior_trees/navigate_to_pose_w_replanning_and_recovery.xml`
- [ ] `diff` is your friend.

## Done when
Nav2 becomes active and the robot navigates using the team's tree.
