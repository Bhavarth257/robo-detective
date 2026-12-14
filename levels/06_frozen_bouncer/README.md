# Level 06: The Frozen Bouncer
**Skills:** executors, callbacks, services from inside callbacks, `ros2 topic hz`,
`ros2 service`, log timestamps, thinking about concurrency
**Bugs:** 1 (the most common ROS 2 bug in real code)

## Mission briefing
`bouncer` is a screensaver: the turtle drives straight, and just before a wall it
changes its pen colour (a turtlesim service) and turns away. It should bounce
around forever, leaving a colourful trail.

It drives to the first wall... and **freezes for good**. There's no crash and no
error. `ros2 node list` still shows the node alive.

## Run it
```bash
cd ~/robo-detective/levels/06_frozen_bouncer
colcon build --symlink-install
source install/setup.bash
ros2 launch turtle_bouncer bounce.launch.py
```

## Investigation checklist
- [ ] Look at the **last** log line the node printed. And the line it never printed?
- [ ] `ros2 topic hz /turtle1/cmd_vel`: before the wall, and after.
- [ ] Is the service reachable? `ros2 service list`, and call it by hand:
      `ros2 service call /turtle1/set_pen turtlesim/srv/SetPen "{r: 255, g: 0, b: 0, width: 3, off: 0}"`
- [ ] If the service works, why is the node stuck? Who is supposed to process the
      service *response* while the node is waiting for it inside a callback?
- [ ] Pro tool: `pip install py-spy`, then `py-spy dump --pid <pid of bouncer>`
      shows exactly which line every thread is stuck on.

## Done when
The turtle bounces forever and changes colour at every wall. Grade it: `./game.sh check 06`
