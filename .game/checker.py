#!/usr/bin/env python3
"""Behavioural grader for Robo Detective.

Watches the simulation from the outside (like a test engineer would) and decides
whether the level's robot now does what it is supposed to do. It never looks at
your source code.
"""
import math
import os
import sys
import time

import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
from rcl_interfaces.srv import GetParameters


class Watcher(Node):

    def __init__(self):
        super().__init__('dojo_grader')
        self.samples = []  # (t, x, y, theta)
        self.t0 = time.monotonic()
        self.create_subscription(Pose, '/turtle1/pose', self.on_pose, 50)

    def on_pose(self, p):
        self.samples.append((time.monotonic() - self.t0, p.x, p.y, p.theta))

    def spin_for(self, seconds, stop_when=None):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            rclpy.spin_once(self, timeout_sec=0.05)
            if stop_when and stop_when(self):
                return True
        return False

    def get_params(self, node_name, names):
        cli = self.create_client(GetParameters, f'{node_name}/get_parameters')
        if not cli.wait_for_service(timeout_sec=3.0):
            return None
        fut = cli.call_async(GetParameters.Request(names=names))
        rclpy.spin_until_future_complete(self, fut, timeout_sec=3.0)
        if not fut.done() or fut.result() is None:
            return None
        out = {}
        for n, v in zip(names, fut.result().values):
            out[n] = {1: v.bool_value, 2: v.integer_value, 3: v.double_value,
                      4: v.string_value}.get(v.type)
        return out


# ---------------------------------------------------------------- helpers
def path_length(s, t_from=0.0):
    pts = [(x, y) for t, x, y, _ in s if t >= t_from]
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def total_rotation(s):
    th = [p[3] for p in s]
    return sum(abs(math.atan2(math.sin(b - a), math.cos(b - a))) for a, b in zip(th, th[1:]))


def visited(s, pt, tol):
    return any(math.hypot(x - pt[0], y - pt[1]) < tol for _, x, y, _ in s)


def wait_for_pose(w, secs=15.0):
    w.spin_for(secs, stop_when=lambda n: len(n.samples) > 0)
    return bool(w.samples)


def fail(msg):
    print(f'FAIL: {msg}')
    return False


def ok(msg):
    print(f'PASS: {msg}')
    return True


# ---------------------------------------------------------------- levels
def level_01(w):
    if not wait_for_pose(w):
        return fail('turtlesim never published /turtle1/pose (did the launch file start?)')
    w.spin_for(14.0)
    s = w.samples
    dist, rot = path_length(s), total_rotation(s)
    if dist < 4.0:
        return fail(f'turtle only travelled {dist:.2f} units in 14 s - it should be patrolling.')
    if rot < 2.5:
        return fail('turtle moves but never turns corners.')
    return ok(f'turtle patrolled {dist:.1f} units and turned {math.degrees(rot):.0f} deg.')


SQUARE = [(8.5, 2.5), (8.5, 8.5), (2.5, 8.5), (2.5, 2.5)]


def level_02(w):
    if not wait_for_pose(w):
        return fail('turtlesim never published /turtle1/pose')
    done = w.spin_for(45.0, stop_when=lambda n: all(visited(n.samples, p, 0.45) for p in SQUARE))
    if done:
        return ok('turtle visited all four corners of the patrol square.')
    hit = [p for p in SQUARE if visited(w.samples, p, 0.45)]
    if path_length(w.samples) < 0.5:
        return fail('turtle never moved.')
    return fail(f'turtle reached only {len(hit)}/4 corners of the patrol square in 45 s.')


def hexagon():
    return [(5.544 + 3 * math.cos(math.pi * k / 3), 5.544 + 3 * math.sin(math.pi * k / 3))
            for k in range(6)]


