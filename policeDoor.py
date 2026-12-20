"""Police tower lift, in mounting-wall coordinates. The glazed leaf looks
through a cutout into the actual tiled landing and equipment recess.
"""
from math import cos, sin, pi

INK, NAVY, STEEL = '101926', '1c3046', '667d97'
SILVER, WHITE, BLUE = 'a4bad1', 'f7fafc', '1766ad'
RED, RUBY, LIGHT = 'c11925', '721621', 'ff3028'


def relief(m, points, front, back, color, mat=0):
    """Convex plaque with vertical returns. All artwork is part geometry."""
    top=[(x,y,front) for x,y in points]
    base=[(x,y,back) for x,y in points]
    m.poly(top,color,mat)
    for j in range(len(top)):
        m.poly([base[j-1],base[j],top[j],top[j-1]],color,mat)


def lens(m,x,y,z,r,depth,c,mat=0,n=28):
    """Turned button with a small rolled lip."""
    circle=[(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)]
    def rim(radius,h):
        return [(x+radius*u,y+radius*v,z-h) for u,v in circle]
    side=[(u,-v,0) for u,v in circle]
    face=[(0,0,-1)]*n
    bevel=min(.13*r,depth*.47)
    base,lip,cap=rim(r,depth),rim(r,bevel),rim(r-bevel,0)
    for a,b,A,B in ((base,lip,side,side),(lip,cap,side,face)):
        for i in range(n):
            m.poly([a[i-1],a[i],b[i],b[i-1]],c,mat,[A[i-1],A[i],B[i],B[i-1]])
    m.poly(cap,c,mat,face)


def word(m):
    """Raised italic sans-serif capitals. Keep the counters open."""
    def point(x,y):return x-.115*(y-6),y-107
    def stroke(poly):relief(m,[point(x,y) for x,y in poly],10.65,9.26,INK)
    def bar(x,y,u,v):stroke([(x,y),(u,y),(u,v),(x,v)])
    def arc(x,y,w,h,a,b,n):
        def pt(i,r):
            t=a+(b-a)*i/n
            return point(x+(w-r)*cos(t),y+(h-r)*sin(t))
        def band(i,z):return [(*pt(i,r),z) for r in (0,2.36)]
        for i in range(n):
            a1,a2=band(i,10.65),band(i+1,10.65)
            b1,b2=band(i,9.26),band(i+1,9.26)
            m.poly([*a1,*a2[::-1]],INK)
            for k in (0,1):m.poly([a1[k],b1[k],b2[k],a2[k]],INK)
        if b-a<6.28:
            for i in (0,n):m.poly([*band(i,10.65),*band(i,9.26)[::-1]],INK)
    bar(-24,0,-21.45,12)
    bar(-21.45,0,-18.8,2.36)
    bar(-21.45,5.24,-18.8,7.6)
    arc(-18.8,3.8,3.78,3.8,-pi/2,pi/2,14)
    arc(-8.83,6,5.23,6.18,0,2*pi,32)
    bar(-2.26,0,.28,12)
    bar(.28,9.6,5.54,12)
    bar(6.81,0,9.36,12)
    arc(15.8,6,5.12,6.18,.53,2*pi-.53,27)
    bar(22,0,24.54,12)
    for y,w in ((0,5.6),(4.82,4.94),(9.64,5.6)):bar(24.54,y,24.54+w,y+2.36)


def flight_sign(m):
    B=m.block
    B(-26,-256,26,-224,5,STEEL,5,1.1)
    B(-24.7,-254.7,24.7,-225.3,6,SILVER,1.6,.5)
    B(-23,-253,23,-227,6.8,WHITE,1.4,.4)
    def shape(pts,color=INK,z=8.6):
        relief(m,[(x,y-240) for x,y in pts],z,6.72,color)
    # Cabin, landing skids and tapering tail boom.
    shape([(-16,3),(-14,-1.2),(-10.5,-4.2),(-2.3,-4.2),(2,-1.2),
           (.4,3.2),(-3,5.5),(-14,5.5)])
    shape([(-14,1.7),(-12.6,-1),(-10,-2.8),(-7.8,-2.8),(-7.8,1.7)],BLUE,9)
    shape([(-6.7,-2.8),(-3,-2.8),(-2,1.7),(-6.7,1.7)],BLUE,9)
    shape([(1,-1.2),(15,-3.5),(16,-1.5),(.5,2.3)],INK,8.3)
    shape([(12,-3),(14,-7),(15.5,-7),(16.3,-1.5)],INK,8.4)
    for x in (-12,-4):B(x-1,-234.6,x+.4,-232.5,8.3,INK,1.6,.18)
    shape([(-18,6),(-15.7,7.35),(-.2,7.35),(-.2,8.7),(-16.3,8.7),(-18,7.4)])
    B(-7.5,-247.5,-5.5,-244,8.25,INK,1.6,.2)
    B(-21,-248.7,8,-247.2,8.7,INK,2,.26)
    for i in range(3):
        a=i*2*pi/3-.2
        shape([(15.3+u*cos(a)-v*sin(a),-2.2+u*sin(a)+v*cos(a))
               for u,v in ((.5,-.62),(4.2,-.48),(4.2,.49),(.5,.62))],INK,9.2)
    lens(m,15.3,-242.2,9.8,1.15,1.6,STEEL,n=14)


