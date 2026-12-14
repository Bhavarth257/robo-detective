# Level 02: The Deaf Chaser
**Skills:** reading logs, QoS (`ros2 topic info -v`), checking message content with `ros2 topic echo`
**Bugs:** 2 (the second one only shows up after you fix the first)

## Mission briefing
`waypoint_server` publishes the next target point on `/next_waypoint`.
`chaser` subscribes to it and drives turtle1 there. Together they should make the
turtle patrol **a square, visiting 4 corners in a loop**.

Today the chaser keeps saying *"Waiting for first waypoint..."*. Yet a teammate
swears: *"I ran `ros2 topic echo /next_waypoint` and the data is right there!"*

## Run it
```bash
cd ~/robo-detective/levels/02_deaf_chaser
colcon build --symlink-install
source install/setup.bash
ros2 launch waypoint_chaser chase.launch.py
```

## Investigation checklist
- [ ] Read **every** line of the launch output carefully. Is any line yellow?
- [ ] `ros2 topic echo /next_waypoint`: data arrives here... why not in the chaser?
- [ ] `ros2 topic info /next_waypoint --verbose`: compare publisher vs subscriber
      profiles field by field.
- [ ] Once the turtle moves: echo `/next_waypoint` **and** `/turtle1/pose` side by
      side. Does every target make sense for the world the turtle lives in?
- [ ] What are the size limits of the turtlesim world? (Hint: drive into the corners.)

## Done when
The turtle loops forever through 4 corners. Grade it: `./game.sh check 02`