def level_03(w):
    if not wait_for_pose(w):
        return fail('turtlesim never published /turtle1/pose')
    verts = hexagon()
    order = verts[1:] + verts[:1]   # one full lap ending back at vertex 0

    def lap_done(n):
        i = 0
        for _, x, y, _ in n.samples:
            if i < len(order) and math.hypot(x - order[i][0], y - order[i][1]) < 0.3:
                i += 1
        return i == len(order) and visited(n.samples, verts[0], 0.3)

    finished = w.spin_for(70.0, stop_when=lap_done)
    rot = total_rotation(w.samples)
    if not finished:
        return fail('turtle did not complete one lap of the hexagon in 70 s.')
    # One clean lap = initial alignment (<180) + 6 x 60 deg corners.
    if rot > math.radians(560):
        return fail(f'lap completed, but the turtle spun {math.degrees(rot):.0f} deg in total. '
                    'A clean hexagon lap needs far less than that.')
    return ok(f'clean hexagon lap, total rotation {math.degrees(rot):.0f} deg.')


def level_04(w):
    if not wait_for_pose(w):
        return fail('turtlesim never published /turtle1/pose')
    x0, y0 = w.samples[0][1], w.samples[0][2]
    w.spin_for(22.0)
    ext = max(math.hypot(x - x0, y - y0) for _, x, y, _ in w.samples)
    names = [n for n, ns in w.get_node_names_and_namespaces() if 'spiral' in n]
    if not names:
        return fail('spiral node is not running (did it crash?).')
    params = w.get_params('/' + names[0], ['linear_speed', 'growth_rate', 'pen_r', 'pen_width'])
    if ext < 3.0:
        return fail(f'turtle stayed within {ext:.2f} units of the start - no growing spiral.')
    want = {'linear_speed': 0.5, 'growth_rate': 0.25, 'pen_r': 255, 'pen_width': 4}
    if params is None:
        return fail('could not read the spiral node parameters.')
    bad = [k for k, v in want.items() if params.get(k) is None or abs(params[k] - v) > 1e-6]
    if bad:
        return fail(f'spiral grows, but these parameters do not match config/spiral.yaml: {bad}')
    return ok(f'spiral reached radius {ext:.1f} with the configured parameters.')


def lawn_points():
    pts, y, ltr = [], 1.5, True
    while y <= 9.5 + 1e-6:
        xs = (1.5, 9.5) if ltr else (9.5, 1.5)
        pts += [(xs[0], y), (xs[1], y)]
        y += 2.0
        ltr = not ltr
    return pts


def level_05(w):
    if not wait_for_pose(w):
        return fail('turtlesim never published /turtle1/pose (did the launch file start?)')
    pts = lawn_points()
    done = w.spin_for(60.0, stop_when=lambda n: all(visited(n.samples, p, 0.35) for p in pts))
    if done:
        return ok('the whole lawn was mowed.')
    n = sum(visited(w.samples, p, 0.35) for p in pts)
    if path_length(w.samples) < 0.5:
        return fail('turtle never moved.')
    return fail(f'mower only reached {n}/{len(pts)} row ends in 60 s.')


def level_06(w):
    if not wait_for_pose(w):
        return fail('turtlesim never published /turtle1/pose')
    w.spin_for(30.0)
    total = path_length(w.samples)
    late = path_length(w.samples, t_from=w.samples[-1][0] - 6.0)
    if total < 3.0:
        return fail('turtle barely moved.')
    if late < 3.0:
        return fail(f'turtle travelled {total:.1f} units, then froze. It should bounce forever.')
    return ok(f'turtle still bouncing after 30 s ({total:.1f} units travelled).')


LEVELS = {'01': level_01, '02': level_02, '03': level_03,
          '04': level_04, '05': level_05, '06': level_06}


def main():
    lvl = sys.argv[1]
    rclpy.init()
    try:
        if lvl in LEVELS:
            w = Watcher()
            try:
                passed = LEVELS[lvl](w)
            finally:
                w.destroy_node()
        else:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import checker_adv
            passed = checker_adv.run(lvl)
    finally:
        rclpy.try_shutdown()
    sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
