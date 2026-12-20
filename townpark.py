"""Playfield landmarks. Positions are in world units, with 3.2 studs per unit."""
from math import sin, cos, pi
import numpy as np

P=.3125
BLACK='171b22'
WOOD='924327'
GRASS='18843e'
DARK='045938'
RED='d51924'
CREAM='fff6dc'
GOLD='ffcc0e'

# Full-stud offsets put the four corners of each jumper over the lawn grid.
# The pair stays behind the forecourt edge and clear of the flower to the north.
GAS_CONES=((95*P,-15*P),(97*P,-19*P))

# Park assembly faces local +Z. Each seat has two 1x6 studded plates
# and two smooth 1x6 planks mounted upright on the back columns.
SEATS=(
    (-8.125,-28.75,0),
    (-33.125,-40.625,pi),
    (33.75,-35.625,pi/2),
    (14.375,3.125,-pi/2),
    (79.375,24.375,pi),
)
LIGHTS=(
    (-6.40625,-29.21875),(-35.15625,-40.46875),(33.90625,-37.65625),
    (14.21875,1.09375),(77.34375,25.78125),(99.84375,-49.53125),
)
# The park approaches have the same .625 pitch and phase as the sidewalks.
# Single-stud thresholds meet the old half-tile road boundaries.
PAVING=(
    (-10.625,-28.125,-.625,-26.875),
    (-6.25,-43.75,-5.,-28.125),
    (-34.375,-42.5,-31.875,-41.25),
    (29.0625,-36.875,33.125,-35.625),
    (31.875,-35.625,33.125,-34.375),
    (31.875,-46.5625,33.125,-36.875),
    (15.,1.875,16.25,5.),
    (16.25,3.75,23.4375,5.),
    (78.125,22.5,83.4375,23.75),
)

# Place the taller trees in loose groups beyond the walkable shoulders.
# The bank lawn stays open for the title, and the racing straight, garden
# transformation and the hospital entrance keep their sightlines.
FIRS=(
    (-35.78125,-41.71875,1.),(-31.71875,-39.84375,.76),
    (-13.28125,-28.90625,1.),(-11.71875,-29.53125,.73),(-8.90625,-30.78125,1.),
    (-3.28125,-37.03125,.74),(-2.96875,-38.59375,1.),
    (-18.28125,-26.71875,1.),(-17.34375,-25.46875,.76),
    (35.46875,-36.71875,1.),(36.71875,-35.78125,.72),(35.15625,-39.21875,1.),
    (41.71875,-28.59375,1.),(40.15625,-29.53125,.76),(49.53125,-22.03125,1.),
    (12.65625,4.53125,1.),(11.40625,3.59375,.75),(11.40625,9.84375,1.),
    (32.96875,16.71875,.78),(34.21875,15.46875,1.),(37.96875,18.90625,1.),
    (45.15625,2.34375,.75),(46.40625,2.65625,1.),(57.65625,8.28125,1.),
    (52.65625,-6.40625,1.),(54.21875,-7.03125,.72),(68.28125,-4.21875,1.),
    (74.21875,23.28125,1.),(75.78125,22.65625,.74),(75.78125,25.15625,1.),
    (77.03125,21.40625,1.),(74.21875,25.78125,.76),
    (-66.09375,-21.40625,.75),(-64.53125,-20.78125,1.),(-64.53125,-29.53125,1.),
    (-53.59375,-34.53125,1.),(-55.15625,-34.21875,.76),
)
BUSHES=(
    (-34.53125,-40.15625),(-30.46875,-40.46875),(-10.78125,-28.90625),(-3.28125,-32.03125),
    (-4.21875,-38.59375),(-14.84375,-26.71875),(34.84375,-34.84375),(37.03125,-37.65625),
    (30.78125,-30.78125),(13.59375,2.03125),(13.28125,5.78125),(11.09375,8.28125),
    (78.28125,25.46875),(76.71875,23.59375),(80.46875,20.15625),(34.21875,13.28125),
    (42.03125,16.71875),(-54.21875,-35.78125),
)
BLOOMS=(
    (-34.53125,-41.09375),(-31.71875,-40.78125),(-32.65625,-39.21875),
    (-9.53125,-28.59375),(-9.84375,-29.21875),(-10.15625,-28.59375),(-6.71875,-28.59375),
    (-3.90625,-37.65625),(-3.28125,-36.09375),(-7.03125,-33.28125),(-12.96875,-27.96875),
    (33.59375,-34.21875),(33.90625,-33.59375),(33.59375,-37.03125),(34.84375,-37.96875),
    (30.78125,-35.15625),(30.78125,-31.71875),(34.21875,-41.09375),
    (14.53125,1.71875),(14.53125,4.53125),(13.90625,4.84375),(14.53125,5.15625),
    (77.96875,24.53125),(77.34375,24.21875),(80.78125,24.21875),(81.40625,24.53125),
    (81.71875,21.71875),(76.71875,22.65625),(33.59375,14.21875),(34.84375,14.53125),
    (37.03125,19.21875),(-53.28125,-35.78125),
)

