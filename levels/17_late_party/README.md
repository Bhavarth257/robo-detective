# Level 17: Late to the Party
**New tools:** `ros2 lifecycle`, lifecycle manager, QoS **durability** (`ros2 topic info -v`)
**Bugs:** 2
**World:** the warehouse

## The story
`free_space_reporter` reads the warehouse map and reports the free floor area on
`/warehouse/free_area` (for the sales team). It starts 12 s after everything else.

It prints **"Waiting for /map ..."** forever.

Background: Nav2 nodes like `map_server` are **lifecycle nodes**. They start *unconfigured*
and do nothing until someone tells them `configure` and then `activate`. That's the
lifecycle manager's job.

## Run it
```bash
source ~/robo-detective/core_ws/install/setup.bash     # the simulator (every new terminal)
cd ~/robo-detective/levels/17_late_party
colcon build --symlink-install
source install/setup.bash
ros2 launch warehouse_tools warehouse_report.launch.py
```
Grade your fix: `cd ~/robo-detective && ./game.sh check 17`

## Investigation checklist
- [ ] `ros2 lifecycle nodes` and `ros2 lifecycle get /map_server`: what state is it in?
- [ ] Read the `lifecycle_manager_map` messages in the launch log.
- [ ] Try it by hand: `ros2 lifecycle set /map_server configure`, then `activate`.
- [ ] After map_server is active, the reporter STILL waits. Compare QoS:
      `ros2 topic info /map --verbose`, especially **Durability**.
- [ ] map_server publishes the map ONCE, when it activates. The reporter subscribes 12 s later.
      Who keeps that old message for late subscribers, and who has to ask for it?
- [ ] Why did `ros2 topic echo /map` show nothing, while `--qos-durability transient_local` worked?

## Done when
The reporter prints the free floor space and publishes it on `/warehouse/free_area`.