def landing(m):
    B=m.block
    # Recessed lift car. Its floor and both returns meet the threshold.
    B(-38,-220,38,-3,-72,NAVY,3,.6)
    for x in (-37,34):B(x,-216,x+3,-4,1,STEEL,74,.5)
    B(-35,-219,35,-215,1,STEEL,74,.5)
    B(-35,-5,35,0,1,NAVY,74,.35)
    for j in range(8):
        for i in range(3):
            x=-34+i*22.67
            y=-215+j*26.2
            B(x,y,x+22.65,y+26.18,-69,('748ea7','829bb0')[(i+j)%2],3.3,.46)
    B(-34,-211,34,-201,-64,NAVY,6,.7)
    B(-28,-209,28,-204,-63,'b0efff',2,.4,1)
    # Inset red equipment casing and two chromed side rails.
    for x in (-29,29):
        B(x-2.4,-200,x+2.4,-7,-62,STEEL,8,.75)
        B(x-.86,-198,x+.86,-10,-61,SILVER,1.6,.35)
    B(-25,-165,25,-123,-57,RUBY,13,1.1)
    B(-23,-162,23,-126,-53,RED,5,1)
    B(-20,-159,20,-150,-51,NAVY,3,.55)
    for i in range(6):B(-17+i*6,-156,-13+i*6,-153,-50,SILVER,2,.45)
    B(-14,-143,14,-137,-48,RUBY,6,.85)
    B(-12,-142,12,-139,-46,SILVER,4,.7)
    B(-34,-114,34,-109,-59,BLUE,11,.7)
    B(-34,-21,34,-6,-63,NAVY,7,.45)
    for i in range(4):
        for j in range(4):
            x=-34+17*i;z=-17.5*j
            B(x,-6.6,x+16.98,-4,z,STEEL,17.48,.33)
            lens_floor(m,x+8.5,z-8.75)


def lens_floor(m,x,z):
    # Exposed studs are vertical, perpendicular to the landing floor.
    n=18
    arc=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    def ring(y,r):return [(x+r*a,y,z+r*b) for a,b in arc]
    base,lip,cap=ring(-6.42,4.85),ring(-9.15,4.85),ring(-9.53,4.48)
    top=[(0,1,0)]*n;side=[(a,0,-b) for a,b in arc]
    for a,b,A,B in ((base,lip,side,side),(lip,cap,side,top)):
        for j in range(n):
            m.poly([a[j-1],a[j],b[j],b[j-1]],STEEL,0,[A[j-1],A[j],B[j],B[j-1]])
    m.poly(cap,STEEL,0,top)


def door(m):
    B=m.block
    landing(m)
    # Black injection-moulded surround, sloped top shoulders and gasket.
    from policeFixtures import cap
    cap(m,-42,-226.6,16,14,6,INK,(1,2,3,4))
    B(-41,-221,41,-214,11.7,INK,11.7,1)
    cap(m,-41,-6,15,82/6,6,INK)
    B(-41,-.54,41,0,11.7,INK,11.7,.12)
    for s in (-1,1):
        a,b=sorted((34*s,41*s))
        for j in range(8):
            top=-214+j*26
            B(a,top,b,top+26,11.7,INK,11.7,.62)
        a,b=sorted((32.4*s,34.2*s))
        B(a,-214,b,-6,8.3,STEEL,8.3,.25)
        relief(m,[(s*34,-214.1),(s*22,-214.1),(s*34,-197)],10.6,0,INK)
    B(-33,-214,33,-212,8.2,STEEL,8.2,.3)
    B(-33,-8,33,-6,8.2,STEEL,8.2,.3)
    m.poly([(-33,-213,6),(33,-213,6),(33,-7,6),(-33,-7,6)],'88bfdc',13)
    B(-33,-111,33,-91,9.35,WHITE,3.8,.72)
    word(m)
    B(-36,-109,-27,-93,11.8,INK,7,.9)
    B(-34,-106,-29,-96,12,NAVY,1,.3)
    flight_sign(m)
    B(41,-211,75,-189,5,INK,5,.9)
    B(63,-209,74,-191,7,STEEL,3,.6)
    for y in range(-207,-191,3):B(65,y,72,y+1.35,8,NAVY,1.5,.25)
    for z,r,d,c,mat in ((6,9.8,2,NAVY,0),(8,8.8,3,RUBY,0),(11.6,7,4, LIGHT,1)):
        lens(m,52,-200,z,r,d,c,mat)
