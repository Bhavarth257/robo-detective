#!/usr/bin/env python3
"""Graders for the Gazebo levels (07+). Imported by checker.py.

They observe the simulation from the outside: Gazebo ground truth
(/dojo/ground_truth), TF, maps and Nav2 actions. They never read your code.
"""
import math
import os
import time

import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy, ReliabilityPolicy
from rclpy.time import Time
from nav_msgs.msg import Odometry, OccupancyGrid
from tf2_msgs.msg import TFMessage
from tf2_ros import Buffer, TransformListener

DOJO_SHARE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          'core_ws', 'src', 'dojo_sim')


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


def ok(msg):
    print(f'PASS: {msg}')
    return True


def fail(msg):
    print(f'FAIL: {msg}')
    return False


# ---------------------------------------------------------------- world maps
class WorldMap:
    """Ground-truth occupancy of a dojo world, with distance-to-wall lookups."""

    def __init__(self, name):
        import yaml
        from scipy import ndimage
        with open(os.path.join(DOJO_SHARE, 'maps', name + '.yaml')) as f:
            meta = yaml.safe_load(f)
        with open(os.path.join(DOJO_SHARE, 'maps', meta['image']), 'rb') as f:
            f.readline()
            w, h = map(int, f.readline().split())
            f.readline()
            img = np.frombuffer(f.read(), np.uint8).reshape(h, w)[::-1]  # row 0 = min y
        self.res = meta['resolution']
        self.ox, self.oy = meta['origin'][0], meta['origin'][1]
        self.occ = img < 50
        self.free = img > 250
        self.dist = ndimage.distance_transform_edt(~self.occ) * self.res
        self.w, self.h = w, h

    def cell(self, x, y):
        return int((x - self.ox) / self.res), int((y - self.oy) / self.res)

    def wall_dist(self, x, y):
        i, j = self.cell(x, y)
        if not (0 <= i < self.w and 0 <= j < self.h):
            return 0.0
        return float(self.dist[j, i])


# ---------------------------------------------------------------- watcher
class SimWatcher(Node):

    def __init__(self):
        super().__init__('dojo_grader')
        self.t0 = time.monotonic()
        self.gt = []            # (t, x, y, yaw)
        self.tf_msgs = []       # (t, child, x, y, yaw) for odom->base_footprint
        self.maps = []
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.create_subscription(Odometry, '/dojo/ground_truth', self.on_gt, 20)
        self.create_subscription(TFMessage, '/tf', self.on_tf, 100)

    def now(self):
        return time.monotonic() - self.t0

    def on_gt(self, m):
        p = m.pose.pose
        self.gt.append((self.now(), p.position.x, p.position.y, yaw_of(p.orientation)))

    def on_tf(self, m):
        for t in m.transforms:
            if t.child_frame_id == 'base_footprint':
                tr = t.transform
                self.tf_msgs.append((self.now(), t.header.frame_id, tr.translation.x,
                                     tr.translation.y, yaw_of(tr.rotation)))

    def subscribe_map(self, topic='/map'):
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL,
                         reliability=ReliabilityPolicy.RELIABLE)
        self.create_subscription(OccupancyGrid, topic, lambda m: self.maps.append(m), qos)

    def spin_for(self, seconds, stop_when=None):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            rclpy.spin_once(self, timeout_sec=0.05)
            if stop_when and stop_when(self):
                return True
        return False

    def wait_gt(self, secs=60.0):
        return self.spin_for(secs, lambda n: len(n.gt) > 5)

    def can_tf(self, target, source):
        try:
            return self.tf_buffer.can_transform(target, source, Time())
        except Exception:
            return False


def path_len(samples, t_from=0.0):
    pts = [(x, y) for t, x, y, _ in samples if t >= t_from]
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def visited(samples, pt, tol):
    return any(math.hypot(x - pt[0], y - pt[1]) < tol for _, x, y, _ in samples)


SIM_DOWN = 'the simulation never published ground truth (did the launch start? check the log below)'


