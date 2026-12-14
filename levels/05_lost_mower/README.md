# Level 05: The Lost Mower
**Skills:** colcon/ament_python packaging, `ros2 pkg`, the `install/` tree, launch files,
namespaces and remapping, `ros2 node info`
**Bugs:** 4, chained (each one hides the next). This is the Tier 1 boss.

## Mission briefing
A teammate wrote a lawn-mowing coverage node (back-and-forth rows over the
whole turtlesim lawn) and went on holiday. Their notes say *"just run the launch
file"*. It has never worked for anyone else.

## Run it
```bash
cd ~/robo-detective/levels/05_lost_mower
colcon build --symlink-install
source install/setup.bash
ros2 launch lawn_mower mow.launch.py
```

## Investigation checklist
- [ ] `colcon build` succeeding does **not** mean the package is installed correctly.
      Look inside: `tree install/lawn_mower` (or `find install/lawn_mower`)
- [ ] `ros2 pkg prefix lawn_mower`, `ros2 pkg executables lawn_mower`
- [ ] Compare this package's `setup.py` / `setup.cfg` with a working one
      (for example level 01's `square_patrol`).
- [ ] A Python traceback names the module it couldn't import. Does that file exist?
- [ ] When the node runs but the turtle sits still: `ros2 node info /turtle1/mower`.
      Read the **full names** of the topics it publishes and subscribes to.
- [ ] Learn the rule: how is a **relative** remap target resolved inside a namespace?
- [ ] Gotcha: after changing `setup.py`/`setup.cfg`, stale files may survive in
      `build/` and `install/`. If something "can't" still be broken, `rm -rf build install log`.

## Done when
The turtle mows all 5 rows. Grade it: `./game.sh check 05`
