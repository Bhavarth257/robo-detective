#!/usr/bin/env python3
"""Generate Gazebo Fortress worlds + matching ground-truth occupancy maps.

Every world is described once as a list of axis-aligned boxes (walls and
furniture). From that single description we write:
  worlds/<name>.sdf   - the Gazebo world
  maps/<name>.pgm/.yaml - a perfect 0.05 m occupancy map (for Nav2 + graders)

Run:  python3 tools/gen_worlds.py   (from the dojo_sim package directory)
"""
import os

import numpy as np

RES = 0.05
WALL_T = 0.15
WALL_H = 0.5
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)


def wall(x0, y0, x1, y1, t=WALL_T):
    """Wall segment between two points (axis aligned)."""
    if abs(y1 - y0) < 1e-9:  # horizontal
        return ((x0 + x1) / 2, y0, abs(x1 - x0) + t, t)
    return (x0, (y0 + y1) / 2, t, abs(y1 - y0) + t)


def room(x0, y0, x1, y1):
    return [wall(x0, y0, x1, y0), wall(x0, y1, x1, y1),
            wall(x0, y0, x0, y1), wall(x1, y0, x1, y1)]


def box(cx, cy, sx, sy):
    return (cx, cy, sx, sy)


# ------------------------------------------------------------------ worlds
WORLDS = {}

# Tier 2: a simple room. Robot spawns at (0,0) facing +x; wall ahead at x=3.5
WORLDS['dojo_box'] = dict(
    bounds=(-1.0, -1.5, 3.5, 1.5),
    boxes=room(-1.0, -1.5, 3.5, 1.5) + [box(1.5, 1.05, 0.4, 0.4), box(0.5, -1.05, 0.6, 0.3)])

# Tiers 3/4: a 4-room house, doors 1.0 m wide. Robot spawns at (0,0).
rooms = room(-2.0, -3.0, 8.0, 5.0)
rooms += [wall(3.0, -3.0, 3.0, -1.5), wall(3.0, -0.5, 3.0, 2.5), wall(3.0, 3.5, 3.0, 5.0)]
rooms += [wall(-2.0, 1.0, 0.0, 1.0), wall(1.0, 1.0, 5.0, 1.0), wall(6.0, 1.0, 8.0, 1.0)]
rooms += [box(-1.0, -2.2, 0.8, 0.8),      # table SW
          box(6.5, -2.4, 1.6, 0.4),       # shelf SE
          box(7.2, 0.0, 0.6, 0.6),        # crate SE
          box(6.8, 4.2, 0.8, 0.8),        # sofa NE
          box(-1.2, 4.3, 1.0, 0.5),       # desk NW
          box(1.8, 2.2, 0.4, 0.4)]        # plant NW
WORLDS['dojo_rooms'] = dict(bounds=(-2.0, -3.0, 8.0, 5.0), boxes=rooms)

# Same house plus a box that is NOT on the map (for costmap levels)
WORLDS['dojo_rooms_obstacle'] = dict(bounds=(-2.0, -3.0, 8.0, 5.0),
                                     boxes=rooms + [box(5.5, -0.9, 0.5, 0.5)])

# Tier 3: big open warehouse with shelf rows
wh = room(-1.5, -4.0, 8.5, 4.0)
for y in (2.0, -2.0):
    wh += [box(2.0, y, 2.0, 0.4), box(4.6, y, 2.0, 0.4)]
wh += [box(7.2, -3.3, 0.8, 0.8), box(-0.8, -3.3, 0.6, 0.6)]
WORLDS['dojo_warehouse'] = dict(bounds=(-1.5, -4.0, 8.5, 4.0), boxes=wh)

# Tier 3: office loop - a corridor around a central block
off = room(-1.0, -1.0, 7.0, 4.5)
off += room(1.0, 1.0, 5.0, 2.5)
off += [box(2.0, -0.85, 0.3, 0.3), box(6.85, 1.8, 0.3, 0.3), box(3.5, 4.35, 0.6, 0.3), box(-0.85, 2.5, 0.3, 0.8)]
WORLDS['dojo_office'] = dict(bounds=(-1.0, -1.0, 7.0, 4.5), boxes=off)


