# Level 22: The Robot That Can't Turn
**New tools:** `controller_server` / DWB parameters, goal checker, `ros2 topic echo /cmd_vel`
**Bugs:** 2
**World:** the house

## The story
Nav2 plans a nice path (you can see it in RViz), but the robot just creeps straight ahead or
sits there. Later, even when it reaches the goal, it **dances around the goal forever** and
Nav2 never says "succeeded".

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/22_cant_turn
colcon build --symlink-install
source install/setup.bash
ros2 launch dwb_tuning dwb_tuning.launch.py
```
In RViz, click **Nav2 Goal** (top toolbar) and drag in the map to send the robot somewhere,
for example the top-right room. The grader sends a goal to the top-right (NE) room.
Grade your fix: `cd ~/robo-detective && ./game.sh check 22`

## Investigation checklist
- [ ] `ros2 topic echo /cmd_vel`: is `angular.z` ever anything other than 0?
- [ ] `ros2 param dump /controller_server | grep -E "max_vel|min_vel|tolerance"`
- [ ] A differential-drive robot follows curved paths by turning. What happens if it can't?
- [ ] At the goal: how precisely must the robot reach it before Nav2 says "done"?
      Can a real robot (and its localization) ever be that precise?
- [ ] Notice there are TWO `xy_goal_tolerance` values in the file. Which one does the goal checker use?

## Done when
The robot turns, follows the path, and Nav2 reports success at the goal.
