# Level 19: Sleeping Servers
**New tools:** `ros2 lifecycle nodes/get`, the Nav2 RViz panel, reading Nav2 startup logs
**Bugs:** 2
**World:** the house, with the robot in the bottom-left room

## The story
Nav2 is launched, but nothing works: the RViz Nav2 panel says it's not active, and goals
don't do anything.

Background: Nav2 is a team of servers: `map_server` and `amcl` (where am I?), `planner_server`
(which way?), `controller_server` (how do I steer?), `bt_navigator` (the boss that runs a
behavior tree), plus a few helpers. All of them are **lifecycle nodes**, and the
**lifecycle managers** switch them on in order.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/19_sleeping_servers
colcon build --symlink-install
source install/setup.bash
ros2 launch house_nav house_nav.launch.py
```
In RViz, click **Nav2 Goal** (top toolbar) and drag in the map to send the robot somewhere,
for example the top-right room. The grader sends a goal to the top-right (NE) room.
Grade your fix: `cd ~/robo-detective && ./game.sh check 19`

## Investigation checklist
- [ ] `ros2 lifecycle nodes`, then `ros2 lifecycle get /map_server` (and `/amcl`, `/bt_navigator`)
- [ ] Is anyone even *trying* to start them? Look for `lifecycle_manager` lines in the log.
- [ ] What does `autostart` mean for a lifecycle manager?
- [ ] Once they try to start: read the **first** error, which is usually from `map_server`. Which file can't it open?
- [ ] `ls install/house_nav/share/house_nav/maps/`

## Done when
The Nav2 panel shows "active" and the robot drives to a goal in another room.
