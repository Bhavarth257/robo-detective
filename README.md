# 🕵️ Robo Detective

**A hands-on game for learning ROS 2 debugging.** Every level is a small ROS 2 project
with realistic bugs planted in it. Run it, watch the robot misbehave, track down the
cause with real ROS tools, fix it, and let the auto-grader confirm the robot now behaves.

26 levels across 4 tiers take you from "why doesn't my turtle move?" to debugging a
full Nav2 patrol mission in a Gazebo house.

- **Platform:** ROS 2 Humble · Ubuntu 22.04 · Gazebo Fortress · TurtleBot3 Burger
- **Topics covered:** topics, QoS, parameters, launch, executors, the ROS↔Gazebo bridge,
  TF, URDF/xacro, sim time, SLAM (slam_toolbox), map_server, lifecycle nodes, Nav2

---

## How the game works

```
   ./game.sh start NN         ./game.sh run NN            you                ./game.sh check NN
 ┌──────────────────┐     ┌────────────────────┐    ┌──────────────────┐    ┌─────────────────────┐
 │ read the mission │ ──▶ │ watch it misbehave │──▶ │ investigate with │──▶ │ grader runs its own │
 │ (level README)   │     │ (Gazebo + RViz)    │    │ ros2 CLI, RViz,  │    │ hidden copy and     │
 └──────────────────┘     └────────────────────┘    │ logs... then fix │    │ says PASS / FAIL    │
                                                    └──────────────────┘    └─────────────────────┘
```

- **The bugs are real ROS mistakes:** a wrong topic name, a QoS mismatch, a typo in a
  YAML file, a missing remap, a bad TF frame, a mis-tuned costmap. They are the kind of
  thing that breaks real robots, not trick questions.
- **The grader checks behaviour, not your code.** It reads the simulator's true robot
  position, the TF tree, how closely your map matches the real walls, and whether Nav2
  actually reaches its goal. Any correct fix passes.
- **Grading runs in isolation.** `check` starts its own headless copy on a separate
  ROS domain and Gazebo partition, so it won't interfere with a simulation you have open.
- **Hints are progressive:** hint 1 is a gentle nudge and hint 3 is almost the answer.
  `solution` explains the fix, why it happened, and the lesson to take away.
- **The simulator is trusted.** `core_ws/src/dojo_sim` (worlds, robot, bridge) is
  "the real world" and is never buggy. Bugs are always inside the level's own folder.

---

## Installation