# ------------------------------------------------------------------ writers
SDF_HEAD = """<?xml version="1.0"?>
<sdf version="1.8">
  <world name="{name}">
    <physics name="4ms" type="ignored">
      <max_step_size>0.004</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>
    <plugin filename="ignition-gazebo-physics-system" name="ignition::gazebo::systems::Physics"/>
    <plugin filename="ignition-gazebo-user-commands-system" name="ignition::gazebo::systems::UserCommands"/>
    <plugin filename="ignition-gazebo-scene-broadcaster-system" name="ignition::gazebo::systems::SceneBroadcaster"/>
    <plugin filename="ignition-gazebo-sensors-system" name="ignition::gazebo::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>
    <plugin filename="ignition-gazebo-imu-system" name="ignition::gazebo::systems::Imu"/>
    <gui fullscreen="0">
      <camera name="user_camera"><pose>{camx} {camy} 9 0 1.2 1.5708</pose></camera>
    </gui>
    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.9 0.9 0.9 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.5 0.1 -0.9</direction>
    </light>
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision"><geometry><plane><normal>0 0 1</normal><size>100 100</size></plane></geometry></collision>
        <visual name="visual"><geometry><plane><normal>0 0 1</normal><size>100 100</size></plane></geometry>
          <material><ambient>0.8 0.8 0.8 1</ambient><diffuse>0.8 0.8 0.8 1</diffuse></material></visual>
      </link>
    </model>
    <model name="walls">
      <static>true</static>
"""

LINK = """      <link name="b{i}">
        <pose>{x:.3f} {y:.3f} {z:.3f} 0 0 0</pose>
        <collision name="c"><geometry><box><size>{sx:.3f} {sy:.3f} {h:.3f}</size></box></geometry></collision>
        <visual name="v"><geometry><box><size>{sx:.3f} {sy:.3f} {h:.3f}</size></box></geometry>
          <material><ambient>{c}</ambient><diffuse>{c}</diffuse></material></visual>
      </link>
"""

SDF_TAIL = """    </model>
  </world>
</sdf>
"""


def write_sdf(name, spec):
    x0, y0, x1, y1 = spec['bounds']
    out = [SDF_HEAD.format(name=name, camx=(x0 + x1) / 2, camy=y0 - 4.0)]
    for i, (cx, cy, sx, sy) in enumerate(spec['boxes']):
        is_wall = max(sx, sy) > 1.0 and min(sx, sy) <= WALL_T + 1e-6
        h = WALL_H if is_wall else 0.4
        col = '0.55 0.6 0.7 1' if is_wall else '0.8 0.5 0.2 1'
        out.append(LINK.format(i=i, x=cx, y=cy, z=h / 2, sx=sx, sy=sy, h=h, c=col))
    out.append(SDF_TAIL)
    with open(os.path.join(PKG, 'worlds', name + '.sdf'), 'w') as f:
        f.write(''.join(out))


def write_map(name, spec):
    x0, y0, x1, y1 = spec['bounds']
    margin = 0.5
    ox, oy = x0 - margin, y0 - margin
    w = int(round((x1 - x0 + 2 * margin) / RES))
    h = int(round((y1 - y0 + 2 * margin) / RES))
    img = np.full((h, w), 205, np.uint8)          # unknown outside
    xs = ox + (np.arange(w) + 0.5) * RES
    ys = oy + (np.arange(h) + 0.5) * RES
    X, Y = np.meshgrid(xs, ys)
    inside = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    img[inside] = 254                              # free inside the building
    for cx, cy, sx, sy in spec.get('map_boxes', spec['boxes']):
        occ = (np.abs(X - cx) <= sx / 2) & (np.abs(Y - cy) <= sy / 2)
        img[occ] = 0
    img = img[::-1]                                # PGM row 0 = top (max y)
    with open(os.path.join(PKG, 'maps', name + '.pgm'), 'wb') as f:
        f.write(b'P5\n%d %d\n255\n' % (w, h))
        f.write(img.tobytes())
    with open(os.path.join(PKG, 'maps', name + '.yaml'), 'w') as f:
        f.write(f'image: {name}.pgm\nmode: trinary\nresolution: {RES}\n'
                f'origin: [{ox:.3f}, {oy:.3f}, 0.0]\nnegate: 0\n'
                f'occupied_thresh: 0.65\nfree_thresh: 0.196\n')


if __name__ == '__main__':
    for n, s in WORLDS.items():
        write_sdf(n, s)
        write_map(n, s)
        print('wrote', n)