def seat():
    from scenery import box,stud,emit,V
    def plank(y,z,vertical):
        # A shallow undercut and beveled face leave a glint on the lip.
        depth=.116
        def corners(d,t):
            x=3*P-.004-t
            w=P*.5-.004-t
            return np.array([(a,y+b,z+d) if vertical else (a,y+d,z-b)
                             for a,b in [(-x,-w),(x,-w),(x,w),(-x,w)]])
        bottom=corners(-depth,.008)
        rings=(bottom,corners(-depth+.021,0),corners(-.009,0),corners(0,.009))
        emit(WOOD,bottom[[2,1,0,3,2,0]])
        for a,b in zip(rings,rings[1:]):
            for j in range(4):
                k=(j+1)%4
                emit(WOOD,[a[j],a[k],b[k],a[j],b[k],b[j]])
        emit(WOOD,rings[-1][[0,1,2,0,2,3]])
    for side in [-1,1]:
        x=P*1.5*side
        for z in (-P,0.):
            box(BLACK,(x,.147,z),(.304,.329,.304))
        box(BLACK,(x,.382,-P/2),(.309,.145,.93))
        box(BLACK,(x,.991,-P*1.5),(.308,1.074,.308))
        stud(BLACK,(x,1.528,-P*1.5),N=12)
    for z in [-P/2,P/2]:
        plank(.57,z,False)
        for n in range(6):stud(WOOD,((n-2.5)*P,.57,z),N=14)
    for y in [.860,1.344]:plank(y,-P+.115,True)

# Three instanced molds share a single source in grove.py. The new
# rounded crowns occupy clear grass outside the walking and camera paths.
EXTRA=((-18.59375,-30.46875),(-17.03125,-29.53125),(-35.78125,-39.21875),
       (-10.78125,-31.40625),(11.71875,6.71875),(80.46875,26.71875))

def bush():
    """Short one-piece shrub with a central stalk and a forked crown."""
    from scenery import cylinder,spindle,V,I,Y,rot
    spindle(DARK,V((0,0,0)),I,[(-.085,.183),(.109,.183),(.147,.11),(.41,.077)],8)
    for j in range(8):
        r=rot(j*pi/4)[0]
        t=j%2
        a=Y*(.137+.124*t)
        b=r*(.267-.085*t)+Y*(.345+.181*t)
        c=b+r*.067+Y*(.239+.058*t)
        cylinder(GRASS,a,b,.055,.068,6)
        cylinder(GRASS,b-Y*.025,c,.068,.035,6)
    cylinder(GRASS,.39*Y,.867*Y,.082,.041,7)

def blossom(p,color):
    """Four-lobed flower disks, recessed center and small central pollen boss."""
    from scenery import emit,V,Y,stud
    a=np.arange(16)*pi/8
    r=np.take([.084,.116,.123,.116],np.arange(16)%4)
    bottom=p+np.stack((r*np.cos(a),a*0,r*np.sin(a)),1)
    top=bottom+.052*Y
    b1=np.roll(bottom,-1,axis=0)
    t1=np.roll(top,-1,axis=0)
    emit(color,np.stack((bottom,top,t1,b1),axis=1)[:,[0,1,2,0,2,3]])
    emit(color,np.stack((bottom,b1,np.broadcast_to(p,bottom.shape)),axis=1))
    emit(color,np.stack((t1,top,np.broadcast_to(p+.052*Y,top.shape)),axis=1))
    stud(GOLD if color!=GOLD else 'eb8317',p+.051*Y,.046,N=6)

def bouquet(p,n):
    from scenery import spindle,cylinder,Y,rot,I
    spindle(GRASS,p,I,[(-.055,.111),(.081,.111),(.108,.058),(.228,.045)],8)
    for j in range(3):
        d=rot(j*2*pi/3+n*1.13)[0]
        a=p+Y*.111
        b=p+d*.171+Y*[.304,.432,.335][j]
        cylinder(GRASS,a,b,.031,.023,N=6)
        blossom(b,[RED,CREAM,GOLD][(n+j)%3])

def planter(x,z,n):
    """A narrow pair of white and police blue boxes against the jail wall."""
    from scenery import box,group,V,stud
    group('harborGarden',(x,0,z))
    box('165495',(0,.088,0),(1.22,.211,.578))
    box(CREAM,(0,.245,0),(1.248,.103,.611))
    box('5a3527',(0,.297,0),(1.04,.034,.432))
    for j in (-1,1):bouquet(V((j*P,.315,0)),n+j)