### 1. Prerequisites
Ubuntu 22.04 with [ROS 2 Humble](https://docs.ros.org/en/humble/Installation.html) installed. Then:

```bash
sudo apt update
sudo apt install -y \
  python3-colcon-common-extensions python3-scipy \
  ros-humble-turtlesim ros-humble-rqt-common-plugins ros-humble-tf2-tools ros-humble-xacro \
  ros-humble-ros-gz \
  ros-humble-turtlebot3 ros-humble-turtlebot3-description ros-humble-turtlebot3-gazebo \
  ros-humble-slam-toolbox ros-humble-robot-localization \
  ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-nav2-simple-commander
```
`ros-humble-ros-gz` brings in **Gazebo Fortress**. Check it with `ign gazebo --version` (should say 6.x).

### 2. Get the game
```bash
git clone https://github.com/Bhavarth257/robo-detective.git ~/robo-detective
cd ~/robo-detective
./game.sh setup      # builds the simulator core (needed for levels 07+)
```

### 3. Every new terminal
```bash
source /opt/ros/humble/setup.bash
source ~/robo-detective/core_ws/install/setup.bash
```
Tip: add both lines to your `~/.bashrc`.

---

## How to play

```bash
./game.sh list            # all levels + your progress
./game.sh start 01        # read the mission briefing
./game.sh run 01          # build + launch the level (Gazebo/RViz windows for 07+)
./game.sh check 01        # grade your fix
./game.sh hint 01 1       # hints 1 -> 2 -> 3 (gentle -> strong)
./game.sh solution 01     # full answer + explanation (try hard first!)
./game.sh reset 01        # restore the original broken level
```

Each level lives in `levels/NN_name/`. It is a normal colcon workspace, so you can also
build and launch it by hand (the level README shows how).

### The detective method (this is the skill you're training)
1. **Observe.** What exactly is wrong? What *should* happen?
2. **Form a theory** from the outside, before opening any code: nodes, topics, QoS,
   params, TF, logs.
3. **Prove it with a command.** "The problem is X, and `ros2 ...` shows it."
4. **Fix** the smallest thing possible. Rebuild. Relaunch.
5. **Verify** with `./game.sh check NN`, then read the solution's takeaway.

**House rules:** don't read the source until step 4. Use a hint only after 15 minutes
of honest investigation. Some levels hide more than one bug, so read the briefing.

---

## The levels

### Tier 1: Communication basics (turtlesim)
Small and fast. No Gazebo needed.

| # | Case | What you see | Skills |
|---|------|--------------|--------|
| 01 | The Silent Turtle | The turtle should drive a square but never moves | `topic list/info/hz`, `rqt_graph` |
| 02 | The Deaf Chaser | The chaser ignores its waypoints | `topic info -v`, `echo`, logs |
| 03 | The Dizzy Hexagon | The hexagon goes wild at one corner | `rqt_plot`, `ros2 bag` |
| 04 | The Ignored Settings | The spiral ignores the settings you give it | `param list/get/set/dump` |
| 05 | The Lost Mower | The mower can't even be launched properly | `colcon`, `pkg`, launch, namespaces |
| 06 | The Frozen Bouncer | The bouncer freezes after a moment | `topic hz`, services, `py-spy` |

### Tier 2: Gazebo, bridge & TF (Gazebo Fortress + TurtleBot3)
| # | Case | What you see | Skills |
|---|------|--------------|--------|
| 07 | The Deaf Robot | The robot ignores every drive command | `ign topic`, bridge config |
| 08 | The Nameless Laser | The laser publishes, but nothing can use it | frames, RViz status |
| 09 | The Backwards Lidar | A new front sensor breaks the launch, then lies | `xacro`, URDF, `tf2_echo` |
| 10 | The Jittery Robot | The robot shakes and jumps around in RViz | `tf2_monitor`, `topic info -v` |
| 11 | The Time Traveler | TF lookups fail and the square never happens | `/clock`, sim time |
| 12 | The Robot With No Wheels | RViz shows a robot without its wheels | `/joint_states`, RobotModel |

### Tier 3: SLAM (slam_toolbox + map_server, four different worlds)
| # | Case | What you see | Skills |
|---|------|--------------|--------|
| 13 | Blank Canvas | SLAM is running but no map ever appears | `node info`, `param get`, TF |
| 14 | Ghost Walls | The house map comes out smeared and doubled | odometry vs ground truth |
| 15 | The Short-Sighted Mapper | The warehouse map is blocky and half missing | SLAM tuning, `/map` info |
| 16 | The Shifted Map | A saved map loads wrong | map YAML, map_server |
| 17 | Late to the Party | A report node never gets the map | lifecycle, QoS durability |
| 18 | SLAM Boss | Several things at once | everything so far |

### Tier 4: Nav2 (4-room house)
| # | Case | What you see | Skills |
|---|------|--------------|--------|
| 19 | Sleeping Servers | Nav2 starts but never becomes active | `ros2 lifecycle`, startup logs |
| 20 | The Lost Robot | The robot doesn't know where it is | AMCL, `/amcl_pose` |
| 21 | The Fat Robot | Nav2 refuses to go through doors | costmaps in RViz |
| 22 | The Robot That Can't Turn | Goals never finish | controller params, `/cmd_vel` |
| 23 | Silent Commands | A path is planned but the robot never moves | `node info`, `rqt_graph` |
| 24 | The Blind Spot | The robot drives into an obstacle | costmap layers |
| 25 | The Broken Brain | The navigator fails at startup | behavior trees |
| 26 | Patrol Boss | The patrol mission skips checkpoints | `nav2_simple_commander`, logs |

### Tier 5: Real-world chaos 🔒 (planned)
Multi-robot namespaces, DDS discovery and `ROS_DOMAIN_ID`, QoS over bad networks, CPU
starvation, ros2_control, C++ crashes with `gdb`, post-mortem debugging from bag files only.

---

## Project layout
```
robo-detective/
├── game.sh                  # the game: list / start / run / check / hint / solution / reset
├── levels/NN_name/          # one colcon workspace per level (README = mission briefing)
├── core_ws/src/dojo_sim/    # trusted simulator: worlds, maps, robot, bridge, virtual driver
└── .game/                   # graders, level list, encoded hints, original copies for reset
```
Worlds: a small box room, a 4-room house (with or without an unmapped obstacle),
a warehouse, and an office loop. They are generated with `core_ws/src/dojo_sim/tools/gen_worlds.py`.

---

## Troubleshooting
- **`package 'dojo_sim' not found`:** run `./game.sh setup` and source
  `core_ws/install/setup.bash` in that terminal.
- **RViz crashes with `symbol lookup error ... libpthread`:** this happens in the VS Code
  *snap* terminal. The game's launch files already work around it. If you start RViz by
  hand, use a normal terminal.
- **Leftover Gazebo after Ctrl+C:** `pkill -f "ign gazebo"`.
- **The grader seems slow:** Gazebo levels really drive the robot. Expect 30 s for Tier 2
  and up to ~7 min for the patrol boss.
- **Strange cross-talk between simulations:** make sure only one `./game.sh run` is open,
  or give each terminal its own `ROS_DOMAIN_ID`.

---

## Toolbox cheat-sheet
```bash
# graph
ros2 node list | ros2 node info /n
ros2 topic list -t | ros2 topic info /t -v | ros2 topic echo /t [--field x] | ros2 topic hz /t
ros2 interface show geometry_msgs/msg/Twist
rqt_graph
# params
ros2 param list /n | ros2 param get /n p | ros2 param set /n p v | ros2 param dump /n
# services / actions / lifecycle
ros2 service list -t | ros2 action list -t | ros2 lifecycle get /n
# build
ros2 pkg prefix pkg | colcon build --symlink-install --packages-select pkg
# time-series and recording
ros2 run rqt_plot rqt_plot /t/field | ros2 bag record -a | ros2 bag play bag
# gazebo (Fortress)
ign topic -l | ign topic -i -t /t | ign topic -e -t /t
# tf
ros2 run tf2_tools view_frames | ros2 run tf2_ros tf2_echo A B | ros2 run tf2_ros tf2_monitor A B
# urdf
xacro robot.urdf.xacro > /tmp/r.urdf && check_urdf /tmp/r.urdf
# health
ros2 doctor --report | ros2 daemon stop; ros2 daemon start
```

---

## Credits
Built on open-source work: ROS 2, Gazebo, TurtleBot3 (ROBOTIS), slam_toolbox, Nav2, and
robot_localization.

## License
[MIT](LICENSE): free to use, modify, and share. Keep the copyright notice.
