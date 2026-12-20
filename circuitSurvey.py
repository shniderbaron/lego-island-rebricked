"""Generate a detached inspection camera from the local RacePath, without running the game.

trackSweep.txt contains filmtool's nine camera fields. The adjacent .vis file is
one native TRH visibility key per frame, with a shot and path label for inspection.
The camera does not drive the player, score laps, or fire the race's actor events.
"""
from argparse import ArgumentParser
from dataclasses import dataclass
from io import BytesIO
from math import ceil
from pathlib import Path
import re
import struct

import numpy as np

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent / 'GameData/LEGO/Scripts/Race/CARRACE.SI'


@dataclass
class Boundary:
    name: str
    edges: tuple
    vertices: np.ndarray
    triggers: list
    direction: np.ndarray


def race_path(source):
    """LegoPathController::Read for the RacePath object, little-endian MxCh."""
    data = source.read_bytes()
    marker = b'LegoPathPresenter\0\0\0\0\0RacePath\0'
    oid, = struct.unpack_from('<I', data, data.index(marker)+len(marker))
    chunks = []
    for match in re.finditer(b'MxCh', data):
        p = match.end()
        size, flags, obj, stamp, payload = struct.unpack_from('<IHiiI', data, p)
        if obj == oid and stamp == -1 and size > 14:
            chunks.append(data[p+18:p+18+min(payload, size-14)])
    f = BytesIO(b''.join(chunks))

    def read(fmt):
        packet = struct.Struct('<'+fmt)
        return packet.unpack(f.read(packet.size))

    def string():
        return f.read(read('B')[0]).decode('ascii')

    nt, nn, ne, nb = read('4H')
    if (nt, nn, ne, nb) != (9, 393, 574, 187):
        raise ValueError(f'Unexpected RacePath layout {(nt, nn, ne, nb)}')
    labels = [(string(), read('I')[0]) for _ in range(nt)]
    nodes = np.array([read('3f') for _ in range(nn)])
    edges, owners = [], []
    for _ in range(ne):
        flags, a, b = read('3H')
        owners.append(tuple(read('3H')[0] if flags & bit else None for bit in (4, 8)))
        length = read('4f')[-1]
        assert abs(np.linalg.norm(nodes[a]-nodes[b])-length) < .002
        edges.append(nodes[[a,b]])
    faces = []
    for i in range(nb):
        count = read('B')[0]
        ids = read(f'{count}H')
        read('2B')
        name = string()
        read(f'{4*count+8}f')  # normal, edge planes, bounding sphere
        calls = [read('HIf') for _ in range(read('B')[0])]
        direction = np.array(read('3f') if calls else (0,0,0))
        # LegoPathBoundary measures triggers from edge zero's CCW vertex.
        vertices = np.array([edges[k][owners[k].index(i)] for k in ids])
        faces.append(Boundary(name, ids, vertices,
                              [(labels[t][0],value,d) for t,value,d in calls], direction))
    assert len(f.read()) <= 1 and len({b.name for b in faces}) == nb
    return faces, np.array(edges), owners


# The same six transfers as LegoCarRaceActor::HandleJump and g_ctrlBoundariesNamesA.
# Each value is the takeoff and landing boundary, followed by the target edge slot.
JUMPS = [(21,23,2), (30,31,1), (39,40,2), (91,92,2), (99,100,2), (112,113,2)]


