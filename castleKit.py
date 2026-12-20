"""Bat keep for the car race. Stud coordinates, +Y up, local -Z faces the road.

The same moulds are reused on both banks. Everything is draw-only. The native
door choreography, jump boundaries and collision faces remain authoritative.
"""
from collections import defaultdict
from math import sin, cos, pi, sqrt

import numpy as np
from batPiece import ornament

PITCH = .3125
STONE, ASH, SHALE = 'b8bac0', '858994', '4a4e5e'
INK, RED, WINE = '191b25', 'cf1824', '90152b'
BRASS, MILK, OAK = 'ffc02b', 'fff4dd', '844325'
AMBER, FIRE, CORE = 'ffac34', 'ff6015cf', 'ffdd49ef'


class Mold:
    """Indexed surfaces with independent hard normals and spun smooth surfaces."""
    def __init__(self):
        self.rows = defaultdict(lambda: ([], []))
        self.lights = []
        self.windows = []

    def face(self, color, points, outward=None, smooth=None):
        a, b, c = points[:3]
        ux, uy, uz = (b[i] - a[i] for i in range(3))
        vx, vy, vz = (c[i] - a[i] for i in range(3))
        x, y, z = uy*vz - uz*vy, uz*vx - ux*vz, ux*vy - uy*vx
        length = sqrt(x*x + y*y + z*z)
        if length < 1e-8:
            return
        flip = outward is not None and x*outward[0]+y*outward[1]+z*outward[2] < 0
        if flip:
            length = -length
        if smooth is None:
            smooth = [(x/length,y/length,z/length)] * len(points)
        v, ix = self.rows[color]
        k = len(v)
        v.extend((*p,*n,0,0) for p,n in zip(points,smooth))
        for j in range(k+1,k+len(points)-1):
            ix.extend((k,j+1,j) if flip else (k,j,j+1))

    def slab(self, color, polygon, z, depth):
        # Convex outline in the X,Y plane. Use a thin slab for enamel plates.
        front = [(x,y,z-depth*.5) for x,y in polygon]
        back = [(x,y,z+depth*.5) for x,y in polygon]
        self.face(color,front,(0,0,-1))
        self.face(color,back,(0,0,1))
        x0 = sum(p[0] for p in front)/len(front)
        y0 = sum(p[1] for p in front)/len(front)
        for j in range(len(front)):
            x,y,_ = front[j]
            self.face(color,[front[j-1],front[j],back[j],back[j-1]],(x-x0,y-y0,0))

    def brick(self, color, x, y, z, w, h, d):
        # Bottom anchored. Slightly recessed side edges reveal construction seams.
        r = min(.012, .04*min(w,h,d))
        l, t = x-w*.5+r, x+w*.5-r
        self.slab(color,[(l,y),(t,y),(t,y+h),(l,y+h)],z,d-2*r)

    def turn(self, color, x, z, profile, n=16):
        """Lathe profile from bottom to top. Smooth sides and flat cap normals."""
        circle = [(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)]
        def ring(y,r):
            return [(x+r*a,y,z+r*b) for a,b in circle]
        prev = ring(*profile[0])
        self.face(color,prev,(0,-1,0))
        for (y,r),(v,s) in zip(profile,profile[1:]):
            q = ring(v,s)
            m = (r-s)/(v-y)
            norm = sqrt(1+m*m)
            ns = [(a/norm,m/norm,b/norm) for a,b in circle]
            for i in range(n):
                self.face(color,[prev[i-1],q[i-1],q[i],prev[i]],ns[i],
                          [ns[i-1],ns[i-1],ns[i],ns[i]])
            prev = q
        self.face(color,prev,(0,1,0))

    def stud(self, color, x, y, z):
        self.turn(color,x,z,[(y,.30),(y+.154,.30),(y+.198,.258)],12)

    def torch(self, x, y, z):
        self.turn(INK,x,z,[(y,.52),(y+.3,.52),(y+.5,.33),(y+1.38,.33),(y+1.76,.68),
                           (y+2.06,.68),(y+2.12,.6)],20)
        self.turn(BRASS,x,z,[(y+.72,.35),(y+1.03,.35)],20)
        self.turn(BRASS,x,z,[(y+1.73,.695),(y+1.95,.695)],20)
        self.lights.append((x,y+3.62,z))

    def geometry(self, glow=False):
        for color, (verts,indices) in self.rows.items():
            if (color == AMBER) != glow:
                continue
            v = np.array(verts,dtype='f4')
            v[:,:3] *= PITCH
            assert len(v) <= 65535 and np.isfinite(v).all()
            rgba = bytes.fromhex(color if len(color)==8 else color+'ff')
            # Flags use a contour sweep. At joins two ends of one ink span
            # can quantize to the same vertex in the engine's float format.
            ix = np.asarray(indices,dtype='u4').reshape(-1,3)
            a,b,c = v[ix,:3].transpose(1,0,2)
            keep = np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-9
            if keep.any():
                yield ('',rgba,v,ix[keep].ravel(),np.eye(4),(0,0,b''))