# ---------------------------------------------------------------- Tier 2
def level_07(w):
    if not w.wait_gt():
        return fail(SIM_DOWN)
    w.spin_for(30.0)
    d = path_len(w.gt)
    if d < 1.5:
        return fail(f'the robot only moved {d:.2f} m in 30 s. The virtual driver is sending '
                    'commands - they are not reaching the robot.')
    return ok(f'the robot patrols ({d:.1f} m driven).')


def drive_to_wall(w, label):
    if not w.wait_gt():
        return fail(SIM_DOWN)
    world = WorldMap('dojo_box')
    x0 = w.gt[0][1]

    def settled(n):
        if len(n.gt) < 40 or n.gt[-1][1] - x0 < 1.0:
            return False
        recent = [s for s in n.gt if s[0] > n.gt[-1][0] - 3.0]
        return path_len(recent) < 0.01
    w.spin_for(45.0, settled)
    xs = [s[1] for s in w.gt]
    moved = max(xs) - x0
    min_wall = min(world.wall_dist(x, y) for _, x, y, _ in w.gt)
    final = world.wall_dist(w.gt[-1][1], w.gt[-1][2])
    if moved < 1.0:
        return fail(f'the robot never drove forward (moved {moved:.2f} m). {label}')
    if min_wall < 0.30:
        return fail(f'the robot drove right up to the wall ({min_wall:.2f} m away) - it never saw '
                    'the wall in front of it.')
    if not (0.35 <= final <= 0.95):
        return fail(f'the robot stopped {final:.2f} m from the wall (expected about 0.55 m).')
    return ok(f'drove {moved:.2f} m and stopped {final:.2f} m from the wall.')


def level_08(w):
    return drive_to_wall(w, 'It refuses to drive while it cannot place the laser points.')


def level_09(w):
    return drive_to_wall(w, 'Did the robot even start? (read the launch log)')


def level_10(w):
    if not w.wait_gt():
        return fail(SIM_DOWN)
    w.spin_for(6.0)                    # let the EKF start
    w.tf_msgs.clear()
    t_start = w.now()
    w.spin_for(30.0)
    msgs = [m for m in w.tf_msgs if m[1] == 'odom']
    span = w.now() - t_start
    rate = len(msgs) / span
    jumps = 0
    for a, b in zip(msgs, msgs[1:]):
        if math.hypot(b[2] - a[2], b[3] - a[3]) > 0.03 and (b[0] - a[0]) < 0.2:
            jumps += 1
    filtered = 0
    for name, types in w.get_topic_names_and_types():
        if name == '/odometry/filtered':
            filtered = w.count_publishers(name)
    if rate < 5:
        return fail('nobody publishes odom -> base_footprint any more.')
    if filtered == 0:
        return fail('the EKF output /odometry/filtered is gone - keep the EKF running.')
    if rate > 40 or jumps > 2:
        return fail(f'odom -> base_footprint arrives at {rate:.0f} Hz with {jumps} position '
                    'jumps in 30 s. The robot pose is fighting itself.')
    return ok(f'one smooth odom -> base_footprint stream ({rate:.0f} Hz, {jumps} jumps).')


def level_11(w):
    if not w.wait_gt():
        return fail(SIM_DOWN)
    corners = [(1.5, 0.0), (1.5, 0.6), (0.0, 0.6)]
    done = w.spin_for(70.0, lambda n: all(visited(n.gt, c, 0.2) for c in corners)
                      and path_len(n.gt) > 3.0)
    if done:
        return ok('the TF square driver completed its square.')
    hit = sum(visited(w.gt, c, 0.2) for c in corners)
    if path_len(w.gt) < 0.3:
        return fail('the robot never moved - the driver never got a robot pose from TF.')
    return fail(f'the robot reached only {hit}/3 corners in 70 s.')


