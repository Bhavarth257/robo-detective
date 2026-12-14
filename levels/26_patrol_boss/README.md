# Level 26: Patrol Boss
**New tools:** `nav2_simple_commander` (the Python API for Nav2), mission logic, everything else
**Bugs:** 3 (timing, data and logic)
**World:** the house: 4 rooms, one checkpoint per room

## The story
The security patrol script (`patrol_mission/patrol.py`) should send the robot to a
checkpoint in **every room** using Nav2, in order: SE (bottom-right) → NE (top-right) →
NW (top-left) → SW (bottom-left).

It "finishes" without the robot ever leaving its room. When that's fixed, it skips a room.
And when that's fixed, it still doesn't patrol the whole house.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/26_patrol_boss
colcon build --symlink-install
source install/setup.bash
ros2 launch patrol_mission patrol.launch.py
```
In RViz, click **Nav2 Goal** (top toolbar) and drag in the map to send the robot somewhere,
for example the top-right room. The grader sends a goal to the top-right (NE) room.
Grade your fix: `cd ~/robo-detective && ./game.sh check 26`
(The patrol starts by itself, so you don't need to click any goals.)

## Investigation checklist
- [ ] Read the patrol's log lines in order. How quickly does it give up? What did Nav2 say at that moment?
- [ ] What has to be true before Nav2 can accept goals? (Level 19.) Does the script wait for it?
      Check `BasicNavigator`'s methods: `python3 -c "from nav2_simple_commander.robot_navigator import BasicNavigator as B; print([m for m in dir(B) if not m.startswith('_')])"`
- [ ] For a failed checkpoint: where is that point on the map? Use RViz's **Publish Point** or the
      map image. Can a robot stand there?
- [ ] Count: how many checkpoints are in the list, and how many does the loop visit?

## Done when
The robot visits all four checkpoints in one run.
