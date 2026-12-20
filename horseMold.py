"""Two-part tournament horse. The head, ears and chanfron move at the
original bridle hinge. Dimensions below share a side elevation and the
body's two-by-two saddle socket; local forward is -Z.
"""
from math import sin, cos, pi
import numpy as np

from scenery import emit, X, stud, V

P = .3125 / 136.
BLACK, HAIR, DARK = '1d2029', '282b33', '0a0c14'
RED, PAINT, WHITE = 'ed2024', 'd82c23', 'fffaea'
GOLD, BUCKLE, STRAP = 'ffc13a', 'e9f2f5', 'd69756'


def at(u, v, w=0):
    return V((w, 1254-v, u-816))*P


def curve(p, *segments, n=8):
    """Cubic edge segments joined to straight edges at their exact endpoints."""
    out=[p]
    for s in segments:
        if len(s)==2:
            out.append(s)
        else:
            a,b,c,d=V(out[-1]),V(s[:2]),V(s[2:4]),V(s[4:])
            for i in range(1,n+1):
                t=i/n; f=1.-t
                out.append(tuple(f*f*f*a+3*t*f*f*b+3*t*t*f*c+t*t*t*d))
    return out


def _loop(q):
    a=np.array(q,float)
    order=np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1))
    return a if order>0 else a[::-1]


def _inward(a):
    d=np.roll(a,-1,axis=0)-a
    d/=np.linalg.norm(d,axis=1)[:,None]
    n=np.stack((-d[:,1],d[:,0]),1)
    m=np.roll(n,1,axis=0)
    return (n+m)/np.maximum(.69,1+(n*m).sum(axis=1))[:,None]


def _surface(c,outline,w,holes=(),reverse=False):
    # Scan from nose to tail. Cutting at each knot allows concave hems and
    # open eye slots without a triangle fan bridging the empty spaces.
    a=[np.asarray(r,float) for r in (outline,*holes)]
    us=np.unique(np.concatenate(a)[:,0])
    edges=[]
    for r in a:
        for (u,v),(x,y) in zip(r,np.roll(r,-1,axis=0)):
            if abs(x-u)>1.e-10:edges.append((min(u,x),max(u,x),u,v,(y-v)/(x-u)))
    tris=[]
    for l,r in zip(us,us[1:]):
        if r-l<1.e-8:continue
        mid=(l+r)/2
        pairs=sorted((v+(mid-u)*m,v+(l-u)*m,v+(r-u)*m)
                     for lo,hi,u,v,m in edges if lo<=mid<hi)
        assert not len(pairs)%2
        for (_,a,b),(_,d,e) in zip(pairs[::2],pairs[1::2]):
            for x,y in ((l,a),(r,b),(r,e),(l,a),(r,e),(l,d)):
                tris.append(at(x,y,w(x,y) if callable(w) else w))
    emit(c,tris[::-1] if reverse else tris)


def _strip(c,a,b):
    points=np.array([a,np.roll(a,-1,axis=0),np.roll(b,-1,axis=0),b])
    emit(c,points[[0,1,2,0,2,3]].transpose(1,0,2))


def _solid(c,outline,lo,hi,r=0,holes=()):
    # Sweep a small round-over around the rim of the mold on both sides.
    # Preserve a sharp boundary between its outside and the pad print.
    loops=[_loop(outline)]+[_loop(h)[::-1] for h in holes]
    ends=[]
    for a in loops:
        inset=_inward(a)
        def ring(w, d=0., shift=0.):
            return V([at(x,y,(w(x,y) if callable(w) else w)+shift) for x,y in a+d*inset])
        bottom=ring(lo,0,r); top=ring(hi,0,-r)
        _strip(c,bottom,top)
        if r:
            for j in range(1,4):
                t=j*pi/6
                d=(1-cos(t))*r; s=(1-sin(t))*r
                b=ring(lo,d,s); h=ring(hi,d,-s)
                _strip(c,b,bottom); _strip(c,top,h)
                bottom,top=b,h
            # Stop interpolation of the edge fillet at a flat land. Without
            # it a narrow bevel can leave stripes across an entire panel.
            _strip(c,ring(lo,r+.75),bottom)
            _strip(c,top,ring(hi,r+.75))
        ends.append(a+(r+.75 if r else 0)*inset)
    _surface(c,ends[0],lo,ends[1:],True)
    _surface(c,ends[0],hi,ends[1:])


def _disc(c,u,v,w,r,n=24):
    q=[(u+r*cos(i*2*pi/n),v+r*sin(i*2*pi/n)) for i in range(n)]
    _surface(c,q,w)


def _mirror(fn):
    from scenery import batches, region
    counts={k:len(v) for k,v in batches.items() if k[0]==region}
    fn()
    for key,vs in batches.items():
        if key[0]!=region:continue
        for triangles in vs[counts.get(key,0):]:
            vs.append(triangles[::-1]*(-1,1,1))


