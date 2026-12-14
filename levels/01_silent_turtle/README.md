# Level 01: The Silent Turtle
**Skills:** `ros2 node`, `ros2 topic list / info / echo / hz`, `rqt_graph`
**Bugs:** 1

## Mission briefing
The `square_driver` node should drive turtle1 around a square patrol route,
forever. Its log says it's driving side 1, side 2... but **the turtle doesn't
move.**

## Run it
```bash
cd ~/robo-detective/levels/01_silent_turtle
colcon build --symlink-install
source install/setup.bash
ros2 launch square_patrol patrol.launch.py
```
Open a **second terminal** for investigating (`source /opt/ros/humble/setup.bash`).

## Rules of the dojo
1. **Don't open the source code first.** Track the bug down with ROS tools until
   you can say *"the problem is X, and I proved it with command Y"*. Then open the
   code and fix it.
2. Rebuild after every change (`colcon build --symlink-install`), then relaunch.
3. When it works, grade it: `cd ~/robo-detective && ./game.sh check 01`

## Investigation checklist (answer these with commands)
- [ ] Which nodes are running?
- [ ] Which topics exist? Does anything look odd?
- [ ] Who **publishes** and who **subscribes** to each cmd_vel topic? (`ros2 topic info`)
- [ ] What message type do they use?
- [ ] At what rate does `square_driver` publish? (`ros2 topic hz`)
- [ ] Draw the graph: `rqt_graph` (untick "Hide: Dead sinks" and "Leaf topics")

## Bonus: learn the tool
Make the turtle move **from the terminal**, without the node:
```bash
ros2 topic pub --rate 1 /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0}, angular: {z: 1.8}}"
```
