"""Freestanding police counter objects. All dimensions are local to the part.

The tabletop is y=0. Points use +Y down, +Z facing the customer. The
renderer expects lighting normals in world axes (+Y up, -Z forward).
"""
from math import pi, sin, cos, hypot


def course(s,x,t,r,b,z,depth,c,n):
    """A row of molded parts. Adjacent bevels form the brick breaks."""
    span=(r-x)/n
    for i in range(n):
        s.block(x+i*span+.032,t,x+(i+1)*span-.032,b,z,c,depth,.75)


def cap(s,x,y,z,pitch,n,c,skip=()):
    """One plate with an exposed edge of studs. Y locates the top face."""
    width=n*pitch
    course(s,x,y,x+width,y+pitch*.4,z,pitch,c,max(1,n//4))
    for j in range(n):
        if j not in skip:
            u=x+(j+.5)*pitch
            _lathe(s,u,y,z-.5*pitch,[(pitch*.30,-.03),(pitch*.30,.152*pitch),
                    (pitch*.272,.18*pitch)],c,n=18)


def pier(s,x,t,b,z,pitch,width,c,base,crown):
    """Pilaster with two interlocking brick lengths and a stepped base."""
    w=pitch*width*.5
    s.block(x-w-2,b-pitch,x+w+2,b,z+3,base,pitch+4,.8)
    s.block(x-w-3,b-pitch*1.4,x+w+3,b-pitch,z+4,crown,pitch+6,.68)
    s.block(x-w-3,t,x+w+3,t+pitch*.4,z+5,crown,pitch+6,.68)
    s.block(x-w-1,t+pitch*.4,x+w+1,t+pitch,z+2,base,pitch+3,.72)
    n=max(1,round(((b-t)/pitch-2.4)/1.2))
    d=(b-t-pitch*2.4)/n
    for i in range(n):
        u=t+pitch+i*d
        course(s,x-w,u,x+w,u+d,z,pitch,c,2 if width==2 and i%2 else 1)


def _face(m, pts, c, ns, mat=0):
    m.poly(pts,c,mat,[(x,-y,-z) for x,y,z in ns])


def _join(m,a,b,c,na,nb,mat=0):
    for j in range(len(a)):
        _face(m,[a[j-1],a[j],b[j],b[j-1]],c,
              [na[j-1],na[j],nb[j],nb[j-1]],mat)


def _lathe(m,x,y,z,profile,c,front=False,n=32,mat=0):
    """Radius / axial station, from foot to crown or from rear to front."""
    circle=[(cos(2*pi*j/n),sin(2*pi*j/n)) for j in range(n)]
    for i,(r,h) in enumerate(profile):
        ring=[(x+r*u,y+r*v,z+h) if front else (x+r*u,y-h,z+r*v) for u,v in circle]
        if i:
            a,b=profile[i-1]
            d=hypot(h-b,r-a)
            u,v=(h-b)/d,(r-a)/d
            ns=[(u*dx,u*dz,-v) if front else (u*dx,v,u*dz) for dx,dz in circle]
            _join(m,old,ring,c,ns,ns,mat)
        old=ring
        if r and i in (0,len(profile)-1):
            s=1 if i else -1
            _face(m,ring,c,[(0,0,s) if front else (0,-s,0)]*n,mat)


def _brick(m,l,t,r,b,back,front,c,rad=1,mat=0):
    """Closed moulding with a radiused silhouette and two bevels."""
    rad=min(rad,.49*(b-t),.49*(r-l))
    cham=min(.65,rad*.44,(front-back)*.29)
    arcs=[]
    for i,(x,y) in enumerate(((r-rad,b-rad),(l+rad,b-rad),
                               (l+rad,t+rad),(r-rad,t+rad))):
        steps=6 if rad>1.5 else 2
        for j in range(steps+1):
            a=(i+j/steps)*pi/2
            arcs.append((x,y,cos(a),sin(a)))
    for j,(z,d) in enumerate(((back,cham),(back+cham,0),(front-cham,0),(front,cham))):
        ring=[(x+(rad-d)*u,y+(rad-d)*v,z) for x,y,u,v in arcs]
        if j:
            w=j-2
            ns=[(u/hypot(1,w),v/hypot(1,w),w/hypot(1,w)) for x,y,u,v in arcs]
            _join(m,old,ring,c,ns,ns,mat)
        if j in (0,3):
            _face(m,ring,c,[(0,0,1 if j else -1)]*len(arcs),mat)
        old=ring


def coffee(m):
    silver,gray,cavity='bacce1','72849a','152231'
    porcelain='fafcfb'
    # Circular base, drip grate, rear housing and wrap-around uprights.
    _lathe(m,0,0,0,[(21,0),(22.8,1),(22.8,5),(22,6)],gray,n=48)
    _lathe(m,0,-6,7,[(14.5,0),(14.5,1),(14,1.55)],cavity)
    for x in range(-9,10,3):
        _brick(m,x-.65,-7.9,x+.65,-7.45,1,17,silver,.2)
    _brick(m,-17,-70,17,-4,-15,-6,gray,3)
    _brick(m,-16,-66,16,-6,-6.5,-5,cavity,1.5)
    for x in (-18,18):
        _brick(m,x-3.5,-72,x+3.5,-5,-7,7,silver,2)
    # Lid, red plunger and tapered filter assembly over the mug.
    _lathe(m,0,-69,0,[(21,0),(22.8,1.2),(22.8,14),(22,15)],silver,n=48)
    _lathe(m,0,-84,0,[(10.9,0),(10.9,6),(10.1,6.8)],'d41020')
    _lathe(m,0,-90,0,[(5,0),(5,3.3),(4.4,4)],'a41018')
    _lathe(m,0,0,7,[(4,44),(4.4,45),(4.4,49),(8,49),(12,65),(13,66),(13,69)],gray)
    _lathe(m,0,0,7,[(12.6,65),(14,66),(14,69)],silver)
    # A real open mug with a rolled rim, recessed coffee and a through handle.
    _lathe(m,-1,-7.9,8,[(9.4,0),(10.6,1),(11.4,21.6),(11.1,22.2),
                        (9.7,22.2),(9.4,21.6),(8.7,2)],porcelain,n=40)
    _lathe(m,-1,-7.9,8,[(9,20),(9.43,20.4),(9.4,20.75)],'64321c')
    for y in (-27,-14):
        _brick(m,8.7,y-1.45,17,y+1.45,8,11.5,porcelain,1.4)
    _brick(m,14.4,-28.4,17.55,-12.6,8,11.5,porcelain,1.5)


def _pastry(m,x,c):
    # Lean the rings against the back fold. Keep the hole clear all the
    # way through. The lower tangent rests on the wax paper at y=-2.35.
    tilt=-.52
    for i in range(29):
        a=i*pi/14
        ring,ns=[],[]
        for j in range(14):
            b=j*pi/7
            u,v,w=cos(a)*cos(b),sin(a)*cos(b),sin(b)
            dv=v*cos(tilt)+w*sin(tilt)
            dw=w*cos(tilt)-v*sin(tilt)
            ns.append((u,dv,dw))
            ring.append((x+6.2*cos(a)+3.45*u,
                         -11.18+6.2*sin(a)*cos(tilt)+3.45*dv,
                         4-6.2*sin(a)*sin(tilt)+3.45*dw))
        if i:_join(m,old,ring,c,old_ns,ns)
        old,old_ns=ring,ns


def box(m):
    pink,fold,lining='f26883','c12f55','ffe4cf'
    # Folded tray, with side walls inside the front and back returns.
    _brick(m,-33,-2,33,0,-15,20,fold,.7)
    _brick(m,-31,-2.35,31,-1.95,-13,18,lining,.15)
    _brick(m,-33,-12,33,-1.8,-15,-13,fold,.5)
    for x in (-33,31):
        _brick(m,x,-12,x+2,-1.8,-13,18,pink,.55)
    _brick(m,-33,-11,33,-1.8,18,20,fold,.7)
    _brick(m,-33,-12,33,-10,18,20.5,pink,.5)
    _brick(m,-6,-11,6,-5,20,21,pink,1)
    # Both skins and all four edges of the opened lid share the same hinge.
    class Lid:
        def poly(self,points,c,mat,ns):
            a=.19
            def rot(y,z):return y*cos(a)-z*sin(a),z*cos(a)+y*sin(a)
            pts=[(x,u-11,v-14) for x,y,z in points for u,v in [rot(y,z)]]
            m.poly(pts,c,mat,[(x,*rot(y,z)) for x,y,z in ns])
    lid=Lid()
    _brick(lid,-33,-38,33,0,-1,1,pink,1.5)
    _brick(lid,-31,-36,31,-2,1,1.16,'fb8b9e',1)
    for x,c in ((-20,'da8426'),(0,'ffbf51'),(20,'ca6b1b')):
        _pastry(m,x,c)


def radio(m):
    navy,edge,amber,gold='101c2a','3c4d63','eb8106','f6a40e'
    for x in (-33,33):
        _brick(m,x-8,-4,x+8,0,-17,10,navy,1.5)
    _brick(m,-47,-57,47,-3,-20,11,navy,5)
    _brick(m,-41,-60,41,-53,-18,8,navy,3)
    for x in (-33,-16.5,0,16.5,33):m.stud(x,-62.94,-3.5,4.95,navy)
    _brick(m,-41,-54,41,-18,11,12.5,edge,1.6)
    _brick(m,-35,-51,35,-21,12.5,14.5,gold,1.5)
    _brick(m,-32,-49,32,-22,14.5,15.3,amber,.85)
    for j in range(8):
        y=-47+3.15*j
        _brick(m,-29,y,29,y+1.55,15.3,16.35,'ffbf43',.65)
    _brick(m,-43,-23,43,-4,11,16,gold,1.3)
    _brick(m,-17,-18,17,-10,16,16.6,navy,.55)
    for j in range(8):
        x=-14+j*4
        _brick(m,x-.48,-16,x+.48,-12,16.6,16.9,'ffdf57',.18,1)
    for x in (-29,29):
        _lathe(m,x,-13.5,16,[(7.15,0),(7.15,1.8),(6.6,2.25)],edge,True)
        _lathe(m,x,-13.5,18,[(5.65,0),(5.65,2.2),(5.1,2.7)],navy,True)
        _brick(m,x-.46,-18,x+.46,-14,20.7,21,'fffbdc',.3)
