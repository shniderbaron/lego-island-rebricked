"""Read-only validator for scene packs created by the Windows preview."""
from pathlib import Path
from argparse import ArgumentParser
import struct
import numpy as np


def require(ok, message):
    if not ok:
        raise ValueError(message)


def header(stream, fmt):
    return struct.unpack(fmt, stream.read(struct.calcsize(fmt)))


def floats(stream, count, label):
    data = np.fromfile(stream, dtype='<f4', count=count)
    require(len(data) == count and np.isfinite(data).all(), label + ' truncated or non-finite')
    return data


def verify(engine, rides=False):
    with (engine/'Island.bin').open('rb') as f:
        magic, batches = header(f, '<II')
        require(magic == 0x49534c45 and batches > 0, 'Island header')
        require(len(f.read(4*1024*1024)) == 4*1024*1024, 'Shore map')
        tris = 0
        for j in range(batches):
            size, mat, rgba, x, z, radius = header(f, '<II4sfff')
            require(size > 0 and size % 3 == 0 and radius >= 0 and np.isfinite([x,z,radius]).all(),
                    f'Island batch {j} bounds')
            floats(f, size*8, f'Island batch {j}')
            tris += size//3
        require(not f.read(1), 'Unexpected trailing scenery')
        print(f'{batches} scenery batches, {tris} triangles')

    with (engine/'Cast.bin').open('rb') as f:
        magic, images, meshes, tracks = header(f, '<4I')
        require(magic == 0x41435452 and min(images,meshes,tracks)>0, 'Cast header')
        for j in range(images):
            width,height = header(f, '<II')
            require(0 < width <= 16384 and 0 < height <= 16384 and
                    len(f.read(width*height*4)) == width*height*4, f'Texture {j}')
        names = set()
        mesh_names = []
        buggy_materials = set()
        for j in range(meshes):
            nv, ni, texture, rgba, name, paint = header(f, '<III4s32s48s')
            mesh_names.append(name.rstrip(b'\0'))
            names.add(mesh_names[-1])
            if mesh_names[-1] == b'~duneCab':
                buggy_materials.add((paint.rstrip(b'\0'), bool(texture)))
            require(texture <= images and nv > 0 and ni > 0 and ni%3 == 0, f'Mesh {j} {name!r}')
            vertices = floats(f, nv*8, f'Mesh {j}').reshape(-1,8)
            if rides and mesh_names[-1] == b'~duneHandle':
                # The turning yoke has to clear the stationary dash top
                # (1.050) at every yaw. Its hub is on a 0.011-high boss.
                require(vertices[:,1].min() >= .0609,
                        'Dune buggy steering yoke enters the dashboard')
            indices = np.fromfile(f, dtype='<u4', count=ni)
            require(len(indices) == ni and indices.max() < nv, f'Index outside mesh {j}')
        poses = 0
        ride_parts = {
            170:b'~bike', 171:b'~rubber', 172:b'~skate', 173:b'~rideFrame', 174:b'~rideFork',
            175:b'~motorFrame', 176:b'~motorFork', 177:b'~motorTire',
            178:b'~patrolPanel', 179:b'~patrolNeedle', 181:b'~patrolFuel',
            200:b'~duneCab', 201:b'~duneHandle', 202:b'~duneTire',
            203:b'~medicCab', 204:b'~towCab', 205:b'~truckWheel',
            206:b'~dashHorn', 207:b'~dashInfo', 208:b'~dashTank',
            209:b'~dashSpeed', 210:b'~dashRadio',
        }
        gradient = np.array([.187,.180]) / np.hypot(.187,.180)
        c, s = gradient
        slope = np.array([[1.,0,0],[0,c,-s],[0,s,c]])
        panel = [0,.9035,-.188] + np.array([0,.018,.034]) @ slope
        pivots = {
            171:[[0,.35,-.665],[0,.35,.783]],
            177:[[0,.269,-.806],[0,.269,.642]],
            178:[panel],
            179:[panel + np.array([-.098,-.039,-.010]) @ slope],
            181:[panel + np.array([.078,-.062,-.013]) @ slope],
        }
        mounts = {mode:[] for mode in ride_parts}
        bones = set()
        for j in range(tracks):
            mode, first, count, frames, begin, end = header(f, '<IIIIff')
            require(first+count <= meshes and min(frames,count)>0 and
                    np.isfinite([begin,end]).all() and end>begin, f'Track {j}')
            transforms = floats(f, frames*12, f'Track {j}')
            if rides and mode in mounts:
                require(frames == 1 and set(mesh_names[first:first+count]) == {ride_parts[mode]},
                        f'Wrong ride geometry on track {mode}')
                basis = slope if mode in (178,179,181) else np.eye(3)
                require(np.allclose(transforms[:9].reshape(3,3), basis), f'Unexpected rotation on track {mode}')
                mounts[mode].append(transforms[9:])
            if rides and 300 <= mode < 350:
                bones.add(mode)
            poses += frames
        require(not f.read(1), 'Unexpected trailing cast data')
        if rides:
            require({(b'dbfrfn.gif', True), (b'garagePaint', False)} <= buggy_materials,
                    'Missing garage bonnet print or paintable dune buggy fenders')
            for mode, points in mounts.items():
                expected = pivots.get(mode, [[0,0,0]])
                require(len(points) == len(expected) and np.allclose(sorted(points,key=lambda p:p[2]), expected),
                        f'Missing or misplaced ride part on track {mode}')
            for actor in range(5):
                require(all(300+10*actor+part in bones for part in (0,2,4,5,6,7,8,9)),
                        f'Incomplete player rig {actor}')
            print('All six road vehicles, dashboard mounts, buggy paint and five rider rigs passed')
        print(f'{images} textures, {meshes} meshes, {tracks} tracks, {poses} poses')

    with (engine/'Fly.cam').open('rb') as f:
        cam = floats(f, 4950*13, 'Camera').reshape(-1,13)
        require(not f.read(1), 'Unexpected trailing camera data')
        basis = cam[:,:9].reshape(-1,3,3)
        require(np.allclose(basis @ basis.transpose(0,2,1), np.eye(3), atol=1e-4), 'Camera axes')
        require((np.abs(cam[:,12])>0).all(), 'Camera lens')
        print(f'{len(cam)} camera samples')
    print('Scene pack checks passed')
    return names


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('engine', type=Path, help='Path to the configured Engine folder')
    parser.add_argument('--rides', action='store_true', help='Check first-person ride mounts and player rigs')
    args = parser.parse_args()
    verify(args.engine, args.rides)
