"""Assembled dune buggy for the garage and its miniature signs."""
from functools import lru_cache
from math import cos, sin
import os
from pathlib import Path
import re
import struct

import numpy as np


@lru_cache(maxsize=1)
def _model(path):
    from policecanopy import parts, prints

    # The split DUNEBUGY model record in the build script contains the
    # finished car, including the pennant, light bar and printed bonnet.
    data = path.read_bytes()
    chunks = []
    for marker in re.finditer(b'MxCh', data):
        off = marker.end()
        if off + 18 > len(data):
            continue
        size, _, action, time, _ = struct.unpack_from('<IHiiI', data, off)
        if action == 64 and time == -1:
            chunks.append(data[off + 18:off + 4 + size])
    model = b''.join(chunks)
    if model[24:32] != b'DUNEBUGY' or model[:4] != struct.pack('<I', 19):
        raise ValueError('Missing DUNEBUGY model v19 in DUNECAR.SI')
    return parts(model, 'dunebugy'), prints(model)


def _wheels(emit, tread):
    # Revolve the native 12-sided tyres and deep cup hubs at their original
    # axle stations. Round over the rubber shoulders, keep the hub lip crisp.
    n = 40
    theta = np.arange(n) * (2 * np.pi / n)
    radial = np.column_stack((np.zeros(n), np.cos(theta), np.sin(theta)))
    strip = np.arange(n)
    nxt = (strip + 1) % n
    faces = np.column_stack((strip, nxt, strip+n, nxt, nxt+n, strip+n)).reshape(-1, 3)
    for side in (-1, 1):
        axis = np.array([side, 0., 0.])
        for z in (-.739, .828):
            center = np.array([0., .40625, z])
            def profile(color, points):
                prev = None
                for x, radius, nx, nr in points:
                    p = center + axis * x + radial * radius
                    normal = axis * nx + radial * nr
                    if prev is not None:
                        idx = faces if radius and r else faces[1::2] if radius else faces[::2]
                        emit(color, np.vstack((prev, p)), np.vstack((last, normal)), idx[:, ::side])
                    prev, last, r = p, normal, radius
            profile('171c24', [(.344, .0, -1, 0), (.344, .376, -1, 0),
                               (.353, .398, -.707, .707), (.375, .402, 0, 1),
                               (.813, .402, 0, 1), (.835, .398, .707, .707),
                               (.844, .376, 1, 0), (.844, .21875, 1, 0)])
            # Shoulder blocks follow the turned profile. Recess them into
            # the rubber, leaving a fine ridge on the tread.
            if tread:
                for j in range(16):
                    a = j * np.pi / 8
                    u = np.array([0., cos(a), sin(a)])
                    v = np.array([0., -sin(a), cos(a)])
                    footprint = [(x, t) for x, t in ((.37,-.04),(.79,-.04),(.82,-.025),
                                 (.82,.025),(.79,.04),(.37,.04))]
                    pts = [center+axis*x+u*r+v*t for r in (.395,.40625) for x,t in footprint]
                    top = [(6,i-1,i) for i in range(8,12)]
                    for i in range(6):
                        h = (i+1)%6
                        top.extend(((i,h,i+6),(h,h+6,i+6)))
                    emit('202530', np.array(pts), np.tile(u,(12,1)), np.array(top)[:,::side])
            profile('f5f7fa', [(.844, .21875, 1, 0), (.844, .1875, 1, 0)])
            profile('dae2e9', [(.844, .1875, 0, -1), (.625, .1875, 0, -1)])
            profile('e8edf3', [(.625, .1875, 1, 0), (.625, 0, 1, 0)])


