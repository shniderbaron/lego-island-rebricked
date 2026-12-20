"""Beach prop anchors and non-colliding, molded banks for the island."""

from functools import lru_cache
import numpy as np

# Single source of anchors for the static striped chairs and their animated
# occupants. Keep the order (costume, color and seated side all use the index).
# The yellow pair has moved west of the folded bank by the access path. The
# far blue pair used to straddle a 31-degree drop from the driving lane.
CHAIRS = (
    (-16.9, -55.1,  .10, .88),
    (-14.35,-57.55, .26, .94),
    (-7.4,  -56.8, -.16, .99),
    (-4.76, -56.6, -.28, .88),
    (-1.875,-57.18, .12, .95),
    (9.2,   -52.8,  .03, .82),
    (22.8,  -58.8,  .30, .82),
    (32.,   -60.,  -.25, .89),
)

PITCH = 1 / 3.2
SAND = ('f9d58f', 'f5ce86')
TURF = ('6cb532', '7abc34')
EARTH = ('a6633c', '965130')


@lru_cache(None)
def _slope(width, run, depth):
    """Indexed 2xN or 3xN slope with a one-pitch clutch panel at the back.

    Local X follows the bank. Z=0 is the top break, positive Z faces downhill.
    Extend a recessed footing beneath the 3-plate part into the source mesh.
    """
    vertices, indices = [], []
    length = width * PITCH
    toe = PITCH * run
    section = np.array([
        (-depth, -PITCH), (-.008, -PITCH), (0., .008-PITCH),
        (0., -.009), (-.004, .009), (-.302, toe-.006),
        (-.315, toe), (-.368, toe), (-.375, toe-.007),
        (-.375, toe-.016), (-depth, toe-.016),
    ])

    def face(points, normal=None):
        p = np.array(points)
        if normal is None:
            normal = np.cross(p[1]-p[0], p[2]-p[0])
            normal /= np.linalg.norm(normal)
        i = len(vertices)
        for xyz in p:
            vertices.append((*xyz, *normal, 0., 0.))
        for j in range(1,len(p)-1):
            indices.extend((i, i+j, i+j+1))

    # Break the sharp edges just enough for a small molded highlight at the
    # joints. The panel stays planar, and the sloping face has no studs.
    def profile(x, bevel):
        points = np.column_stack([np.full(len(section), x), section])
        if bevel:
            points[:,1] -= .008
            points[:,2] *= 1.-.008/PITCH
        return points
    rails = (profile(.002, True), profile(.011, False),
             profile(length-.011, False), profile(length-.002, True))
    for a,b in zip(rails,rails[1:]):
        for i in range(len(a)-1):
            face([a[i], a[i+1], b[i+1], b[i]])
    # Split at the recessed foot so all end-cap polygons remain convex.
    for a, sign in ((rails[0],-1.), (rails[-1],1.)):
        pivot = np.array([a[0,0], a[9,1], a[0,2]])
        for polygon in ([*a[3:10], pivot, *a[1:3]], [a[0], pivot, a[9], a[10]]):
            # Keep the fan root at the ridge, off the collinear footing.
            face(polygon if sign>0 else polygon[:1]+polygon[:0:-1], (sign,0.,0.))

    # Continuous normals over the cylinder and rounded lip. Split off the
    # flat stud tops so the top surface never inherits the radial normals.
    sides = 16
    phase = 2*np.pi*np.arange(sides)/sides
    for j in range(width):
        cx,cz = (j+.5)*PITCH, -.5*PITCH
        first = len(vertices)
        for radius,y,h,v in ((.092,0.,1.,0.),(.092,.043,.96,.28),
                             (.084,.052,.6,.8),(.084,.052,0.,1.)):
            for c,s in zip(np.cos(phase),np.sin(phase)):
                vertices.append((cx+radius*c, y, cz+radius*s, h*c, v, h*s, 0.,0.))
        for i in range(sides):
            a = first+i
            b = first+(i+1)%sides
            for _ in range(2):
                indices.extend((a, a+sides, b+sides, a, b+sides, b))
                a += sides
                b += sides
        cap = first+3*sides
        for i in range(1,sides-1):
            indices.extend((cap, cap+i+1, cap+i))
    return np.array(vertices), np.array(indices)