def level_12(w):
    if not w.wait_gt():
        return fail(SIM_DOWN)
    w.spin_for(15.0)
    missing = [l for l in ('wheel_left_link', 'wheel_right_link') if not w.can_tf('odom', l)]
    if missing:
        return fail(f'TF has no transform for {missing}: RViz cannot draw the wheels.')
    if path_len(w.gt) < 0.5:
        return fail('the wheels are in TF now, but the robot no longer drives.')
    return ok('both wheels are in the TF tree and the robot drives.')


# ---------------------------------------------------------------- Tier 3
def map_quality(w, world_name, m):
    """Compare an OccupancyGrid (map frame == world frame) with the true world."""
    from scipy.spatial import cKDTree
    truth = WorldMap(world_name)
    info = m.info
    res, ox, oy = info.resolution, info.origin.position.x, info.origin.position.y
    data = np.array(m.data, dtype=np.int16).reshape(info.height, info.width)
    js, is_ = np.nonzero(data >= 65)
    mx, my = ox + (is_ + 0.5) * res, oy + (js + 0.5) * res
    known = float(np.count_nonzero(data >= 0)) * res * res
    if len(mx) == 0:
        return dict(precision=0.0, coverage=0.0, known=known, res=res, occ=0)
    ti = ((mx - truth.ox) / truth.res).astype(int).clip(0, truth.w - 1)
    tj = ((my - truth.oy) / truth.res).astype(int).clip(0, truth.h - 1)
    precision = float(np.mean(truth.dist[tj, ti] <= 0.15))
    # true wall cells within 2.0 m of where the robot actually drove
    path = np.array([(x, y) for _, x, y, _ in w.gt[::5]])
    tj2, ti2 = np.nonzero(truth.occ)
    tx, ty = truth.ox + (ti2 + 0.5) * truth.res, truth.oy + (tj2 + 0.5) * truth.res
    near = cKDTree(path).query(np.c_[tx, ty])[0] <= 2.0
    tx, ty = tx[near], ty[near]
    d = cKDTree(np.c_[mx, my]).query(np.c_[tx, ty])[0]
    coverage = float(np.mean(d <= 0.15)) if len(d) else 0.0
    return dict(precision=precision, coverage=coverage, known=known, res=res, occ=len(mx))


class RouteWatch:
    def __init__(self, w):
        from std_msgs.msg import Bool
        self.done = False
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL,
                         reliability=ReliabilityPolicy.RELIABLE)
        w.create_subscription(Bool, '/dojo/route_done', self.cb, qos)

    def cb(self, m):
        self.done = self.done or m.data


def slam_run(w, route_timeout=200.0):
    """Wait for the mapping route to finish and return the newest map (or None)."""
    w.subscribe_map()
    route = RouteWatch(w)
    if not w.wait_gt():
        return None, SIM_DOWN
    w.spin_for(route_timeout, lambda n: route.done)
    n_before = len(w.maps)
    w.spin_for(8.0, lambda n: len(n.maps) > n_before)
    if not route.done:
        return None, 'the virtual driver did not finish its route in time.'
    if not w.maps:
        return None, 'no /map was ever published - the SLAM node never built a map.'
    return w.maps[-1], None


def slam_verdict(q, min_prec=0.85, min_cov=0.60):
    print(f'      map check: precision {q["precision"]:.2f}, coverage {q["coverage"]:.2f}, '
          f'resolution {q["res"]:.3f} m, known area {q["known"]:.1f} m^2')
    if q['occ'] == 0:
        return fail('the map has no walls at all.')
    if q['precision'] < min_prec:
        return fail(f'only {q["precision"]:.0%} of the walls on the map are where real walls are '
                    '(smeared / ghost walls).')
    if q['coverage'] < min_cov:
        return fail(f'the map shows only {q["coverage"]:.0%} of the walls the robot drove past.')
    return None


def level_13(w):
    m, err = slam_run(w)
    if err:
        return fail(err)
    bad = slam_verdict(map_quality(w, 'dojo_office', m))
    return bad if bad is not None else ok('the office loop is mapped cleanly.')


