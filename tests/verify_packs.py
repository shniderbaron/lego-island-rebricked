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


def verify(engine):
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
        for j in range(meshes):
            nv, ni, texture, rgba, name, paint = header(f, '<III4s32s48s')
            names.add(name.rstrip(b'\0'))
            require(texture <= images and nv > 0 and ni > 0 and ni%3 == 0, f'Mesh {j} {name!r}')
            floats(f, nv*8, f'Mesh {j}')
            indices = np.fromfile(f, dtype='<u4', count=ni)
            require(len(indices) == ni and indices.max() < nv, f'Index outside mesh {j}')
        poses = 0
        for j in range(tracks):
            mode, first, count, frames, begin, end = header(f, '<IIIIff')
            require(first+count <= meshes and min(frames,count)>0 and
                    np.isfinite([begin,end]).all() and end>begin, f'Track {j}')
            floats(f, frames*12, f'Track {j}')
            poses += frames
        require(not f.read(1), 'Unexpected trailing cast data')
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
    verify(parser.parse_args().engine)
