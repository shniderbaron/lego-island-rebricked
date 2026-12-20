"""Check native race models, their material groups and optional --tunnel QA logs.

Run from remaster. Reads the installed game data without changing it. No track
assets are exported. This intentionally follows LegoLOD::Read, LegoMesh::Read
and the indexed triangle expansion in tglrl40.h rather than scanning for strings.
"""
import argparse
from collections import Counter
from pathlib import Path
import re
from struct import unpack_from

import numpy as np


COURSE = ('rc-entr', 'tunnel01', 'bg-tun01', 'rc-midl', 'tunnel02',
          'dome', 'bg-tun02', 'tunnel03', 'rc-exit')


def groups(blob, lower, race, name):
    key = name.encode('ascii')
    placement = race.lower().index(key) + len(key) + 6
    offset = np.array(unpack_from('<3f', race, placement))
    start = lower.rindex(len(key).to_bytes(4, 'little') + key) + len(key) + 4
    count, npos, packed, nuv = unpack_from('<IHHI', blob, start + 57)
    assert 0 < count < 100 and npos and packed
    pos = start + 69
    locations = np.frombuffer(blob, '<f4', npos * 3, pos).reshape(-1, 3) + offset
    pos += 12 * (npos + (packed >> 1)) + nuv * 8
    for _ in range(count):
        faces, vertices = unpack_from('<HH', blob, pos)
        pos += 4
        indices = np.frombuffer(blob, '<u4', faces * 3, pos)
        pos += faces * 12
        emit = indices >> 31 != 0
        assert emit.sum() == vertices and np.all(((indices[emit] >> 16) & 32767) < (packed >> 1))
        refs = np.where(emit, emit.cumsum() - 1, indices & 65535)
        corners = locations[(indices[emit] & 65535)[refs]].reshape(-1, 3, 3)
        assert np.isfinite(corners).all()
        textured = unpack_from('<I', blob, pos)[0]
        pos += 4
        if textured:
            uv_indices = np.frombuffer(blob, '<u4', faces * 3, pos)
            # Unmarked corners reuse a vertex, ignoring its stored UV index.
            assert np.all(uv_indices[emit] < nuv)
            pos += faces * 12
        color = blob[pos:pos + 3].hex()
        pos += 11
        fields = []
        for _ in range(2):
            size = unpack_from('<I', blob, pos)[0]
            pos += 4
            fields.append(lower[pos:pos + size].decode('ascii'))
            pos += size
        yield color, *fields, corners


def expected(label, texture, color):
    if label.startswith('rc-'):
        assert not texture
        return 30
    if texture:
        return {'rock07.gif': 27, 'rock08.gif': 28, 'rockrd3.gif': 29,
                'rockrd3b.gif': 29, 'rockrd4.gif': 65, 'cheker01.gif': 64}[texture]
    if color == '4a231a' or (label.startswith('bg-') and color == '404040'):
        return 62
    return 63 if label == 'dome' else 61


def check_route(source, meshes):
    """Find the nearest track surface under each driveable boundary center."""
    from circuitSurvey import race_path
    from inspectscene import g
    for label in ('isle_hi', 'racebrdg'):
        for paint, color, vertices, indices, _ in g[label]:
            if not paint and color in ('636363ff', '828282ff', 'ffb900ff'):
                meshes.append(vertices[indices.reshape(-1, 3)])
    a, b, c = np.concatenate(meshes, axis=0).transpose(1, 0, 2)
    b, c = b - a, c - a

    def cross(x, y):
        return x[:, 0] * y[:, 2] - x[:, 2] * y[:, 0]

    area = cross(b, c)
    valid = abs(area) > .00001
    area[~valid] = 1
    gaps, heights = set(), []
    for face in race_path(source)[0]:
        d = face.vertices.mean(axis=0) - a
        u, v = cross(d, c) / area, cross(b, d) / area
        inside = valid & (u > -.001) & (v > -.001) & (u + v < 1.001)
        dy = abs(d[:, 1] - u * b[:, 1] - v * c[:, 1])
        nearest = dy[inside].min(initial=np.inf)
        if nearest > .3:
            gaps.add(face.name)
        else:
            heights.append(nearest)
    assert gaps == {f'EDG03_{n}' for n in range(141,147)}, gaps
    print(f'{len(heights)} grounded boundaries, largest height error {max(heights):.4f}, '
          f'{len(gaps)} jump gaps')


def audit(root, log, verbose, route):
    world = (root / 'LEGO/data/WORLD.WDB').read_bytes()
    lower = world.lower()
    race = (root / 'LEGO/Scripts/Race/CARRACE.SI').read_bytes()
    expected_groups = Counter()
    totals = Counter()
    meshes = []
    for label in COURSE:
        counts = Counter()
        for color, paint, material, triangles in groups(world, lower, race, label):
            finish = expected(label, paint, color)
            if verbose:
                print(f'  {paint or color:<15} {material:<20} {finish:2} {len(triangles):4}')
            if finish in (29, 65):
                a, b, c = triangles.transpose(1, 0, 2)
                normal = np.cross(b - a, c - a)
                size = np.linalg.norm(normal, axis=1)
                assert np.all(abs(normal[:, 1]) >= .65 * size), (label, material)
            expected_groups[(label, paint, finish)] += 1
            counts[finish] += len(triangles)
            meshes.append(triangles)
        print(f'{label:10} {sum(counts.values()):4} triangles   {dict(sorted(counts.items()))}')
        totals.update(counts)
    print(f'{sum(expected_groups.values())} groups, {sum(totals.values())} triangles')
    assert set(totals) == {27,28,29,30,61,62,63,64,65}
    if route:
        check_route(root / 'LEGO/Scripts/Race/CARRACE.SI', meshes)
    if log:
        seen = Counter()
        for label, paint, finish in re.findall(r'^TRK (\S+) (\S*) kind (\d+)', log.read_text(), re.M):
            if label in COURSE:
                seen[(label, paint, int(finish))] += 1
        assert seen, 'No course telemetry. Capture with --tunnel.'
        bad = set(seen) - set(expected_groups)
        print('Unobserved in capture', sorted(set(expected_groups) - set(seen)))
        assert not bad, bad


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--data', type=Path, default=Path('../GameData'))
    cli.add_argument('--log', type=Path)
    cli.add_argument('--verbose', action='store_true')
    cli.add_argument('--route', action='store_true', help='Also verify against circuitSurvey and playtest/world-27000.txt')
    args = cli.parse_args()
    audit(args.data, args.log, args.verbose, args.route)