def level_14(w):
    odom = []
    w.create_subscription(Odometry, '/odom', lambda m: odom.append(m), 20)
    m, err = slam_run(w)
    if err:
        return fail(err)
    if not odom:
        return fail('no /odom received.')
    o, g = odom[-1].pose.pose, w.gt[-1]
    pos_err = math.hypot(o.position.x - g[1], o.position.y - g[2])
    yaw_err = abs(math.atan2(math.sin(yaw_of(o.orientation) - g[3]),
                             math.cos(yaw_of(o.orientation) - g[3])))
    print(f'      odometry vs reality after the route: {pos_err:.2f} m, {math.degrees(yaw_err):.0f} deg off')
    if yaw_err > 0.2 or pos_err > 0.4:
        return fail(f'wheel odometry is {pos_err:.2f} m and {math.degrees(yaw_err):.0f} deg away '
                    'from where the robot really is.')
    bad = slam_verdict(map_quality(w, 'dojo_rooms', m))
    return bad if bad is not None else ok('accurate odometry and a clean house map.')


def level_15(w):
    m, err = slam_run(w)
    if err:
        return fail(err)
    q = map_quality(w, 'dojo_warehouse', m)
    if q['res'] > 0.06:
        print(f'      map resolution {q["res"]:.2f} m')
        return fail(f'the map cells are {q["res"]*100:.0f} cm wide - far too coarse for a 18 cm robot.')
    bad = slam_verdict(q)
    return bad if bad is not None else ok('the whole warehouse is mapped.')


def level_18(w):
    w.subscribe_map()
    route = RouteWatch(w)
    if not w.wait_gt():
        return fail(SIM_DOWN)
    early = w.spin_for(45.0, lambda n: len(n.maps) > 0)
    if not early:
        return fail('no /map within 45 s of starting - a map should appear within seconds.')
    w.spin_for(200.0, lambda n: route.done)
    n_before = len(w.maps)
    w.spin_for(8.0, lambda n: len(n.maps) > n_before)
    if not w.can_tf('map', 'base_footprint'):
        return fail('there is no TF path map -> odom -> base_footprint: nobody publishes map -> odom.')
    bad = slam_verdict(map_quality(w, 'dojo_rooms', w.maps[-1]))
    return bad if bad is not None else ok('map appears quickly, is accurate, and map -> odom is published.')


def level_16(w):
    w.subscribe_map()
    if not w.wait_gt():
        return fail(SIM_DOWN)
    if not w.spin_for(40.0, lambda n: len(n.maps) > 0):
        return fail('map_server never published /map.')
    m = w.maps[-1]
    truth = WorldMap('dojo_office')
    info = m.info
    res, ox, oy = info.resolution, info.origin.position.x, info.origin.position.y
    print(f'      /map: resolution {res:.3f} m, origin ({ox:.2f}, {oy:.2f}), {info.width}x{info.height}')
    if abs(res - truth.res) > 1e-4:
        return fail(f'the map says each cell is {res*100:.0f} cm, so walls appear in the wrong '
                    'place and the map looks the wrong size against the laser.')
    if abs(ox - truth.ox) > 0.03 or abs(oy - truth.oy) > 0.03:
        return fail(f'the map is shifted: its walls do not line up with the laser scan '
                    f'(origin is ({ox:.2f}, {oy:.2f})).')
    data = np.array(m.data, dtype=np.int16).reshape(info.height, info.width)
    if data.shape != truth.occ.shape:
        return fail('the map has an unexpected size.')
    agree = np.mean((data == 100) == truth.occ) * 0.5 + np.mean((data == 0) == truth.free) * 0.5
    print(f'      cell agreement with the real office: {agree:.1%}')
    if agree < 0.97:
        return fail('the map is aligned, but walls and free space do not match the real office '
                    '(look at the map colours).')
    return ok('the saved map loads at the right scale, position and colours.')