def courses():
    """Ridge polylines surveyed on isle_hi. Order determines the downhill side.

    Fit short runs to the steep faces only. Leave the walking ramps and all
    navigation geometry intact. Each row specifies a ridge, its elevation,
    color pair, slope length in pitches, and embed depth.
    """
    # Main beach, including the two changes of angle off the dock. The water
    # is at -1.875. The recessed foot goes under the water all along this lip.
    yield ((17.42,-61.29), (6.25,-59.97), (1.5625,-59.6875),
           (-10.625,-59.6875)), -1.3117, SAND, 1, .76
    # The west cove is shallower and takes the long slopes. Leave the palm
    # bases, the landing and the jet-ski corridor free.
    yield ((-26.25,-62.1875),(-35.625,-62.1875)), -1.288, SAND, 2, .76
    yield ((-26.875,-81.25),(-41.875,-81.25)), .0008, SAND, 1, .65
    yield ((-39.375,-79.0625),(-27.5,-79.0625)), .0008, SAND, 1, .47
    # The small folded sand triangle against the brown access path. Step
    # down in short sections, keeping every toe west of x=1.50.
    for x,z,y,n in (
        (1.17,-53.75,-.361,1), (1.17,-54.0625,-.425,1),
        (1.07,-54.375,-.496,2), (.965,-55.,-.609,2),
        (.855,-55.625,-.728,2), (.780,-56.25,-.854,2),
    ):
        yield ((x,z),(x,z-n*PITCH)), y, SAND, 1, .74
    # The raised lawn facing the east road and the two exposed rock ledges
    # on the north coast. Leave space between groups for the native contours.
    yield ((57.5,-36.38),(65.625,-36.38)), .975, TURF, 1, .47
    yield ((58.75,-35.755),(64.375,-35.755)), .554, TURF, 1, .47
    yield ((-28.125,34.5),(-21.875,34.5)), 1.0008, EARTH, 1, .54
    yield ((-13.125,34.5),(-6.875,34.5)), 1.0008, EARTH, 1, .79


def meshes():
    """Batch by material. Miter the two changes of direction at the shoreline."""
    batches = {}
    for path,y,palette,run,depth in courses():
        path = np.asarray(path)
        delta = np.diff(path,axis=0)
        lengths = np.linalg.norm(delta,axis=1)
        tangents = delta / lengths[:,None]
        across = np.column_stack((-tangents[:,1], tangents[:,0]))
        corners = [across[0]]
        for a,b in zip(across,across[1:]):
            corners.append((a+b)/(1+a@b))
        corners.append(across[-1])
        for k,d in enumerate(lengths):
            count = round(d/PITCH)
            tx,tz = tangents[k]
            basis = np.array([[tx,0,tz], [0,1,0], [-tz,0,tx]])
            i = j = 0
            while i < count:
                width = min((4,2,4,4,2,2)[j%6],count-i)
                if width==3: width=2
                local,ix = _slope(width,run,depth)
                v = local.copy()
                v[:,0] = (v[:,0]+i*PITCH)*d/(count*PITCH)
                v[:,:3] = v[:,:3]@basis + (path[k,0],y,path[k,1])
                v[:,3:6] = v[:,3:6]@basis
                # Seat the back of each plate on the original sloped ground.
                # The exposed shelf is coplanar to within a depth tolerance
                # of 0.26% of one stud. No curb along the path.
                if palette==SAND and (y== -1.288 or -.99<y<-.21):
                    from terrain import surface
                    seal=path[k]-PITCH*across[k]
                    corners_x=seal+np.array([i,i+width])[:,None]*(d/count)*tangents[k]
                    h0,h1=[surface(*pt)[0] for pt in corners_x]
                    assert abs(h1-h0)<.21
                    rise=(h1-h0)/(width*d/count)
                    v[:,1] += h0+.0008-y+rise*local[:,0]
                    v[:,3] -= rise*tx*v[:,4]
                    v[:,5] -= rise*tz*v[:,4]
                    v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1,keepdims=True)
                # At a bend, only shear the last fraction of a pitch. Keep
                # clutch cylinders circular and leave every stud on its row.
                for end,corner in ((0.,k),(d,k+1)):
                    side = abs((v[:,[0,2]]-path[k])@tangents[k]-end)<.02
                    for axis,shear in zip((0,2),corners[corner]-across[k]):
                        v[side,axis] += local[side,2]*shear
                color = palette[1 if j%5 in (1,3) else 0]
                batches.setdefault(color,[]).append((v,ix))
                i += width
                j += 1
    for color,chunks in batches.items():
        offsets = np.cumsum([0]+[len(v) for v,_ in chunks])
        yield color, np.vstack([v for v,_ in chunks]), np.concatenate(
            [ix+offset for (_,ix),offset in zip(chunks,offsets)])


def register():
    from cast import G, matrix, track
    name = '~shoreSlopes'
    G[name] = [('', bytes.fromhex(color+'ff'), v, ix, matrix(), (0,0,b''))
               for color,v,ix in meshes()]
    track(name, matrix(), mode=750)
