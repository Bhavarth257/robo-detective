# Level 03: The Dizzy Hexagon
**Skills:** `rqt_plot`, `ros2 topic echo --field`, reading signals over time, angle math
**Bugs:** 1 (a classic robotics bug that ships in real robots)

## Mission briefing
`polygon_tracer` should drive turtle1 around a hexagon, turning **60 degrees left**
at each corner. It starts well: the first corners look fine. Then, at one corner,
the turtle starts **spinning on the spot, round and round, forever**. No crash,
no error. The controller just never seems happy with its heading.

The node publishes debug signals for you to look at:
- `/tracer/heading_error` (`std_msgs/Float64`, radians)
- `/tracer/distance_error` (`std_msgs/Float64`)

## Run it
```bash
cd ~/robo-detective/levels/03_dizzy_hexagon
colcon build --symlink-install
source install/setup.bash
ros2 launch shape_tracer trace.launch.py
```

## Investigation checklist
- [ ] Plot it live: `ros2 run rqt_plot rqt_plot /tracer/heading_error/data /turtle1/pose/theta`
- [ ] What is the **range** of `/turtle1/pose/theta`? (`ros2 topic echo /turtle1/pose --field theta`)
- [ ] At a "dizzy" corner, what values do `heading_error` and `theta` have?
      Write down the numbers.
- [ ] Can a heading error larger than pi (about 3.14) ever be the shortest turn?
- [ ] Record a bag and replay it (a debugging superpower):
      `ros2 bag record /turtle1/pose /tracer/heading_error -o dizzy`, then
      `ros2 bag info dizzy` and `ros2 bag play dizzy` while rqt_plot is open.

## Done when
Every corner is a clean 60-degree left turn. Grade it: `./game.sh check 03`