def traffic_cone():
    """Two orange parts at minifigure scale, a 2x2 jumper and a 1x1 cone."""
    from scenery import emit,spindle,stud,V,I
    orange='ff6908'
    # The tile has a molded lower groove and a very small break on the top edge.
    def rim(y,r):
        s=r-.012
        return np.array([(-s,y,-r),(s,y,-r),(r,y,-s),(r,y,s),
                         (s,y,r),(-s,y,r),(-r,y,s),(-r,y,-s)])
    rings=[rim(-.002,.295),rim(.017,.295),rim(.023,.309),
           rim(.118,.309),rim(.125,.302)]
    for a,b in zip(rings,rings[1:]):
        for j in range(8):
            k=(j+1)%8
            emit(orange,[a[j],b[j],b[k],a[j],b[k],a[k]])
    for j in range(8):
        emit(orange,[(0,.125,0),rings[-1][(j+1)%8],rings[-1][j]])
    stud(orange,(0,.125,0),.094,N=32)
    # The socket clears the center stud. The open upper stud has a real
    # recessed bore with a shaded inside wall visible in the overhead view.
    spindle(orange,V((0,0,0)),I,[(.125,.098),(.125,.147),(.130,.153),
            (.165,.153),(.171,.148),(.171,.141),(.494,.100),(.500,.094),
            (.557,.094),(.563,.088),(.563,.064),(.559,.060)],40)
    spindle('ba4004',V((0,0,0)),I,[(.559,.060),(.186,.060),(.186,.098),(.125,.098)],40)

def benchVisitor():
    """A seated visitor turns to follow passers-by, waves and kicks her heels."""
    from cast import rest,rotate,wave,look,matrix,person
    from terrain import surface
    x,z,angle=SEATS[0]
    # Register the hip bar on the two front studs, one stud off center.
    # The native hip underside is .31345 above the actor's origin.
    seatTop=.57+.095*.56
    base=matrix(x,surface(x,z)[0],z,angle)
    anchor=matrix(P,seatTop-.31345,P*.5+.00728,pi)@base
    def ease(t,a,b):
        u=max(0.,min(1.,(t-a)/(b-a)))
        return u*u*(3.-2.*u)
    def beat(t,a,b,c,d):
        return ease(t,a,b)-ease(t,c,d)
    cycle=10.
    frames=[]
    for t in np.linspace(0.,cycle,401):
        pose=rest.copy()
        phase=2*pi*t/cycle
        hello=beat(t,.12,.69,1.94,2.61)
        wavePeak=beat(t,.52,.81,1.82,2.04)
        track=beat(t,.03,.54,2.16,2.92)
        watch=beat(t,3.14,4.09,4.9,5.61)
        shoes=beat(t,5.3,5.89,6.94,7.56)
        flowers=beat(t,7.31,8.12,8.81,9.68)
        # Glance from one end of the path to the other. A little nod
        # accompanies the first raised hand. The hair follows the same pivot.
        yaw=(.11*cos(phase*2)-.033*sin(phase*5)+track*(-.71+.95*ease(t,.57,2.17))
             +.69*watch-.47*flowers)
        tilt=.032*sin(phase*3)-.111*beat(t,.53,.78,.84,1.16)-.27*shoes-.116*flowers
        look(pose,yaw,tilt)
        # Single-axis LEGO shoulders and hip hinges. Keep the hip bar level,
        # lifting the toes independently so neither foot cuts into the seat.
        wave(pose,0,.83+.122*sin(phase*3)+.27*hello+.34*shoes)
        wave(pose,1,.79+.086*cos(phase*3)+1.57*hello+.29*wavePeak*cos((t-.84)*9.72))
        rotate(pose,[4,6],4,rz=-.047)
        rotate(pose,[5,7],5,rz=.105*(1-hello)-.23*hello**2-.116*wavePeak*sin((t-.84)*9.72))
        for side in (0,1):
            kick=beat(t,.38+side*.26,.72+side*.26,.83+side*.26,1.26+side*.26)
            swing=.5+.5*cos(phase*8+side*pi)
            rotate(pose,[8+side],8+side,rx=pi*.5+.025*swing+.154*kick+.287*shoes*swing)
        frames.append(pose@anchor)
    person(12,frames,0.,cycle,1)

def furnish():
    from scenery import surface,group,rot,box,lamp,V
    for x,z,a in SEATS:
        group('parkSeat',(x,surface(x,z)[0],z),rot(a))
        seat()
    for l,b,r,t in PAVING:
        x=(l+r)*.5
        z=(b+t)*.5
        group('parkPath',(x,surface(x,z)[0],z))
        # The pavement shader supplies the same rounded tile edge as the town.
        box('afb1b4',(0,-.006,0),(r-l,.072,t-b),kind=11)
    for i,(x,z) in enumerate(LIGHTS):lamp(x,z,70+i)
    for i,(x,z) in enumerate(BUSHES):
        group('shrubs',(x,surface(x,z)[0],z),rot(i*1.42))
        bush()
    for n,(x,z) in enumerate(BLOOMS):
        group('flowers',(x,surface(x,z)[0],z))
        bouquet(V((0,0,0)),n)
    planter(98.4375,-42.8125,0)
    planter(98.4375,-49.6875,1)
    for x,z in GAS_CONES:
        group('gasCones',(x,surface(x,z)[0],z))
        traffic_cone()
