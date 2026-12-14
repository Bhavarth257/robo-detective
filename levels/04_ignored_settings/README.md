# Level 04: The Ignored Settings
**Skills:** `ros2 param list / get / dump / set`, YAML parameter files, reading Python tracebacks
**Bugs:** 2 (fixing the first one causes a crash)

## Mission briefing
`config/spiral.yaml` says to draw a **big red spiral** with a thick pen. Instead
the turtle **spins on the spot with a thin white pen**. The YAML file is
installed, and the launch file passes it to the node... so why is it ignored?

## Run it
```bash
cd ~/robo-detective/levels/04_ignored_settings
colcon build --symlink-install
source install/setup.bash
ros2 launch spiral_art spiral.launch.py
```

## Investigation checklist
- [ ] `ros2 node list`: what is the node *actually* called?
- [ ] `ros2 param list <node>` and `ros2 param dump <node>`: which values are live?
- [ ] Compare the live values with `install/spiral_art/share/spiral_art/config/spiral.yaml`
- [ ] Try changing a value live: `ros2 param set <node> angular_speed 3.0`
      (the node reads its params every tick).
- [ ] After your first fix the node may crash at startup. Read the **whole**
      traceback from the bottom up. Which line is yours, and what type did it expect?
- [ ] Bonus: try `ros2 param set <node> linear_speed 1.5` before the second fix. What happens?

## Done when
A big red spiral grows from the centre, and every value in `ros2 param dump`
matches the YAML. Grade it: `./game.sh check 04`
