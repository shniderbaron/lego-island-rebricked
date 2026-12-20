"""Castle spirits. The camera sees the smile along local -Z.

The hood follows the island's SHEET envelope and the molded eye and smile
openings in WORLD.WDB. Measurements here use the native hat pivot. The
ghost track origin in the race is the soles of the minifig's feet.
"""
from math import cos, sin, pi
import numpy as np
from scenery import emit


MILK = 'c3ffec'
INK = '080917'
WHITE = 'f6fff9'
PIVOT = np.array((0.,1.5198,0.))
SEGMENTS = 80
HALF_FACE = SEGMENTS // 8
ARC = np.linspace(-pi,pi,SEGMENTS+1)
R = .270


def _strip(color, a, b):
    # A pair of open or closed rings with the same number of intervals.
    emit(color, np.stack([a[:-1],b[:-1],b[1:],a[:-1],b[1:],a[1:]],1)+PIVOT)


def _front(parameters):
    a,y,d = parameters.T
    return np.column_stack(((R-d)*np.sin(a),y,-(R-d)*np.cos(a)))


def _bezier(points, n):
    t = np.linspace(0,1,n+1)[:,None]
    a,b,c,d = np.asarray(points)
    return a*(1-t)**3 + 3*t*(1-t)**2*b + 3*t*t*(1-t)*c + d*t**3