def survey(source, spacing=1.85, hour=11.5, height=1.12):
    if not (0 < spacing <= 10 and 0 <= hour <= 24 and .2 <= height <= 5):
        raise ValueError('Check survey spacing, hour and camera height')
    faces, edges, owners = race_path(source)
    mid = edges.mean(axis=1)
    lookup = {f.name:i for i,f in enumerate(faces)}

    def zone(number):
        return lookup[f'EDG03_{number:02d}']

    # Directed traversal of shared portals, with a centre lane over the bridge.
    adj = [{j:k for k in f.edges for j in owners[k] if j is not None and j != i}
           for i,f in enumerate(faces)]
    start = lookup['INT62']
    choices = {start:zone(3), zone(771):zone(773), zone(773):zone(77),
               zone(77):zone(776), zone(776):zone(770), zone(770):zone(80)}
    jumps = {zone(a):(zone(b),slot) for a,b,slot in JUMPS}
    key = 0
    points, keys, labels, covered = [], [], [], set()
    extras = []

    def emit(p, tag, visibility):
        points.append(p)
        keys.append(visibility)
        labels.append(tag)

    def segment(a, b, face, jump=False):
        nonlocal key
        length = np.linalg.norm(b-a)
        assert length > .01
        n = max(1, ceil(length/spacing))
        events = sorted((d, v) for name,v,d in face.triggers if name == 'TRH')
        for i in range(n):
            t = (i+.5)/n
            p = a+(b-a)*t
            if jump:
                # Approximate the game's spline with level entry and exit tangents.
                p[1] = a[1]+(b[1]-a[1])*t*t*(3-2*t)
            for d, v in events:
                if np.dot(p-face.vertices[0], face.direction) >= d:
                    key = v
            emit(p, ('jump-' if jump else '')+face.name, key)
        for d, v in events:
            key = v

    prev, cur = start, zone(3)
    while cur not in covered:
        covered.add(cur)
        face = faces[cur]
        src = mid[adj[cur][prev]]
        if cur in jumps:
            landing, slot = jumps[cur]
            dst = mid[face.edges[2]]
            segment(src, dst, face)
            # There are very short overrun strips beyond the ramp and several
            # boundaries tucked under the jump. Inspect them separately below.
            target = mid[faces[landing].edges[slot]]
            segment(dst, target, faces[landing], jump=True)
            direction = (target-dst)/np.linalg.norm(target-dst)
            for end, neighbor in [(cur, prev), (landing,next(j for j,k in adj[landing].items()
                                                           if k == faces[landing].edges[slot]))]:
                while len(adj[end]) == 2:
                    neighbor, end = end, next(j for j in adj[end] if j != neighbor)
                    extras.append((end, direction, key))
            covered.add(landing)
            prev, cur = landing, next(j for j,k in adj[landing].items() if k == faces[landing].edges[slot])
            continue
        options = [j for j in adj[cur] if j != prev]
        nxt = choices[cur] if cur in choices else options[0]
        assert nxt in options and (len(options) == 1 or cur in choices)
        segment(src, mid[adj[cur][nxt]], face)
        prev, cur = cur, nxt
    assert cur == zone(3) and prev == start and len(covered) == 168
    assert set(keys) == {v for f in faces for tag,v,d in f.triggers if tag == 'TRH'}

    count = len(points)
    path = np.array(points+[points[0]])
    distances = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]

    def at(s):
        return np.array([np.interp(s%distances[-1],distances,c) for c in path.T])

    rows = []
    lift = np.array([0.,height,0.])
    for i,d in enumerate(distances[:-1]):
        pos = path[i]+lift
        target = at(d+4.6)+lift-[0,.12,0]
        rows.append((*pos,*target,1.58,i/30,hour))

    def cut(pos, target, label, visibility, lens=1.52):
        rows.append((*pos,*target,lens,len(rows)/30,hour))
        labels.append(label)
        keys.append(visibility)

    # Inspect both outside lane apertures beside the main crossing.
    for number in (772, 775, 774, 777):
        extras.append((zone(number),np.array([0.,0.,-1.]),85))
    for j, direction, visibility in extras:
        assert j not in covered
        covered.add(j)
        center = faces[j].vertices.mean(axis=0)
        cut(center+lift,center+lift+4*direction-[0,.30,0],'detail-'+faces[j].name,visibility)
    assert covered == set(range(len(faces)))
    cut((-19.92,3.2,6.52),(-15.42,2.08,10.49),'grandstand',0)
    cut((-11.22,3.,6.07),(-14.2,2.81,11.3),'seats',0)
    cut((-22,6.53,2.3),(-10,1.52,8),'grid',0)
    # Three-quarter views across the wide reaches, from the track itself.
    for number,side in [(34,1),(56,-1),(79,1),(87,-1),(103,1),(140,-1)]:
        tag = faces[zone(number)].name
        candidates = [i for i,n in enumerate(labels[:count]) if n == tag]
        idx = candidates[len(candidates)//2]
        p = path[idx]
        fwd = at(distances[idx]+4.6)-p
        across = np.array([fwd[2],0.,-fwd[0]])
        cut(p+lift, p+lift+fwd+across*side,'edge-'+tag,keys[idx])
    rows = np.array(rows)
    assert len(rows) == len(keys) == len(labels) and np.isfinite(rows).all()
    assert np.min(np.linalg.norm(rows[:,[0,2]]-rows[:,[3,5]],axis=1)) > .05
    return rows, list(zip(keys,labels)), count, distances[-1]


if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('--source',type=Path,default=DEFAULT)
    args.add_argument('--output',type=Path,default=HERE/'film/trackSweep.txt')
    args.add_argument('--spacing',type=float,default=1.85)
    args.add_argument('--hour',type=float,default=11.5)
    args.add_argument('--height',type=float,default=1.12)
    a = args.parse_args()
    rows, index, count, distance = survey(a.source,a.spacing,a.hour,a.height)
    np.savetxt(a.output,rows,fmt='%.6f')
    Path(str(a.output)+'.vis').write_text(''.join(f'{k} {name}\n' for k,name in index),encoding='ascii')
    print(f'{count} frames over {distance:.1f} units + {len(rows)-count} details, '
          f'{len(rows)} total @ 30fps. 187/187 path boundaries, 6 launches, '
          f'{len(set(k for k,_ in index))} visibility states.')
