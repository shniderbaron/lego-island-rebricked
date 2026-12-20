"""Round 2x2 stacks on the race starter's 2x6 base. Coordinates in racej space."""
from math import atan2, pi
import numpy as np


def pillars():
    pitch = .3125
    up = np.array([0., 1., 0.])
    outer, inner = [], []

    def strip(a, b, na, nb, batch=outer, mask=None):
        # Rings carry continuous normals around a molding. The flange, feet
        # and cruciform socket have hard normals at the real part edges.
        def row(p, n):
            return np.column_stack((p, np.broadcast_to(n, p.shape), np.zeros((len(p), 2))))
        va, vb = row(a, na), row(b, nb)
        q = np.stack([va, vb, np.roll(vb, -1, axis=0), np.roll(va, -1, axis=0)], axis=1)
        if mask is not None:
            q = q[mask]
        batch.append(q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 8))

    # Follow the rays through the corners of the axle hole as well as the
    # evenly spaced samples of the outer shell. This leaves the opening clear
    # all the way through both bricks, even when seen from overhead.
    narrow, reach = .036, .095
    a = atan2(narrow, reach)
    arc = np.sort(np.r_[np.arange(20)*pi/40, a, pi/2-a])
    angle = np.concatenate([arc + k*pi/2 for k in range(4)])
    radial = np.column_stack((np.cos(angle), angle*0, np.sin(angle)))
    large = np.max(abs(radial), axis=1)
    small = np.min(abs(radial[:, [0, 2]]), axis=1)
    hole = radial*np.minimum(reach/large, narrow/np.maximum(small, 1.e-6))[:, None]
    face = np.roll(hole, -1, axis=0)-hole
    axis_normals = np.cross(face, up)
    axis_normals /= np.linalg.norm(axis_normals, axis=1, keepdims=True)
    # Four short slots in the skirt, radially aligned with the four studs.
    mid = (angle+np.r_[angle[1:], 2*pi])*.5
    solid = abs(mid % (pi/2)-pi/4) > .21
    mouth = 1.048*hole
    for side in (-1, 1):
        # Foot midpoints derived from the base plate, not the pentagon
        # bounding boxes (which are offset in depth).
        base = np.array([.034534+2*pitch*side, .125, .433188])
        for level in (0, 1):
            origin = base+(.375*level)*up
            def ring(h, r):
                return origin+h*up+r*radial
            # The only horizontal joint is the meeting of the actual parts.
            edge = ring(.066, pitch)
            shoulder = ring(.368, pitch)
            strip(edge, shoulder, radial, radial)
            lip = (radial+up)*np.sqrt(.5)
            strip(shoulder, ring(.373, .3105), radial, lip)
            strip(ring(.373, .3105), ring(.375, .3055), lip, up)
            strip(ring(.375, .3055), origin+.375*up+mouth, up, up)
            # Use split vertices to preserve square inside corners.
            for a0, a1, n, batch in [(origin+.375*up+mouth, origin+.370*up+hole,
                                       (axis_normals+up)*np.sqrt(.5), outer),
                                      (origin+.370*up+hole, origin+.066*up+hole, axis_normals, inner)]:
                q = np.stack([a0, a1, np.roll(a1, -1, axis=0), np.roll(a0, -1, axis=0)], axis=1)
                normals = np.broadcast_to(n[:, None], q.shape)
                batch.append(np.concatenate((q, normals, np.zeros((*q.shape[:2], 2))), axis=2)
                             [:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 8))
            strip(ring(.066, .257), origin+.066*up+hole, -up, -up, inner)
            strip(edge, ring(.066, .257), -up, -up, inner, ~solid)
            strip(edge, ring(.004, pitch), radial, radial, outer, solid)
            strip(ring(.004, pitch), ring(0, .3085), radial, -up, outer, solid)
            strip(ring(0, .3085), ring(0, .257), -up, -up, inner, solid)
            strip(ring(0, .257), ring(.066, .257), -radial, -radial, inner, solid)
            for i in np.flatnonzero(solid != np.roll(solid, 1)):
                n = np.cross(radial[i], up)*(1 if solid[i-1] else -1)
                q = np.array([ring(.066, .257)[i], edge[i], ring(.004, pitch)[i],
                              ring(0, .3085)[i], ring(0, .257)[i]])
                v = np.column_stack((q, np.tile(n, (5, 1)), np.zeros((5, 2))))
                inner.append(v[[0, 1, 2, 0, 2, 3, 0, 3, 4]].reshape(3, 3, 8))
        # Only the top four studs are exposed. Aligned to the .3125 grid.
        t = np.arange(32)*(pi/16)
        u = np.column_stack((np.cos(t), t*0, np.sin(t)))
        for i in (-1, 1):
            for j in (-1, 1):
                foot = base+np.array([pitch*.5*i, .75, pitch*.5*j])
                top = foot+.0625*up
                rim = top-.005*up+.092*u
                cap = top+.087*u
                strip(foot+.092*u, rim, u, u)
                strip(rim, cap, u, up)
                strip(cap, np.broadcast_to(top, cap.shape), up, up)

    for batch in (outer, inner):
        v = np.concatenate(batch)
        a, b, c = np.moveaxis(v[:, :, :3], 1, 0)
        cross = np.cross(b-a, c-a)
        dot = np.sum(cross*v[:, :, 3:6].sum(1), axis=1)
        v[dot < 0] = v[dot < 0, ::-1]
        rows = v[abs(dot) > 1.e-10].reshape(-1, 8).astype('<f4')
        verts, ix = np.unique(rows, axis=0, return_inverse=True)
        assert np.isfinite(verts).all() and len(verts) < 65536
        yield verts, ix.reshape(-1)


def register(G, track):
    # Only these two original material groups contain any of the pair.
    # Leave the crossbeam, signal housing, rail supports and signs in place.
    source = {(len(v), len(ix)): (v, ix) for paint, color, v, ix, _, _ in G['racej']
              if not paint and color == bytes.fromhex('fafafaff')}
    mesh = []
    def add(v, ix, color='fafafaff'):
        mesh.append(('', bytes.fromhex(color), v, ix, np.eye(4), (0, 0, b'')))
    for key, count in [((148, 432), 100), ((385, 939), 30)]:
        v, ix = source[key]
        tri = ix.reshape(-1, 3)
        xyz = v[tri, :3]
        hit = np.all((abs(xyz[:, :, 0]) < .98) & (xyz[:, :, 1] < .95) &
                     (xyz[:, :, 2] > .08) & (xyz[:, :, 2] < .69), axis=1)
        assert hit.sum() == count
        used, idx = np.unique(tri[~hit].ravel(), return_inverse=True)
        add(v[used], idx)
    for (v, idx), color in zip(pillars(), ['fafafaff', '9da1aaff']):
        add(v, idx, color)
    G['~starterDrums'] = mesh
    track('~starterDrums', np.eye(4), 0, 1, 158)
