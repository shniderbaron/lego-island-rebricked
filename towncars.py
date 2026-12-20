"""Four-stud town compacts. Front is local +Z, axle centers are ±2½ studs.

Each car has a ten-mode block beginning at 220. The tire meshes are centered
on their hubs, so the renderer can rotate them independently of the suspension.
The unlit lamps belong to the chassis. Only the luminous inserts are switched.
"""
from math import cos, sin, pi
from random import Random

import numpy as np

from cast import G, look, matrix, rest, rotate, sit, track, wave
from scenery import X, Y, Z, V, aim, bar, box, cylinder, emit, panel, spindle, stud

PITCH = .3125
AXLE = 2.5*PITCH
HALF_TRACK = .536
RADIUS = .250
SIDES = (-1, 1)
PAINTS = ('fffdf8', 'df1423', '146cd1', 'ffcb0c', '008873')
BLACK = '181e28'
RUBBER = '11151e'
STEEL = '929eaf'
CHROME = 'd9e0e8'
GLASS = '74d9ff'
TURN_FACES = (-1.1765,1.1945)


def _web(col, x0, x1, path):
    """Sweep a strip of vertical spans (z, bottom, top) across the car.

    The side wall can be concave, e.g. a wheel opening. Never fill the
    underside of the arch with the convex hull of the surrounding piece.
    """
    def section(z, lo, hi):
        return V([(x0,lo,z), (x1,lo,z), (x1,hi,z), (x0,hi,z)])
    rings = [section(*s) for s in path]
    for a,b in zip(rings,rings[1:]):
        for i in range(4):
            j = (i+1)%4
            panel(col, a[i],a[j],b[j],b[i])
    panel(col,*rings[0][::-1])
    panel(col,*rings[-1])


def _wheels(s):
    # A soft rolled shoulder and two continuous recessed tread channels.
    axis = aim(s*X)
    spindle(RUBBER, V((0,0,0)), axis, [
        (-.109,.130),(-.109,.211),(-.103,.230),(-.086,.245),(-.069,.250),
        (-.038,.250),(-.036,.244),(-.027,.244),(-.025,.250),
        (.025,.250),(.027,.244),(.036,.244),(.038,.250),(.069,.250),
        (.086,.245),(.103,.230),(.109,.211),(.109,.145),(.105,.137),(.099,.133),
        (.099,.130),(-.109,.130)], 32)
    spindle(CHROME, V((0,0,0)), axis, [
        (-.108,0),(-.108,.131),(.104,.131),(.111,.124),(.111,.105),
        (.101,.097),(.079,.093),(.079,0)], 24)
    spindle(STEEL, V((0,0,0)), axis, [
        (.078,.051),(.103,.051),(.111,.044),(.111,.026),(.089,.026),(.089,0)], 16)
    # Recessed slots make wheel travel visible even at walking speed.
    for a in (0,pi*.5,pi,pi*1.5):
        c = .072*(cos(a)*Y+sin(a)*Z)
        cylinder(BLACK, c+.079*s*X, c+.080*s*X, .014, N=8)