def level_17(w):
    from std_msgs.msg import Float64
    area = []
    w.create_subscription(Float64, '/warehouse/free_area', lambda m: area.append(m.data), 10)
    if not w.wait_gt():
        return fail(SIM_DOWN)
    truth = WorldMap('dojo_warehouse')
    true_area = float(np.count_nonzero(truth.free)) * truth.res ** 2
    if not w.spin_for(50.0, lambda n: len(area) > 0):
        return fail('the free space reporter never reported a value (it never got the map).')
    print(f'      reported {area[-1]:.1f} m^2, true free floor {true_area:.1f} m^2')
    if abs(area[-1] - true_area) > 0.03 * true_area:
        return fail('the reporter got a map, but the number is wrong.')
    return ok(f'free floor space reported correctly ({area[-1]:.1f} m^2).')


# ---------------------------------------------------------------- Tier 4
def nav_active(w, timeout=90.0, node='bt_navigator'):
    from lifecycle_msgs.srv import GetState
    cli = w.create_client(GetState, f'/{node}/get_state')
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if cli.wait_for_service(timeout_sec=1.0):
            fut = cli.call_async(GetState.Request())
            rclpy.spin_until_future_complete(w, fut, timeout_sec=2.0)
            if fut.done() and fut.result() is not None and fut.result().current_state.id == 3:
                return True
        w.spin_for(1.0)
    return False


def navigate(w, x, y, yaw=0.0, timeout=160.0):
    """Send a NavigateToPose goal in the map frame. Returns (status, message)."""
    from rclpy.action import ActionClient
    from nav2_msgs.action import NavigateToPose
    from action_msgs.msg import GoalStatus
    cli = ActionClient(w, NavigateToPose, 'navigate_to_pose')
    if not cli.wait_for_server(timeout_sec=15.0):
        return None, 'the navigate_to_pose action server is not available.'
    goal = NavigateToPose.Goal()
    goal.pose.header.frame_id = 'map'
    goal.pose.pose.position.x, goal.pose.pose.position.y = x, y
    goal.pose.pose.orientation.z, goal.pose.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
    fut = cli.send_goal_async(goal)
    rclpy.spin_until_future_complete(w, fut, timeout_sec=10.0)
    handle = fut.result()
    if handle is None or not handle.accepted:
        return GoalStatus.STATUS_ABORTED, 'the goal was rejected.'
    res = handle.get_result_async()
    end = time.monotonic() + timeout
    while time.monotonic() < end and not res.done():
        rclpy.spin_once(w, timeout_sec=0.1)
    if not res.done():
        handle.cancel_goal_async()
        w.spin_for(1.0)
        return None, f'the robot was still navigating after {timeout:.0f} s.'
    st = res.result().status
    names = {GoalStatus.STATUS_SUCCEEDED: 'succeeded', GoalStatus.STATUS_ABORTED: 'was aborted',
             GoalStatus.STATUS_CANCELED: 'was canceled'}
    return st, f'navigation {names.get(st, f"ended with status {st}")}'


def nav_level(w, goal, label, world='dojo_rooms', extra=None):
    from action_msgs.msg import GoalStatus
    if not w.wait_gt():
        return fail(SIM_DOWN)
    if not nav_active(w):
        return fail('Nav2 never became active (bt_navigator is not in the "active" state). '
                    'Check the lifecycle messages in the log.')
    w.spin_for(3.0)
    st, msg = navigate(w, *goal)
    gx, gy = w.gt[-1][1], w.gt[-1][2]
    dist = math.hypot(gx - goal[0], gy - goal[1])
    world_map = WorldMap(world)
    crash = min(world_map.wall_dist(x, y) for _, x, y, _ in w.gt)
    print(f'      {msg}; robot ended {dist:.2f} m from the goal; closest approach to an obstacle {crash:.2f} m')
    if crash < 0.10:
        return fail('the robot drove into an obstacle.')
    if st != GoalStatus.STATUS_SUCCEEDED:
        return fail(f'{msg.rstrip(".")}. {label}')
    if dist > 0.35:
        return fail(f'Nav2 reported success, but the robot is really {dist:.2f} m from the goal.')
    if extra:
        bad = extra(w)
        if bad:
            return fail(bad)
    return ok(f'the robot navigated to the goal ({dist:.2f} m from it).')