def _aperture(x0, x1, y0, y1, curves, mirror=False):
    # Cut the opening out of the cylinder itself. The rim rolls in to
    # meet the black head, so the eyes cannot flicker through the shell.
    vsteps = 8
    n = x1-x0
    grid = [(ARC[x0],y1),(ARC[x1],y1),(ARC[x1],y0),(ARC[x0],y0)]
    perim, lip = [],[]
    for i,size in enumerate([n,vsteps,n,vsteps]):
        perim.extend(np.linspace(grid[i],grid[(i+1)%4],size,endpoint=False))
        lip.extend(_bezier(curves[i],size)[:-1])
    lip = np.asarray(lip)
    lip[:,0] = np.arcsin(lip[:,0]/R)
    if mirror:
        lip = np.roll(lip[::-1],n+1,axis=0)
        lip[:,0] *= -1.
    parent = np.asarray(perim)
    # Compensate for the differing radius in angle and height axes.
    p = lip*[R,1]
    tangent = np.roll(p,-1,axis=0) - np.roll(p,1,axis=0)
    inward = np.column_stack((tangent[:,1],-tangent[:,0]))
    direction = inward/np.linalg.norm(inward,axis=1)[:,None]/[R,1]
    def ring(uv,d):
        a = _front(np.column_stack((uv,np.full(len(uv),d))))
        return np.vstack((a,a[:1]))
    a = ring(parent,0)
    middle = parent*.5+lip*.5
    if x0 < SEGMENTS//2 < x1:
        # Project straight up from the raised smile corners. A direct
        # radial loft here doubles back across the concave upper rim.
        middle[:n+1,0] = lip[:n+1,0]
        middle[:n+1,1] = -.257
    for p,d,c in [(middle,0,MILK),(lip,0,MILK),
                  (lip+direction*.0025,.001,MILK),
                  (lip+direction*.0035,.0035,MILK),
                  (lip+direction*.0035,.012,INK)]:
        b = ring(p,d)
        _strip(c,b,a)
        a = b
    # A narrow curved black insert spans the recess. Connecting opposite
    # sides of the smile avoids fanning across its concave upper edge.
    ids = np.arange(n+vsteps+1)
    a = np.roll(a[:-1],vsteps//2,axis=0)
    _strip(INK,a[-ids],a[ids])


def _mask():
    # Each teardrop has a rounded inner tip and falls away from the nose.
    eye = [
        [(.022,-.145),(.032,-.124),(.056,-.147),(.077,-.164)],
        [(.077,-.164),(.109,-.192),(.121,-.211),(.106,-.227)],
        [(.106,-.227),(.093,-.241),(.064,-.257),(.048,-.243)],
        [(.048,-.243),(.034,-.230),(.011,-.164),(.022,-.145)]]
    smile = [
        [(-.107,-.261),(-.069,-.301),(.069,-.301),(.107,-.261)],
        [(.107,-.261),(.123,-.261),(.130,-.295),(.111,-.307)],
        [(.111,-.307),(.033,-.362),(-.033,-.362),(-.111,-.307)],
        [(-.111,-.307),(-.130,-.295),(-.123,-.261),(-.107,-.261)]]
    m = SEGMENTS//2
    _aperture(m,m+HALF_FACE,-.253,-.11,eye)
    _aperture(m-HALF_FACE,m,-.253,-.11,eye,True)
    # Narrow the lower patch. This keeps the thin bridge between the
    # eyes and the smile free of long diagonals across the curved cheek.
    _aperture(m-7,m+7,-.386,-.253,smile)


def ghost():
    """Emit a complete minifigure into the current hauntedCast._part group."""
    s,c = np.sin(ARC),np.cos(ARC)
    # Seven soft folds, with extra room for the front corners of the feet
    # and a deep pinch below both swivel shoulders.
    pleat = .019*np.cos(7*ARC)+.009*np.cos(11*ARC+.45)
    drape = .5+.5*np.cos(7*ARC)
    def mantle(y,x,z,f):
        w = pleat*f
        return np.column_stack(((x+w)*s,y+.025*f*drape,-(z+w)*c+.014*f))
    def loop(y,x,z,dx=0,dz=0):
        return np.column_stack((dx+x*s,y+0*s,dz-z*c))
    rows = [mantle(*k) for k in [
        (-1.392,.264,.246,1),(-1.403,.274,.256,1),(-1.403,.293,.268,1),
        (-1.400,.299,.274,1),(-1.393,.302,.277,1),(-1.371,.302,.277,1),
        (-1.271,.298,.276,.94),(-1.129,.292,.271,.84),
        (-.959,.275,.266,.72),(-.807,.255,.261,.58),
        (-.656,.245,.262,.40),(-.526,.251,.269,.20),
        (-.466,.261,.270,.08),(-.422,.268,.270,.03),(-.386,R,R,0)]]
    # A real lower lip surrounds the interior of the shell.
    _strip(MILK,loop(-1.327,0,0),rows[0])
    for a,b in zip(rows,rows[1:]):
        _strip(MILK,a,b)
    _mask()
    for lo,hi,half in [(-.386,-.253,7),(-.253,-.11,HALF_FACE)]:
        first,last = SEGMENTS//2-half,SEGMENTS//2+half
        sides = [loop(y,R,R) for y in np.linspace(lo,hi,9)]
        for a,b in zip(sides,sides[1:]):
            _strip(MILK,a[:first+1],b[:first+1])
            _strip(MILK,a[last:],b[last:])
    # The domed crown gradually gathers into a small backward curl.
    a = loop(-.11,R,R)
    for t in np.linspace(0,pi/2,17)[1:]:
        v = sin(t)**6
        b = loop(-.11+.263*sin(t),R*cos(t),R*cos(t),-.038*v,.078*v)
        _strip(MILK,a,b)
        a = b

    # Reuse the actual cuff, curved sleeves, bar clips and socketed shoes.
    from cast import G, rest, wave
    from walkingRig import _sleeve, _clip
    rig = rest.copy()
    for side,angle in enumerate((.95,1.82)):
        wave(rig,side,angle)
        for j,make in [(4,_sleeve),(6,_clip)]:
            v,ix = make(side)
            m = rig[j+side]
            emit(WHITE,v[ix,:3]@m[:3,:3]+m[3,:3])
        m = rig[8+side]
        for _,_,v,ix,_,_ in G[f'@00_{8+side:02}']:
            p = v[ix,:3].reshape(-1,3,3)@m[:3,:3]+m[3,:3]
            emit(WHITE,p[p[:,:,1].min(1)<.16])