def _shell(col):
    # The two front and two rear molded mudguards flank actual wheel wells.
    for s in SIDES:
        for z in (-AXLE,AXLE):
            rim = [(z-.309,.185,.626), (z-.284,.185,.626)]
            rim += [(z-.284*cos(i*pi/8), .25+.284*sin(i*pi/8), .626)
                    for i in range(9)]
            rim += [(z+.284,.185,.626), (z+.309,.185,.626)]
            _web(col,s*.512-.109,s*.512+.109,rim)
        # Hinged door, smooth outer leaf, recessed finger pull and flat sill.
        box(col,(s*.511,.300,0),(.221,.226,.932))
        box(col,(s*.556,.628,0),(.128,.416,.923))
        box(col,(s*.560,.869,0),(.131,.060,.929))
        box(STEEL,(s*.622,.737,-.315),(.015,.058,.183))
        box(BLACK,(s*.630,.744,-.315),(.011,.033,.144))
        cylinder(col,(s*.598,.585,.434),(s*.598,.817,.434),.044,N=14)
        # Quarter panel beneath the cabin's sloping rear uprights.
        box(col,(s*.532,.765,-.780),(.179,.267,.622))
    # Projecting 1x4 bumpers, stepped front fascia and shallow hood plate.
    for direction in SIDES:
        z=direction*1.168
        box(col,(0,.315,z),(1.237,.254,.149))
        box(BLACK,(0,.455,z),(1.192,.017,.143))
    box(col,(0,.616,1.111),(1.242,.296,.036))
    box(col,(0,.700,.790),(1.237,.136,.597))
    box(col,(0,.835,.833),(1.244,.121,.723))
    for s in SIDES:
        stud(col,(s*.46875,.895,1.045),N=16)
    box(col,(0,.683,-1.135),(1.241,.431,.083))
    box(col,(0,.714,-.786),(.883,.368,.613))
    # A pair of transparent red 1x1 round pieces inset in the tail.
    for s in SIDES:
        cylinder(BLACK,(s*.466,.658,-1.172),(s*.466,.658,-1.205),.137,N=20)
        cylinder('ac1120',(s*.466,.658,-1.205),(s*.466,.658,-1.231),.115,.104,N=20)


def _chassis():
    box(BLACK,(0,.213,0),(.801,.126,2.235))
    box(BLACK,(0,.300,0),(.845,.037,.929))
    for z in (-AXLE,AXLE):
        box(BLACK,(0,.449,z),(.805,.35,.620))
        cylinder(STEEL,(-.458,.25,z),(.458,.25,z),.058,N=12)
    # Silver twin grille slats span two studs between the lamps.
    box(BLACK,(0,.611,1.147),(.624,.284,.036))
    for y in (.547,.677):
        box(CHROME,(0,y,1.184),(.615,.052,.060))
    for s in SIDES:
        x=s*.46875
        cylinder(BLACK,(x,.616,1.129),(x,.616,1.165),.145,N=24)
        cylinder(CHROME,(x,.616,1.165),(x,.616,1.205),.130,.126,N=24)
        cylinder('e8e4cb',(x,.616,1.205),(x,.616,1.235),.108,.091,N=24)
        for z in (-1.106,1.106):
            cylinder('b85505',(s*.618,.812,z),(s*.634,.812,z),.056,.049,N=14)
        for z in TURN_FACES:
            dz=.022 if z>0 else -.022
            cylinder('d26b06',(x,.835,z),(x,.835,z+dz),.048,.045,N=16)
    box(BLACK,(0,.658,-1.188),(.564,.217,.024))
    box('ffcc16',(0,.649,-1.203),(.508,.162,.018))
    # Cabin. Head clearance is measured from the actual sitting pose.
    box(BLACK,(0,.740,.492),(.976,.212,.148))
    box(STEEL,(0,.837,.445),(.379,.054,.097))
    for s in SIDES:
        x=s*.548
        _web(BLACK,x-.074,x+.074,[
            (-1.195,.905,.945),(-.948,.905,1.636),
            (-.930,.905,1.649),(-.473,.905,1.649)])
    box(BLACK,(0,.930,-.914),(.949,.050,.558))
    # Raked laminated windscreen with clear corner chamfers. Side windows
    # stay open so the face and hands are legible from pavement height.
    bottom = [(-.613,.899,.733),(-.527,.899,.837),(.527,.899,.837),(.613,.899,.733)]
    top = [(-.613,1.650,.227),(-.527,1.650,.311),(.527,1.650,.311),(.613,1.650,.227)]
    for j in range(3):
        panel(GLASS,bottom[j],bottom[j+1],top[j+1],top[j])
        bar(BLACK,bottom[j],bottom[j+1],.031)
    for j in (0,3):
        bar(STEEL,bottom[j],top[j],.038,.029)
    panel(GLASS,(.475,.954,-1.173),(-.475,.954,-1.173),
          (-.475,1.648,-.937),(.475,1.648,-.937))
    # Four by four removable roof with the short double-stud ridge aft.
    _web(BLACK,-.623,.623,[
        (-.937,1.651,1.757),(-.918,1.651,1.782),(-.866,1.651,1.795),
        (-.112,1.651,1.795),(.104,1.651,1.775),(.279,1.651,1.729),(.311,1.651,1.703)])
    for s in SIDES:
        stud(BLACK,(s*PITCH*.5,1.795,-.78125),N=18)
    # Clip hands encircle the same three-spoke steering wheel as one unit.
    center=V((0,.872,.216))
    axis=aim((0,.335,-.943))
    profile=[(.029*sin(i*pi/5),.263+.029*cos(i*pi/5)) for i in range(11)]
    spindle(BLACK,center,axis,profile,28)
    for t in (0,pi,pi*1.5):
        end=center+.26*(cos(t)*X+sin(t)*V((0,.943,.335)))
        bar(BLACK,center,end,.046,.035)
    cylinder(BLACK,(0,.786,.504),center+axis[1]*.029,.061,N=16)
    cylinder(STEEL,center+axis[1]*.030,center+axis[1]*.040,.032,N=12)


