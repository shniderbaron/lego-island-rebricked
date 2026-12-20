"""Police build bay aircraft rig. Geometry and prints come from the player's disc."""
from scenery import panel
from pathlib import Path
import os
import re
import struct

import numpy as np


# CHPTR faces +X, with Y up. The extra .24 puts the original seat under
# the old shot's blocking while keeping the pad centred under both runners.
FORWARD = .24
CENTER = .151382
AXES = np.array(((0., 0., -1.), (0., 1., 0.), (1., 0., 0.)))
OFFSET = np.array((-CENTER, 0., -FORWARD))


def assembled_model():
    """Join the split Chptr_Model record from Helicopter_Actor, not its build animation."""
    root = Path(os.getenv('ISLAND_SOURCE', '../GameData'))
    data = (root / 'LEGO/Scripts/Build/COPTER.SI').read_bytes()
    chunks = []
    for marker in re.finditer(b'MxCh', data):
        off = marker.end()
        size, _, action, timestamp, _ = struct.unpack_from('<IHiiI', data, off)
        if action == 150 and timestamp == -1:
            chunks.append(data[off + 18:off + 4 + size])
    model = b''.join(chunks)
    if model[24:29] != b'CHPTR' or struct.unpack_from('<I', model)[0] != 19:
        raise ValueError('Missing Chptr_Model v19 in COPTER.SI')
    return model


def prints(blob):
    # Embedded indexed artwork, including the original red stripe and lettering.
    off = struct.unpack_from('<I', blob, 4)[0]
    count, _ = struct.unpack_from('<II', blob, off)
    off += 8
    result = {}
    for _ in range(count):
        n = struct.unpack_from('<I', blob, off)[0]
        off += 4
        name = blob[off:off+n].decode('ascii').lower()
        off += n
        w, h, colors = struct.unpack_from('<III', blob, off)
        off += 12
        palette = np.frombuffer(blob, 'u1', colors*3, off).reshape(-1, 3)
        off += 3*colors
        pixels = np.frombuffer(blob, 'u1', w*h, off)
        off += w*h
        rgba = np.full((w*h, 4), 255, dtype='u1')
        rgba[:, :3] = palette[pixels]
        result[name] = (w, h, rgba.tobytes())
    return result


def parts(blob, key):
    # Highest authored LOD, preserving the split normal and UV indices of
    # LegoLOD::Read. In particular the lower two models lack the bubble.
    off = blob.index(key.encode()) + len(key)
    def take(fmt):
        nonlocal off
        f = struct.Struct('<' + fmt)
        r = f.unpack_from(blob, off)
        off += f.size
        return r if len(r) > 1 else r[0]

    def array(fmt, size):
        nonlocal off
        r = np.frombuffer(blob, fmt, size, off)
        off += r.nbytes
        return r

    def string():
        return take(str(take('I')) + 's').decode('ascii').lower()

    off += 45
    levels, end = take('II')
    for _ in range(levels):
        _, n, npos, ns, nuv = take('IIHHI')
        vertices = array('<f4', npos*3).reshape(-1, 3)
        normals = array('<f4', (ns >> 1)*3).reshape(-1, 3)
        uv = array('<f4', nuv*2).reshape(-1, 2)
        lod = []
        for _ in range(n):
            faces, nv = take('HH')
            ix = array('<u4', faces*3)
            emit = ix >> 31 != 0
            assert emit.sum() == nv
            refs = np.where(emit, emit.cumsum()-1, ix & 65535)
            pos = vertices[ix[emit] & 65535]
            nor = normals[(ix[emit] >> 16) & 32767]
            coords = uv[array('<u4', faces*3)[emit]] if take('I') else np.zeros((nv, 2))
            color = take('11s')
            tex, name = string(), string()
            lod.append((name, tex, color[:3].hex(), pos, nor, coords, refs))
    assert off == end
    return lod


def shell_normals(pos, ix):
    # Average by corner angle, not triangle area. Long panes would otherwise
    # completely flatten the normals on the small rounded corners.
    p = pos[ix].reshape(-1, 3, 3)
    def unit(a):
        return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1.e-10)
    u, v = unit(np.roll(p, -1, 1)-p), unit(np.roll(p, 1, 1)-p)
    weight = np.arccos(np.clip((u*v).sum(2), -1., 1.))
    _, ids = np.unique(pos.round(4), axis=0, return_inverse=True)
    ids = ids.reshape(-1)
    totals = np.zeros_like(pos)
    np.add.at(totals, ids[ix], (unit(np.cross(u,v))*weight[...,None]).reshape(-1,3))
    return unit(totals[ids])