def flame():
    from firePiece import insert
    return insert(Mold(), FIRE)


def bat(m,x,y,z,s,eyes=False):
    """A scalloped heraldic bat in shallow relief, also used as a roof finial."""
    for side in (-s,s):
        def plate(*outline):
            m.slab(INK,[(x+side*a,y+s*b) for a,b in outline],z,.11*s)
        plate((0,-.84),(.28,-.35),(.22,.25),(0,.28))
        plate((0,.06),(.22,.16),(.21,.61),(0,.32))
        # Break each concave wing at the scallops. A single fan would fold
        # over the bottom edge and flip part of the black enamel silhouette.
        spans=((.19,.14,-.35),(.32,.30,-.11),(.48,.48,.005),(.65,.58,.04),
               (.84,.68,-.015),(.98,.76,.11),(1.07,.82,.15),(1.10,.84,.53))
        for (l,a,b),(r,c,d) in zip(spans,spans[1:]):
            plate((l,a),(r,c),(r,d),(l,b))
        plate((1.1,.84),(1.28,.94),(1.1,.53))
        if eyes:
            m.brick(AMBER,x+side*.112,y+s*.12,z-.068*s,.1*s,.08*s,.04*s)


def crest(m,x,y,z,s=1):
    from batShield import wall
    wall(m,x,y,z,s)


def merlons(m,x,y,z,count):
    width = count*2
    m.brick(STONE,x,y,z,width,.8,1)
    for i in range(width):
        u=x+i+.5-count
        top=y+.8
        if not i%2:
            m.brick(STONE,u,top,z,1,1.2,1)
            top+=1.2
        m.stud(STONE,u,top,z)


def arch(m,x,y,z,r,d,h,color=STONE):
    # Semicircular soffit. The arch goes all the way through, including the
    # inside wall of the opening. Leave negative space under each arch.
    front,back = z-d*.5,z+d*.5
    top = y+r+h
    edge = np.linspace(0,pi,25)
    for a,b in zip(edge,edge[1:]):
        u,v = x+r*cos(a),x+r*cos(b)
        ya,yb = y+r*sin(a),y+r*sin(b)
        for side,facing in ((front,-1),(back,1)):
            m.face(color,[(u,ya,side),(v,yb,side),(v,top,side),(u,top,side)],(0,0,facing))
        na,nb = (-cos(a),-sin(a),0),(-cos(b),-sin(b),0)
        m.face(color,[(u,ya,front),(v,yb,front),(v,yb,back),(u,ya,back)],na,[na,nb,nb,na])
    m.face(color,[(x+u*r,top,z0) for u,z0 in
                  ((1,front),(-1,front),(-1,back),(1,back))],(0,1,0))
    for side in (-1,1):
        u=x+side*r
        m.face(color,[(u,y,front),(u,y,back),(u,top,back),(u,top,front)],(side,0,0))