def _indicator(s):
    for z in (-1.106,1.106):
        cylinder('ffbc12',(s*.634,.812,z),(s*.651,.812,z),.055,.047,N=14)
    for z in TURN_FACES:
        dz=.022 if z>0 else -.022
        cylinder('ffbc12',(s*.46875,.835,z+dz),(s*.46875,.835,z+2*dz),.052,.047,N=16)


def _brakes():
    for s in SIDES:
        x=s*.466
        cylinder('ff1422',(x,.658,-1.231),(x,.658,-1.241),.112,.097,N=20)
        cylinder('ff6251',(x,.658,-1.241),(x,.658,-1.244),.067,N=16)


def _lights():
    for s in SIDES:
        x=s*.46875
        cylinder('fff5bb',(x,.616,1.235),(x,.616,1.242),.113,.109,N=24)
        cylinder('fffef6',(x,.616,1.242),(x,.616,1.246),.080,N=20)


def _driver(n,mode,yaw):
    p=rest.copy()
    sit(p,pi/2)
    for i in (0,1):
        wave(p,i,1.43)
        rotate(p,[4+i,6+i],4+i,yaw=.247 if i==0 else -.247)
    look(p,yaw)
    # The minifigure rig faces -Z in its bind pose. In the chassis the
    # front axle and steering column are in +Z.
    p=p@matrix(0,.009,-.211,pi)
    for j in range(10):
        track(f'@{n:02}_{j:02}',p[j],mode=mode)


def registerCars():
    from opening import parts3

    def part(name,draw):
        parts3(name,lambda *_:draw())
        # Discard collapsed triangles at the poles of the circular caps.
        # Weld equal vertices only where the face normals agree.
        for i,(paint,c,v,ix,m,img) in enumerate(G['~'+name]):
            v=v[np.sum(v[:,3:6]**2,axis=1)>.9].astype('<f4')
            assert len(v)%3==0
            v,ix=np.unique(v,axis=0,return_inverse=True)
            G['~'+name][i]=(paint,c,v,ix.ravel(),m,img)

    part('townChassis',_chassis)
    part('townBrake',_brakes)
    part('townPort',lambda:_indicator(-1))
    part('townStar',lambda:_indicator(1))
    part('townFront',_lights)
    for s in SIDES:
        part('townWheel'+str(s),lambda:_wheels(s))
    # Fixed seed gives each fresh installation a reproducible draw from the
    # club cast without pairing drivers and paint colors by index.
    rng=Random(6032)
    drivers=rng.sample(range(48,54),len(PAINTS))
    for i,col in enumerate(PAINTS):
        mode=220+10*i
        part('townShell'+str(i),lambda:_shell(col))
        track('~townShell'+str(i),matrix(),mode=mode)
        track('~townChassis',matrix(),mode=mode)
        _driver(drivers[i],mode,rng.uniform(-.135,.135))
        for s in SIDES:
            for z in (-AXLE,AXLE):
                track('~townWheel'+str(s),matrix(s*HALF_TRACK,RADIUS,z),mode=mode+1)
        for j,name in enumerate(('townBrake','townPort','townStar','townFront'),2):
            track('~'+name,matrix(),mode=mode+j)