def buggy(g, k=1, *, white=False, pitch=0.):
    """Place the buggy at its axle midpoint. Positive pitch lowers the nose."""
    root = Path(os.getenv('ISLAND_SOURCE', '../GameData')).resolve()
    groups, artwork = _model(root / 'LEGO/Scripts/Build/DUNECAR.SI')
    m = g.kit
    yaw = np.array([[g.c, 0, -g.s], [0, 1, 0], [g.s, 0, g.c]])
    c, s = cos(pitch), sin(pitch)
    basis = yaw @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    axle = np.array([0., .40625, .0445])
    origin = np.array([g.x - 320, 196 - g.y, 680 - g.z])
    def emit(color, pos, normals, faces, tex='', uv=None):
        # The build emblem is a cast silver miniature with a red pennant.
        # Preserve light/dark separation between the mouldings and tyres.
        if white:
            tex = ''
            color = {'171c24': '868e95', '1047ad': 'a9b5bc', 'ffbf0a': 'f8fbfd',
                     'dd101a': 'c8d1d6', 'ed1018': 'ff1013'}.get(color, color)
        mat = 16 * m.key
        if tex:
            mat += 14
            m.portraitTextures[color, mat] = artwork[tex]
            pos = pos + normals * .004
        xyz = (pos - axle) @ basis * (34 * k) + origin
        if white:
            # Compress the casting onto its back plate, keeping the original
            # lens projection and normals so the relief reads during a pan.
            depth = 667 + (xyz[:, 2] - origin[2]) * .14
            xyz *= (depth / xyz[:, 2])[:, None]
        v = np.column_stack((xyz, normals @ basis, uv if tex else np.zeros((len(pos), 2))))
        m.batch[color, mat].extend(v[faces])

    paint = {'212121':'171c24', '00548c':'1047ad', '828282':'aab5c4',
             'cb1220':'dd101a', 'eca700':'ffbf0a', 'fafafa':'f5f7fa',
             '920000':'f5f7fa' if white else 'dd101a'}
    for name, tex, col, pos, normals, uv, ix in groups:
        if name == 'lego black' or 'dbbkxl' in name or 'dbfrxl' in name:
            continue
        faces = ix.reshape(-1, 3)
        if name == 'lego black flat':
            # The tyre end caps share a group with the black chassis plates.
            faces = faces[(np.abs(pos[faces, 0]) < .34).all(1)]
        color = paint.get(col, col)
        if 'dbflag' in name:
            color = 'ed1018' if white else 'ffbc06'
        emit(color, pos, normals, faces, tex, uv)
    _wheels(emit, tread=not white)


def calendar_car(m):
    """The small red and white hill-climber on the garage calendar."""
    from roomKit import Kit
    from roomSpace import Space
    from buildKit import axle, boss, ring
    red, white, rubber = 'db1721', 'f9faf6', '171c24'

    # Two clouds over the ochre hillside inside the 72 x 40 inset.
    for x, y, w, h in ((29, 32, 7, 3.5), (33, 30, 4.6, 4.6), (38, 33, 4, 2.5),
                       (79, 38, 7, 2.2), (86, 36, 4.5, 4.1)):
        m.disc(x, y, 5.9 + .01 * (x - 20), w, h, 'eaf6fb')
    m.poly([(x, y, 6.15) for x,y in ((21,55),(21,48),(27,45),(34,46),(52,55))], 'd6975a')
    m.poly([(x, y, 6.15) for x,y in ((54,55),(69,52),(87,55))], 'cd8547')

    # Model side-on, then tilt the entire assembly to the calendar's incline.
    g = Space(Kit(), 320, 196)
    g.block(-13,-6,14,-3.4,2,red,4,.35)
    g.block(-9,-9,9,-6,2.2,white,4.4,.3)
    for x in (-11.5,11.5):
        g.block(x-5,-9.6,x+5,-7.3,3.9,red,7.8,.55)
        g.stud(x-2,-10.5,1,1.6,red)
        g.stud(x+2,-10.5,1,1.6,red)
        ring(g,x,0,5,6.45,3.8,rubber,4,28)
        boss(g,x,0,4.7,3.95,3.95,white)
    axle(g,-6,-8,-1.6,-12.5,0,.9,red)
    axle(g,-2.7,-13.4,-.6,-11.5,1,.8,rubber)
    g.block(1.4,-15.5,7.7,-9,1.8,red,3.6,.65)
    axle(g,5,-14,2,-12,2.4,1.2,rubber)
    axle(g,2,-12,-1.5,-12.5,2.4,1.1,rubber)
    ring(g,-1.5,-12.5,3.7,1.45,.6,'ffce13',2,14)
    axle(g,7,-12,9,-12,0,.9,'ffce13')
    g.poly([(9,-14,0),(15,-12.5,0),(9,-11,0)],'135bc7')
    # Domed red helmet, smoked visor and pivot.
    boss(g,4.4,-18.65,3.3,4.05,3.95,red)
    g.block(.2,-20.25,4.6,-17.2,3.7,'273753',2.2,.86)
    boss(g,4.4,-18.65,4,.69,.69,'7b1220')

    # Shallow moulded relief. All points project from the same wall plane
    # and remain within its border when the camera pans across the desk.
    c, s = cos(.30), sin(.30)
    rotation = np.array([[c,-s,0],[s,c,0],[0,0,1]])
    center = np.array([55.4-320,196-42.5,680.])
    scale = np.exp(-8/680)
    for (color, tag), batch in g.kit.batch.items():
        v = np.array(batch)
        local = (v[:,:,:3] - [0,0,680]) @ rotation
        v[:,:,:3] = scale * (local * [1,1,0] + center * (1 + local[:,:,2:3] * (.28/680)))
        v[:,:,3:6] = v[:,:,3:6] @ rotation
        m.batch[color, tag + 16 * m.key].extend(v)