def _hem(gap):
    # Seven gold nailheads, with six deep, semicircular cutouts between.
    lower=[]
    for j in range(13):
        r=34+gap*(1 if j%2 else -1)
        for i in range(13):
            angle=pi*i/12
            if j and not i:continue
            lower.append((408+68*j-r*cos(angle),1026+r*sin(angle)*(-1 if j%2 else 1)))
    return lower[::-1]


def _drape():
    # The mantle flares away from the legs. Project all the printed details
    # onto this same plane, with small depth offsets for retro-Z precision.
    def side(u,v):return 153+.055*(v-600)
    def layer(d):return lambda u,v:side(u,v)+d
    outer=curve((374,1026),(403,917,398,755,455,684),
                 (491,628,545,595,613,595),(716,595),(760,596,787,614,787,662),
                 (787,721),(787,756,798,763,817,763),(865,763),(865,595),
                 (1020,595),(1119,595,1201,660,1227,755),(1244,810,1234,939,1258,1026))
    _solid(WHITE,outer+_hem(0)[1:-1],layer(-26),side,4)
    red=curve((381,1026),(410,920,404,755,461,688),
              (498,625,551,602,614,602),(655,602),(641,730),(639,760,665,789,665,805),
              (665,894),(949,894),(949,813),(951,791,1012,784,1012,758),
              (1012,703),(1012,681,979,679,979,655),(979,602),(1020,602),
              (1117,602,1196,663,1220,757),(1237,812,1227,934,1251,1026))
    _surface(PAINT,red+_hem(7)[1:-1],layer(1.25))
    _surface(DARK,[(427,766),(646,766),(659,797),(420,797)],layer(2.5))
    _surface(DARK,[(968,795),(1018,763),(1220,763),(1225,796)],layer(2.5))
    for u,lean in [(565,26),(1073,12)]:
        _surface(DARK,[(u+lean-16,612),(u+lean+16,612),(u+17,782),(u+10,855),
                       (u-10,909),(u-20,856),(u-17,780)],layer(2.9))
        for i,(color,r) in enumerate([(DARK,51),(GOLD,41),(DARK,20)]):
            _disc(color,u,780,layer(4.1+i*1.25),r,36)
    for u in range(408,1225,136):
        _disc('632726',u,1026,layer(2.5),21)
        _disc(GOLD,u,1026,layer(3.8),17.5)


def _legs():
    for front in [True,False]:
        d=1 if front else -1
        profile=curve((546,818),(491,904,468,1003,454,1091),
                      (441,1167,418,1177,403,1202),(401,1254),(535,1254),
                      (571,1150,616,1063,635,963),(680,839))
        if not front:
            profile=curve((1040,849),(1027,945,1093,1024,1093,1110),
                          (1093,1162,1081,1191,1081,1254),(1214,1254),(1209,1211),
                          (1187,1178,1211,1047,1185,919),(1148,848))
        # Opposite diagonal stance as on the original rigid horse mold.
        for s in (1,-1):
            off=(1-s)*68*d
            shape=[(u+off*min(1.,max(0.,(v-822)/230)),v) for u,v in profile]
            _solid(BLACK,shape,68*s-60,68*s+60,6)


def _cable(c,centers,radii,squash=1.):
    a=np.arange(16)*pi/8
    path=np.array(centers)*P
    tang=np.gradient(path,axis=0)
    tang/=np.linalg.norm(tang,axis=1)[:,None]
    rings=[]
    for p,t,r in zip(path,tang,radii):
        b=np.cross(t,X); b/=np.linalg.norm(b)
        u=np.cross(b,t)
        rings.append(p+P*r*(np.cos(a)[:,None]*u+squash*np.sin(a)[:,None]*b))
    for l,h in zip(rings,rings[1:]):_strip(c,l,h)
    for ring in (rings[0][::-1],rings[-1]):
        emit(c,[[ring.mean(0),a,b] for a,b in zip(ring,np.roll(ring,-1,axis=0))])


def _tuft():
    # Kinked black molded tail with combed ridges in the two exposed flanks.
    profile=curve((1145,672),(1302,684,1293,824,1377,891),
                  (1410,923,1399,963,1368,963),(1174,938))
    _solid(BLACK,profile,-52,52,20)
    for s in (-1,1):
        for i in range(3):
            points=curve((1185,720+36*i),(1274,747+33*i,1250,828+41*i,1370-43*i,932-2*i),n=14)
            _cable(HAIR,[(s*52,1254-v,u-816) for u,v in points],
                   [3+6*sin(pi*j/(len(points)-1)) for j in range(len(points))])