def window(m,x,y,z):
    """Recessed grille under a round red frame, including the curved jamb.

    The back plate lights the diamond openings. Both sets of bars stop inside
    the opening so their clipped ends lock into the frame, even at the crown.
    """
    m.windows.append((x,y+2,z-.95))
    inner,outer=1.36,1.79
    spring=y+2.92
    m.brick(AMBER,x,y+.31,z,2*inner,2.61,.20)
    arc=np.linspace(0,pi,29)
    m.slab(AMBER,[(x+inner*cos(a),spring+inner*sin(a)) for a in arc],z,.20)
    m.brick(RED,x,y+.04,z-.18,2*outer,.32,.76)
    m.brick(INK,x,y-.21,z-.12,4,.25,.91)
    for s in (-1,1):
        m.brick(RED,x+s*.5*(inner+outer),y+.36,z-.18,outer-inner+.024,2.56,.76)
        m.brick(RED,x+s*.5*(inner+outer),y+.36,z-.57,outer-inner-.09,2.56,.14)
    # The arched header is a continuous extrusion. Interpolate normals around
    # the barrel and on the radiused inner and outer edges of the red lip.
    arc_edge=sqrt(1-.76**2)
    profile=((inner,.20,-1,0),(inner,-.55,-1,0),(inner+.075,-.64,-arc_edge,-.76),
             (outer-.075,-.64,arc_edge,-.76),(outer,-.55,1,0),(outer,.20,1,0))
    for a,b in zip(arc,arc[1:]):
        for i in range(len(profile)):
            p,q=profile[i-1],profile[i]
            vertices=[]
            normals=[]
            for angle,(r,d,n,f) in ((a,p),(b,p),(b,q),(a,q)):
                vertices.append((x+r*cos(angle),spring+r*sin(angle),z+d))
                if i==0:n,f=0,1
                if i==3:n,f=0,-1
                normals.append((n*cos(angle),n*sin(angle),f))
            m.face(RED,vertices,normals[0],normals)
    # Clip each diagonal at both the sides and the semicircle.
    for sign in (-1,1):
        for j in range(-1,6):
            h=1.21*j+.62
            lo=max(-inner-.065,.29-h)
            hi=inner+.065
            if h+hi>2.92:
                rel=h-2.92
                disc=2*(inner+.06)**2-rel*rel
                if disc<=0:
                    continue
                hi=min(hi,(-rel+sqrt(disc))*.5)
                if rel>inner+.06:
                    lo=max(lo,(-rel-sqrt(disc))*.5)
            if hi-lo<.1:
                continue
            m.slab(INK,[(x+sign*a,y+h+a+b) for a,b in
                        ((lo,-.116),(hi,-.116),(hi,.116),(lo,.116))],z-.285-.052*sign,.18)


def banner(m,x,y,z,large=True):
    h=5.4 if large else 3.7
    if large:
        from batShield import pennant
        m.turn(INK,x,z,[(y,.16),(y+h,.16),(y+h+.16,.1)],14)
        pennant(m,x,y+h,z)
    else:
        from flagPiece import pair
        pair(m,x,y,z,h,INK,RED,BRASS)