NE_ROOM = (6.0, 3.0, 0.0)


def level_19(w):
    return nav_level(w, NE_ROOM, 'Look for nodes that never became active.')


def level_20(w):
    from geometry_msgs.msg import PoseWithCovarianceStamped
    est = []
    w.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', lambda m: est.append(m),
                          QoSProfile(depth=5, durability=DurabilityPolicy.TRANSIENT_LOCAL,
                                     reliability=ReliabilityPolicy.RELIABLE))

    def amcl_ok(w):
        if not est:
            return 'AMCL never published /amcl_pose.'
        p = est[-1].pose.pose.position
        g = w.gt[-1]
        err = math.hypot(p.x - g[1], p.y - g[2])
        print(f'      AMCL estimate is {err:.2f} m from the real robot')
        return None if err < 0.3 else f'AMCL thinks the robot is {err:.2f} m from where it really is.'
    return nav_level(w, NE_ROOM, 'Is the robot localized? Compare the laser with the map in RViz.',
                     extra=amcl_ok)


def level_21(w):
    return nav_level(w, NE_ROOM, 'Look at the costmaps in RViz around the doorways.')


def level_22(w):
    return nav_level(w, (5.5, -1.0, 1.57), 'Watch how the robot moves (or does not) near the goal.')


def level_24(w):
    return nav_level(w, (6.8, -0.9, 0.0), 'Look at the local costmap in RViz near the box.',
                     world='dojo_rooms_obstacle')


def level_23(w):
    return nav_level(w, NE_ROOM, 'Nav2 plans a path, but does the robot ever move?')


def level_25(w):
    return nav_level(w, NE_ROOM, 'Is every Nav2 server active? Read the bt_navigator messages.')


CHECKPOINTS = [(5.5, -1.5), (6.0, 3.0), (0.5, 3.0), (0.0, -1.5)]


def level_26(w):
    if not w.wait_gt():
        return fail(SIM_DOWN)
    state = {'seen_patrol': False, 'gone_since': None}

    def finished(n):
        if all(visited(n.gt, c, 0.4) for c in CHECKPOINTS):
            return True
        names = [x for x, _ in n.get_node_names_and_namespaces()]
        if 'basic_navigator' in names:
            state['seen_patrol'] = True
            state['gone_since'] = None
        elif state['seen_patrol']:
            state['gone_since'] = state['gone_since'] or time.monotonic()
            return time.monotonic() - state['gone_since'] > 5.0
        return False

    t_last = [0.0]

    def check(n):
        if time.monotonic() - t_last[0] < 2.0:
            return all(visited(n.gt, c, 0.4) for c in CHECKPOINTS)
        t_last[0] = time.monotonic()
        return finished(n)
    w.spin_for(420.0, check)
    hit = [c for c in CHECKPOINTS if visited(w.gt, c, 0.4)]
    print(f'      checkpoints really visited: {len(hit)}/4 {hit}')
    if len(hit) == 4:
        return ok('the patrol visited all four rooms.')
    if state['seen_patrol'] and state['gone_since']:
        return fail(f'the patrol script finished after visiting only {len(hit)}/4 checkpoints.')
    return fail(f'only {len(hit)}/4 checkpoints visited in 7 minutes.')


LEVELS = {'07': level_07, '08': level_08, '09': level_09,
          '10': level_10, '11': level_11, '12': level_12,
          '13': level_13, '14': level_14, '15': level_15, '16': level_16,
          '17': level_17, '18': level_18, '19': level_19, '20': level_20,
          '21': level_21, '22': level_22, '23': level_23, '24': level_24,
          '25': level_25, '26': level_26}


def run(lvl):
    w = SimWatcher()
    try:
        return LEVELS[lvl](w)
    finally:
        w.destroy_node()