def _clip(s):
    # Open C socket for a lance, with the split facing away from the saddle.
    mid=168*s
    def circle(a,r):return (mid+s*r*cos(a),895+r*sin(a))
    for j in range(26):
        a=.555+j*(2*pi-1.11)/26; b=a+(2*pi-1.11)/26
        shape=[circle(a,32),circle(b,32),circle(b,21),circle(a,21)]
        hi=[at(u,682,x) for x,u in shape]; lo=[at(u,743,x) for x,u in shape]
        if s>0:hi.reverse();lo.reverse()
        emit(WHITE,[hi[0],hi[1],hi[2],hi[0],hi[2],hi[3]])
        emit(WHITE,[lo[3],lo[2],lo[1],lo[3],lo[1],lo[0]])
        for i in range(4):
            if i%2 and j not in (0,25):continue
            a,b=lo[i],lo[(i+1)%4];c,d=hi[(i+1)%4],hi[i]
            emit(WHITE,[a,b,c,a,c,d])


def body():
    _legs()
    _tuft()
    # Rounded hindquarters, the two shoulders and a recessed studded well.
    _solid(BLACK,[(440,807),(656,782),(1072,782),(1197,795),(1152,930),(503,930)],-131,131,21)
    _solid(WHITE,curve((943,595),(1020,595),(1119,595,1201,660,1227,755),
                       (1239,813,1237,876,1241,949),(943,935)),-145,145,9)
    for s in (-1,1):
        _solid(WHITE,curve((409,935),(421,825,415,744,456,684),
                       (492,628,545,595,613,595),(687,595),(687,934)),
               104*s-46,104*s+46,9)
        _clip(s)
    _solid(BLACK,curve((458,718),(444,793,424,887,476,899),(607,923),
                        (626,716)), -72,72,18)
    _mirror(_drape)
    _solid(WHITE,[(663,739),(963,739),(963,831),(663,831)],-151,151,5)
    for u in (748,884):
        for w in (-68,68):
            stud(WHITE,at(u,739,w),N=24)
    for u in (666,966):
        _solid(WHITE,[(u-14,565),(u+14,565),(u+14,769),(u-14,769)],-155,155,7)


def _visor():
    # The red cheek plate opens above the noseband. The white eye and
    # pupil remain on the black face behind a real almond-shaped aperture.
    _surface(STRAP,[(226,617),(241,598),(298,639),(461,490),(478,507),
                    (299,673)],77.5)
    _disc(BUCKLE,296,659,79,20)
    _disc(DARK,296,659,80.4,8)
    _disc(DARK,340,535,90,41)
    _disc('fffff8',340,542,91.4,28)
    _disc(DARK,337,546,92.8,17)
    aperture=curve((315,554),(300,519,332,498,365,504),
                   (349,517,353,554,326,555))
    # Each bat-wing scallop ends at the tip of a raised radial rib.
    outline=curve((178,684),(163,640,179,613,203,594),(266,526),
                  (237,450,357,431,423,274),(431,250,446,273,453,283),
                  (467,302,477,288,495,294),(510,299,502,348,526,359),
                  (543,366,560,366,550,392),(542,414,550,426,562,441),
                  (566,457,526,479,562,515),(580,532,549,530,536,547),
                  (508,582,550,588,531,608),(502,626,452,666,420,648),
                  (409,641,452,545,417,535),(396,529,360,615,310,596),
                  (295,591,251,631,252,644),(252,657,275,664,251,679),
                  (219,708,186,720,178,684))
    _solid(RED,outline[:-1],72,105,4.2,[aperture])
    for j,(u,v,a,b) in enumerate([(436,284,367,430),(493,310,378,445),
                                  (540,381,389,458),(548,444,400,470),
                                  (550,519,414,492)]):
        spine=curve((a,b),(a+28,b-8,u-24,v+18-j*8,u,v),n=9)
        _cable(RED,[(102,1254-y,x-816) for x,y in spine],
               [3.8+10*sin(pi*i/12) for i in range(len(spine))],.92)


def head():
    # Black lower jaw, rounded muzzle and sloping neck. The lower end of
    # the neck extends into the shoulder recess throughout the nod cycle.
    jaw=curve((191,656),(197,576,341,461,421,438),
              (516,409,636,582,658,768),(517,842),(466,663),
              (444,591,390,682,324,668),(302,691,277,726,229,707),
              (204,697,191,672,191,656))
    _solid(BLACK,jaw[:-1],-76,76,12)
    _solid(HAIR,curve((412,505),(445,451),(544,445,615,574,644,591),
                      (653,615),(522,560)),-42,42,8)
    for side in [-1,1]:
        _solid(BLACK,curve((308,456),(262,379,299,374,334,416),
                           (363,464)),43*side-18,43*side+18,10)
    _solid(RED,curve((176,656),(179,618,226,580,267,521),
                     (258,489,282,450,321,439),(404,365),(469,382),
                     (461,439),(353,489),(279,589),(205,681)),
           -92,92,8)
    _solid(RED,[(221,477),(249,443),(284,476),(253,504)],-65,65,6)
    _solid(RED,[(295,413),(321,386),(354,415),(328,441)],-62,62,7)
    _solid(RED,[(488,412),(523,394),(546,453),(512,468)],-98,98,7)
    _mirror(_visor)