def wing(m,x,wide=8,windowed=False):
    """A low hinged section with a two-course foot, inset stone and a parapet."""
    m.brick(INK,x,-1.6,0,wide,2.4,3)
    m.brick(SHALE,x,.8,0,wide,1.2,3)
    for row in range(4):
        lengths = (2,wide-4,2) if row%2 else (wide/2,wide/2)
        left = x-wide/2
        for i,w in enumerate(lengths):
            m.brick(ASH if (i+row)%3 else STONE,left+w*.5,2+row*1.2,0,w,1.2,2)
            left+=w
    m.brick(INK,x,6.8,0,wide,.8,3)
    merlons(m,x,7.6,-1,wide//2)
    if windowed:
        window(m,x,2,-1.14)
    else:
        crest(m,x,4.42,-1.14,.98)


def spire(m,x,bottom):
    """Four real planes with a shallow eave and steep second red roof slope."""
    m.brick(INK,x,bottom,0,8,.8,7)
    layers = ((bottom+.8,3.94),(bottom+2,2.45),(bottom+6.8,.94))
    for tier,((ya,ra),(yb,rb)) in enumerate(zip(layers,layers[1:])):
        ends = ((-1,-1),(1,-1),(1,1),(-1,1))
        for j,(a,b) in enumerate(ends):
            u,v=ends[j-1]
            m.face(RED if j%2 else WINE,
                   [(x+u*ra,ya,v*ra),(x+a*ra,ya,b*ra),(x+a*rb,yb,b*rb),(x+u*rb,yb,v*rb)],
                   (u+a,0,v+b))
    m.brick(INK,x,bottom+6.8,0,2,.8,2)
    for side in (-1,1):
        # Clip-mounted black bat ornaments on the roof ledges.
        m.brick(INK,x+3.5*side,bottom+.8,-2.98,1,1.2,1)
        ornament(m,x+3.5*side,bottom+2,-3.15,1.47)
    banner(m,x,bottom+7.6,0,False)


def watchtower():
    """A short arched guard hall and a separate cap from the tall keep."""
    m=Mold()
    for side in (-1,1):
        wing(m,8*side,8,side==1)
        x=13*side
        m.brick(INK,x,-1.6,0,2,9.2,4)
        m.brick(STONE,x,7.6,0,2,1.2,4)
        m.torch(x,8.8,-.5)
        x=3*side
        m.brick(SHALE,x,-1.6,0,2,4,6)
        m.brick(INK,x,2.4,0,2,4.8,5)
        m.brick(ASH,x,7.2,0,2,3.6,5)
        m.turn(INK,x,-2.65,[(2.4,.64),(2.84,.64),(3.3,.49),(6.84,.49),(7.2,.71)],20)
    arch(m,0,7.2,0,2,5,1.6,ASH)
    m.brick(INK,0,10.8,0,10,1.2,7)
    merlons(m,0,12,-3,5)
    m.brick(SHALE,0,12,0,6,6,5)
    window(m,0,12.8,-2.66)
    for side in (-1,1):
        u=3*side
        m.slab(STONE,[(u,12),(u+side,12),(u+side,13.2),(u,15.6)],0,5)
        m.brick(INK,u+side*.5,15.6,0,1,2.4,5.22)
        # The extra plate straddles the gallery at the base of the roof.
        # Keep the torch between the flared support and the bat ornament.
        m.brick(INK,side*5.5,11.2,-1.5,1,.8,2)
        m.brick(ASH,side*5,12,-1.5,2,.4,2)
        m.torch(side*5,12.4,-1.5)
    spire(m,0,18)
    return m


def gatehouse():
    """Two stories of open arches and a raised brown portcullis."""
    m=Mold()
    for side in (-1,1):
        wing(m,10*side,8,True)
        # The last two studs belong to the torch pier. Build the shorter
        # six-stud run next to it instead of burying the jamb in the pier.
        wing(m,19*side,6,False)
        x=5*side
        m.brick(INK,x,-1.6,0,2,8.8,6)
        m.brick(ASH,x,7.2,0,2,4.8,5)
        m.brick(INK,x,12,0,2,4.8,5)
        m.brick(STONE,x,16.8,0,2,4.8,5)
        m.brick(WINE,x,5.6,-3.24,2,.8,.5)
        crest(m,x,8.76,-2.97,.99)
        m.brick(STONE,x,21.6,0,2,1.2,5)
        m.brick(RED,x,22.8,0,2,1.2,2)
        banner(m,x,24,0,side<0)
        m.brick(INK,x,17.2,-3,2,.8,1)
        ornament(m,x,18,-3.10,1.7)
        x=15*side
        m.brick(INK,x,-1.6,-1.5,2,8.4,3)
        m.brick(RED,x,6.8,-1.5,2,.8,3)
        m.brick(SHALE,x,7.6,-1.5,2,1.2,3)
        m.torch(x,8.8,-1.5)
        for j in (0,1):
            x=(6.5+j)*side
            m.brick(STONE,x,8.8,-.6,1,3.2-j*1.2,3)
    for y in (7.2,16.8):
        arch(m,0,y,0,4,5,.8)
    for x in range(-4,5):
        m.brick(OAK,x,3.8,-1,.28,16.5,.29)
        m.slab(INK,[(x-.24,3.9),(x,3.18),(x+.24,3.9)],-1,.43)
        m.brick(BRASS,x,4.48,-1.46,.19,.21,.14)
    for y in (4.32,8.7,14,17.7):
        m.brick(OAK,0,y,-1.24,9,.54,.38)
    m.brick(INK,0,12,0,13,.8,7)
    merlons(m,0,12.8,-3,4)
    for side in (-1,1):
        # Outboard sockets leave the portcullis and the upper bat clips free.
        m.brick(SHALE,side*7.5,10.8,-1.1,1,1.2,2)
        m.brick(INK,side*7.5,12,-1.5,2,.8,2)
        m.brick(RED,side*7.5,12.8,-1.5,2,.4,2)
        m.torch(side*7.5,13.2,-1.5)
    m.brick(INK,0,21.6,0,8,.4,5)
    merlons(m,0,22,-2,4)
    return m


def curtain():
    m=Mold()
    for j in (-1,0,1):
        wing(m,j*8,8,j!=0)
    for side in (-1,1):
        x=13*side
        m.brick(INK,x,-1.6,0,2,9.2,4)
        m.brick(RED,x,6.8,-2.1,1.92,.76,.4)
        m.brick(STONE,x,7.6,0,2,1.2,4)
        m.torch(x,8.8,0)
    banner(m,.5,7.6,.5)
    return m


def beacon():
    """The upper chamber of the tall reference tower on a low, round bastion."""
    m=Mold()
    for side in (-1,1):
        wing(m,9*side,8,side>0)
        x=4*side
        m.brick(SHALE,x,-1.6,0,2,4,6)
        m.brick(INK,x,2.4,0,2,6,6)
        m.brick(STONE,x,8.4,0,2,3.6,6)
        m.brick(WINE,x,10.8,-3.14,1.92,1.16,.34)
        m.torch(x,12,-1.5)
        m.turn(STONE,x*.625,0,[(11.6,.74),(12,.74),(12.6,.5),(16.8,.5),(17.4,.79)],20)
    m.turn(SHALE,0,0,[(-1.6,3.1),(.3,3.1),(.44,2.98),(1.12,2.98),
                       (1.27,2.94),(8.8,2.94),(9.6,3.75)],32)
    m.turn(INK,0,0,[(9.6,3.84),(10.4,3.84),(10.8,3.62)],32)
    m.turn(RED,0,0,[(10.8,3.53),(11.2,3.53)],32)
    m.turn(BRASS,0,0,[(11.2,1.2),(11.6,1.2)],24)
    m.turn(OAK,0,0,[(11.6,.88),(12,.88),(12.23,.65),(13.6,.65),(13.92,.98)],24)
    m.turn(BRASS,0,0,[(13.92,1),(14.4,1)],24)
    m.turn(AMBER,0,0,[(15.46+1.29*sin(a),1.29*cos(a))
                       for a in np.linspace(-1.49,1.49,15)],28)
    m.brick(INK,0,17.4,0,7,.8,5)
    merlons(m,0,18.2,-2,4)
    banner(m,-3,18.2,0)
    crest(m,0,5.55,-2.95,1.64)
    return m


def arcade():
    """A four-window gallery with a high central banner and deep foundations."""
    m=Mold()
    m.brick(INK,0,-4,0,28,4.8,3)
    # Four six-stud bays, three one-stud piers and two half-stud end
    # reveals. Butt the masonry up to the columns so the caps and pillars
    # are the only exposed surfaces, even from a raking camera.
    for x in (-10.5,-3.5,3.5,10.5):
        center=x if abs(x)<7 else x*10.25/10.5
        width=6 if abs(x)<7 else 5.5
        m.brick(SHALE,center,.8,0,width,1.2,3)
        m.brick(ASH,center,2,0,width,4.8,2)
        window(m,x,2,-1.14)
    for x in (-13.5,-7,0,7,13.5):
        m.brick(STONE,x,.8,-.25,1,4.8,3.5)
        m.brick(INK,x,5.6,-.4,1,1.2,3.8)
        m.brick(RED,x,5.64,-2.31,.92,.36,.16)
    m.brick(INK,0,6.8,0,28,.8,3)
    merlons(m,0,7.6,-1,14)
    return m


def round_tower():
    """Drum tower with stepped corbels and a circular studded parapet."""
    m=Mold()
    for side in (-1,1):
        x=side*10
        wing(m,x,8,side<0)
        m.brick(INK,x,-4,0,8,2.4,3)
        m.brick(INK,side*5,-4,0,2,11.6,3)
    m.turn(INK,0,0,[(-4,5.6),(.8,5.6),(2.0,4.8)],36)
    m.turn(ASH,0,0,[(2,4.8),(8,4.8)],36)
    m.turn(INK,0,0,[(8,4.89),(8.8,4.89),(9.6,4.52)],36)
    m.turn(STONE,0,0,[(9.6,4.52),(12,4.52),(14.4,5.62)],36)
    m.turn(INK,0,0,[(14.4,5.87),(15.2,5.87)],36)
    m.turn(STONE,0,0,[(15.2,5.77),(16,5.77)],36)
    crest(m,0,5.19,-4.88,1.33)
    for i in range(16):
        a=i*pi/8
        u,w=cos(a),sin(a)
        x,z=5*u,5*w
        if i%2:
            m.slab(STONE,[(x-.67,16),(x+.67,16),(x+.67,17.2),(x-.67,17.2)],z,1.34)
        m.stud(STONE,x,17.2 if i%2 else 16,z)
        if not i%2:
            # Slim dark arrow loops spaced around the cylindrical keep.
            m.turn(INK,4.49*u,4.49*w,[(9.9,.24),(11.96,.24)],12)
    m.turn(SHALE,0,0,[(16,2.4),(17.2,2.4),(18,1.78)],24)
    m.torch(0,18,0)
    return m


def portico():
    """Lower half of the reference tower, with two open arches and a banner."""
    m=Mold()
    for side in (-1,1):
        wing(m,10*side,8,True)
        m.brick(INK,10*side,-4,0,8,2.4,3)
    for x in (-5,0,5):
        m.brick(INK,x,-4,0,2,6,4)
        m.brick(STONE,x,2,0,2,5,4)
        m.brick(SHALE,x,7,0,2,2,4)
        m.brick(INK,x,5.8,-2,2.12,1.16,1)
        crest(m,x,4.23,-2.11,.64)
    for x in (-2.5,2.5):
        arch(m,x,7,0,1.5,4,.5)
        for a in (-1,0,1):
            m.brick(OAK,x+a,.12,-.2,.22,8.23,.23)
        for y in (1.9,4.75):
            m.brick(OAK,x,y,-.32,3.2,.3,.24)
    m.brick(INK,0,9,0,12,.8,5)
    merlons(m,0,9.8,-2,6)
    for x in (-5,5):
        m.brick(STONE,x,9.8,.5,2,1.2,2)
        m.brick(RED,x,11,.5,2,.8,2)
        banner(m,x,11.8,.5,x<0)
    return m


def guardrail():
    m=Mold()
    m.brick(INK,0,-1.6,0,24,2.4,2)
    for i in range(6):
        x=i*4-10
        m.brick(ASH if i%2 else STONE,x,.8,0,4,1.2,2)
    m.brick(RED,0,2,0,24,.4,2)
    for i in range(3):
        merlons(m,i*8-8,2.4,0,4)
    for x in (-10,10):
        m.brick(INK,x,0,-.65,1.92,3.6,1)
        crest(m,x,1.95,-1.22,.72)
    return m


def sconce():
    # Bottom mounts above the highest part of a car. The rear plugs seat into
    # the tunnel wall even where the wall's slope varies between triangles.
    m=Mold()
    m.brick(INK,0,0,.55,5,8.4,3)
    m.brick(SHALE,0,7.2,3,4,2,2.8)
    for side in (-1,1):
        x=3*side
        m.brick(STONE,x,0,.15,1,9.6,3)
        m.brick(RED,x,1.2,-1.48,.92,.8,.43)
        m.stud(STONE,x,10,-.46)
    m.brick(ASH,0,8.4,.55,5,1.2,3)
    m.brick(INK,0,9.6,.55,7,.4,3)
    crest(m,0,5.67,-1,1.22)
    m.brick(ASH,0,.4,-1.95,2,.8,4)
    m.torch(0,1.2,-3.19)
    return m

# (module, x, y, z, yaw). X,Z are world coordinates. Each module has its own
# culling pivot and instances share vertex buffers in the cast.
LANDMARKS = (
    ('gate', -267, -22, 42, 1.59),
    ('lens', -340, -10.44, 102, 2.35),
    ('keep', -495, -16.32, 285, -.71),
    ('gate', -530, -16.34, 336, .05),
    ('wall', -729, -16.46, 339, 0),
    ('keep', -757, -16.32, 322, 1.56),
    ('gate', -746, -16.32, 212, pi),
    ('wall', -762, -16.32, 280, pi/2),
    ('keep', -779, -16.32, 298, -1.35),
    ('wall', -757, -16.32, 374, -2.81),
    ('keep', -617, -12.68, 391, -1.58),
    ('wall', -644, -38.05, 165, 2.63),
    ('keep', -609, -36.92, 96, .19),
    ('gate', -586, -36.67, 122, 3.07),
    ('lens', -573, -36.93, 99, -.13),
    ('wall', -479, -37.26, 33, -.86),
)

# Short runs on the shoulders. The two ends are separated at each bend.
RAILS=(
    (-498.5, -16.81, 278.5, -1.002, 3),
    (-513.2, -16.86, 300.5, -.96, 2),
    (-513.4, -16.86, 246.2, 2.16, 3),
    (-717.2, -16.32, 263, -1.50, 3),
    (-759.25, -16.32, 265, 1.43, 2),
    (-783, -16.32, 282, -1.52, 3),
    (-782.7, -16.32, 304, -1.52, 2),
    (-602, -37.12, 93, .07, 2),
)
# The gallery, portico and drum tower use a common 28-stud frontage.
# Each run joins a central landmark at its uncovered end studs. Left/right
# lists proceed outwards. A break leaves space for an actor route or a bank.
WIDTHS = {'gate':44,'lens':26}
WINGS = (
    (0, ('hall','round'), ()),
    (1, (), ('hall',)),
    (2, ('hall',), ('port','hall','round')),
    (3, ('hall','round'), ('hall','keep')),
    (4, ('hall','round'), ('port','hall')),
    (5, ('hall','port'), ('hall','round')),
    (6, ('hall','keep','port'), ('hall','round','keep')),
    (7, ('hall','port'), ('port','hall')),
    (8, ('hall',), ('hall','port')),
    (9, (), ('round',)),
    (10, ('hall','port'), ('hall',)),
    (11, ('hall','port'), ('hall',)),
    (12, ('hall',), ('port','hall')),
    (13, ('hall','round'), ('port',)),
    (14, ('hall',), ('hall','round')),
    (15, ('hall',), ()),
)

# Additional fortifications set back from the inside of each turn.
CITADELS = (
    (-514,-16.32,234,2.19, ('round','hall','keep','hall','port')),
    (-542,-16.35,286,2.19, ('hall','port','round')),
    (-575,-15.4,307,3.13, ('port','hall','round')),
    (-680,-14.90,308,3.15, ('round','hall','port')),
    (-711,-16.32,290,-1.56, ('hall','keep','hall')),
    (-715,-16.32,247,-1.66, ('hall','port','round','hall','keep')),
    (-775.3,-16.32,344,-1.51, ('hall','round','hall')),
    (-709,-17.48,367,3.1, ('round','hall','port','hall')),
    (-645,-14.99,415,-.16, ('hall','round','hall')),
    (-600,-36.45,24,1.63, ('hall','port','round')),
)


def extensions():
    def run(x,y,z,a,offset,parts,side=1):
        for name in parts:
            width=WIDTHS.get(name,28)
            d=side*PITCH*(offset+width/2)
            # The outer portico on the second cavern bank steps up one brick.
            step=1.2*PITCH if (x,z)==(-644,165) and name=='port' else 0.
            yield name,x+cos(a)*d,y+step,z+sin(a)*d,a
            offset+=width
    for i,left,right in WINGS:
        key,x,y,z,a=LANDMARKS[i]
        half=WIDTHS.get(key,28)/2
        yield from run(x,y,z,a,half,left,-1)
        yield from run(x,y,z,a,half,right)
    for x,y,z,a,parts in CITADELS:
        half=sum(WIDTHS.get(n,28) for n in parts)/2
        yield from run(x,y,z,a,-half,parts)



def placements():
    yield from LANDMARKS
    yield from extensions()
    for x,y,z,yaw,count in RAILS:
        for i in range(count):
            shift=(i-(count-1)/2)*PITCH*24
            yield 'rail',x+shift*cos(yaw),y,z+shift*sin(yaw),yaw
    # Brackets in the two broad caverns follow the local wall normals.
    for x,y,z,yaw in (
        (-202,-20,-5.81,-2.901), (-195,-20,39.45,-.993),
        (-244,-20,4.93,2.724), (-374,-7.1,98.02,2.246),
        (-606,-34,208.85,-.295), (-561,-34,153.47,-1.077),
        (-470,-34,-86.4,2.766), (-410,-29,-101.48,3.129),
        (-353,-18,14.44,-.224), (-337,-13,-102.43,3.129),
        (-281,-2,4.41,-.224), (-265,2,-103.38,3.129),
        (-220,4.2,-76,-2.482), (-205,4.2,-18.78,-.346),
        (-192,4,-54.28,-2.482),
    ):
        yield 'torch',x,y,z,yaw
    # A pair of bracket torches above the race envelope on each measured
    # wall. On the descents we follow the local floor heights. Stop well
    # before the funnels where the walls narrow around the moving doors.
    for x,y,left,right in (
        (-83,-5.19,-3.49,13.69), (-98,-8.84,-3.21,13.49),
        (-113,-12.86,-3.09,13.42), (-128,-15.5,-2.98,13.36),
        (-143,-15.5,-2.94,13.2),
        (-146,-5.09,-43.63,-26.54), (-126,-4.18,-43.31,-26.67),
        (-106,-2.35,-43.13,-26.57), (-86,2.05,-43.06,-26.95),
    ):
        yield 'torch',x,y+.60,left,pi
        yield 'torch',x,y+.60,right,0
    for z,y,left,right in ((251,-36.63,-639.06,-621.88),
                           (235,-33.22,-638.82,-622.11),
                           (224,-30.14,-638.6,-622.37)):
        yield 'torch',left,y+.60,z,pi/2
        yield 'torch',right,y+.60,z,-pi/2


def models():
    return {k:fn() for k,fn in (('fire',flame),('gate',gatehouse),('keep',watchtower),
                                ('lens',beacon),('wall',curtain),('rail',guardrail),('torch',sconce),
                                ('hall',arcade),('round',round_tower),('port',portico))}


def fire_tracks(lights,world):
    """Pose the molded trans-orange piece around the peg in the cup.

    The mesh origin remains the emitter center. Only the peg inside the
    socket is fixed, so light follows the tip slightly without sliding the peg.
    """
    from cast import G, matrix, track
    if not lights:
        return
    if '~bat_fire' not in G:
        G['~bat_fire']=list(flame().geometry())
    pivot=1.54*PITCH
    for socket in lights:
        origin=matrix(*(np.asarray(socket)*PITCH)) @ world
        x,y,z=origin[3,:3]
        phase=x*.713+z*.451+y*.363
        period=5.32+.59*cos(phase*1.41)+.38*sin(phase*.87)
        poses=[]
        for theta in np.linspace(0,2*pi,61):
            t=theta+phase
            turn=.59*sin(t)+.09*sin(2*t+.36)
            lean=.036*cos(t+.51)
            roll=.053*sin(2*t-.72)
            rotation=matrix(yaw=turn,rx=lean,rz=roll)
            poses.append(matrix(y=pivot) @ rotation @ matrix(y=-pivot) @ origin)
        poses[-1]=poses[0]
        track('~bat_fire',poses,0,period,741)


def register():
    from cast import G, matrix, track
    kit = models()
    for name, shape in kit.items():
        G['~bat_'+name] = list(shape.geometry())
        G['~bat_lit_'+name] = list(shape.geometry(True))
    for name,x,y,z,yaw in placements():
        world = matrix(x,y,z,yaw)
        track('~bat_'+name,world,0,1,740)
        if G['~bat_lit_'+name]:
            track('~bat_lit_'+name,world,0,1,742)
        # Metadata only. The renderer reads these points for the illuminated
        # lattice windows without submitting another copy of the mesh.
        for position in kit[name].windows:
            track('~bat_lit_'+name,matrix(*(np.asarray(position)*PITCH)) @ world,0,1,743)
        fire_tracks(kit[name].lights,world)