def register_aircraft(G):
    model = assembled_model()
    ink = prints(model)
    def pivot(part):
        p = struct.unpack_from('<3f', model, model.index(part) + len(part) + 6)
        return p @ AXES + OFFSET

    # Stock colours of the jail aircraft, rather than the paintable build
    # slots (most of which are black until the player picks a colour).
    palette = {'lego black':'151822', 'lego blue':'0949a5', 'lego blue clr':'144caa',
               'lego green clr':'18b949', 'lego lt grey':'a7afbd', 'lego white':'f7faff',
               'lego red clr':'ee1521', 'lego ylw clr':'ffcd21', 'chdish':'c4cad4',
               'chmot':'151822','chseat':'f1f4f8','chstut':'f8fbff','chwind':'14243c',
               'chblad':'12151c'}
    tail = np.array((-3.75, 1.813, .401))
    def add(key, tex, col, p, normal, uv, ix):
        if not len(ix): return
        data = np.column_stack((p, normal, uv))
        img = ink[tex] if tex else (0, 0, b'')
        G['~'+key].append((tex, bytes.fromhex(col+'ff'), data, ix, np.eye(4), img))

    for key, label in [('chtrbody','helicopter'), ('chtrblad','blades'), ('chtrshld','heliDoor')]:
        for name, tex, color, pos, normal, uv, ix in parts(model, key):
            if tex:
                # The nose print uses a second UV repeat and is mounted
                # flush on the canopy. Give all three stickers a real offset.
                color = 'ffffff'
                uv = np.clip(uv - (1 if tex == 'chwind.gif' else 0), 0., 1.)
                pos += normal*.004
            elif key == 'chtrshld':
                # Keep a single curved outer face to avoid stacking glass
                # alpha on top of itself through the full thickness.
                color = '74d9ff'
                tri = pos[ix].reshape(-1, 3, 3)
                n = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0])
                outer = (n*(tri.mean(1)-[0,-1,0])).sum(1) > 0
                ix = ix.reshape(-1,3)[outer].reshape(-1)
                normal = shell_normals(pos, ix)
            else:
                part = name[8:] if name.startswith('indir-') else name
                color = next((value for prefix,value in reversed(list(palette.items()))
                              if part.startswith(prefix)), '151822' if name.startswith('indir-') else color)

            if key == 'chtrbody':
                if name.startswith('lego lt grey'):
                    # Three-blade tail fan was baked into the stationary
                    # chassis. Separate only that assembly at its own bearing.
                    tr = ix.reshape(-1, 3)
                    fan = (pos[tr,0] < -3.15).all(1)
                    add('tailFan', tex, color, (pos-tail) @ AXES, normal @ AXES, uv, tr[fan].ravel())
                    ix = tr[~fan].ravel()
                if name in ('lego black', 'lego white', 'lego white flat'):
                    # The two native sticks tip towards the pilot at their
                    # ball joints. Slide the sockets forward by the depth
                    # of the new boot toe, but keep the two grips in place.
                    control = (pos[:,0] > .65) & (pos[:,0] < .91) & (pos[:,1] > .74)
                    pos[control,0] += .052 - .162*np.clip((pos[control,1]-.9375)/.46,0.,1.)
            add(label, tex, color, pos @ AXES + (OFFSET if key == 'chtrbody' else 0),
                normal @ AXES, uv, ix)
    return pivot(b'CHTRSHLD'), pivot(b'CHTRBLAD'), tail @ AXES + OFFSET

# Sixteen clutch pitches across. The tile faces and surrounding stud caps
# share one height so a skid, or a boot, can straddle both surfaces.
PAD_TOP=.181

def landingPad(box,stud,cyl,bar):
    from math import cos,sin,pi,hypot
    from scenery import spindle,I,V
    pitch=.3125
    gray,edge,gunmetal,white='afb5bd','868d97','333943','fbfdff'
    # Lower shoulder, edge lip and gently chamfered top on the round plate.
    spindle(gray,V((0,0,0)),I,
        [(0,0),(0,2.40),(.018,2.42),(.045,2.42),(.045,2.482),
         (.064,2.50),(.111,2.50),(.125,2.486),(.125,0)],128)
    def polar(r,t,y):
        return (r*cos(t),y,r*sin(t))
    def arc(col,r0,r1,a,b,lo,hi):
        # Flat radial end walls and a narrow parting line at each joint.
        for t,side in [(a,-1),(b,1)]:
            pts=[polar(r0,t,lo),polar(r1,t,lo),polar(r1,t,hi),polar(r0,t,hi)]
            panel(col,*pts[::side])
        for i in range(5):
            u=a+(b-a)*i/5;v=a+(b-a)*(i+1)/5
            for r,side in [(r0,-1),(r1,1)]:
                pts=[polar(r,u,lo),polar(r,u,hi),polar(r,v,hi),polar(r,v,lo)]
                panel(col,*pts[::side])
            panel(col,polar(r0,u,hi),polar(r0,v,hi),polar(r1,v,hi),polar(r1,u,hi))
    # Short rebates underneath the molded rim and one narrow course of
    # dark and medium gray curved pieces. Four inlaid amber marker lamps.
    for j in range(24):
        a=j*pi/12
        arc(edge,2.417,2.479,a-.103,a+.103,.002,.045)
        col=gunmetal if j//2%2==0 else edge
        arc(col,2.147,2.461,a-.129,a+.129,.124,.166)
        for d in [-1,1]:
            x,y,z=polar(2.304,a+.066*d,.166)
            if j%6==0 and d==1:
                cyl('202631',(x,y,z),(x,.19,z),.115,N=20)
                cyl('ffb419',(x,.19,z),(x,.211,z),.086,.073,N=20)
                cyl('ffe178',(x,.211,z),(x,.214,z),.057,N=20)
            else:stud(col,(x,y,z),.095,N=16)
    # Four tiles wide and five high. Omit the covered studs entirely,
    # including at the two ends of the cross stroke.
    tiles=[(x,z) for x in (-3,-1,1,3) for z in (-4,-2,0,2,4)
           if abs(x)==3 or z==0]
    for x,z in tiles:
        box('7e8794',(pitch*x,.134,pitch*z),(.619,.018,.619))
        box(white,(pitch*x,(.143+PAD_TOP)*.5,pitch*z),(.614,PAD_TOP-.143,.614))
    for j in range(-7,7):
        for k in range(-7,7):
            u,v=j+.5,k+.5
            if hypot(u,v)*pitch>2.043:continue
            if any(abs(u-x)<1 and abs(v-z)<1 for x,z in tiles):continue
            stud(gray,(u*pitch,.125,v*pitch),.1,N=18)
