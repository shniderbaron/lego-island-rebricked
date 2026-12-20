"""The reception desk, island dispatch board and ambulance door in Hospital.SI."""
from math import sin,cos,pi

from roomSpace import Space
from policeFixtures import cap,course,pier

FLOOR=315
CEILING=80
blue='073b9c';red='ce1622';cream='ffe3ad';white='fff8e4';steel='9ca5ac';charcoal='252532'


def _wall(s,l,r,stop=FLOOR):
    s.block(l,CEILING,r,stop,0,cream,16,1,4)
    for t,b,c in ((80,95,blue),(95,103,white),(103,114,red)):
        course(s,l,t,r,b,6,8,c,max(1,round((r-l)/45)))
    if stop==FLOOR:s.block(l+1,303,r-1,FLOOR,4,blue,6,.6)


def _aid(s):
    # All depths are measured out from the wall. The cabinet is one
    # assembly and the kit, bottles and worktop share its local axes.
    B=s.block
    B(-39,307,39,311,55,blue,50)
    B(-38,311,38,FLOOR,54,'04215d',48)
    B(-39,262,39,307,55,blue,50,1.25)
    for y in (263,285):
        B(-36,y,36,y+21,57,white,4)
        B(-13,y+4,13,y+10,61,blue,5)
    B(-41,257,41,262,60,white,56,1)
    for x in (-32,-16,0,16,32):s.stud(x,254.54,51.5,4.15,white)
    B(-36,226,1,257,42,red,22,1.2)
    B(-32,229,-3,254,43,white,1.3)
    B(-20.5,232,-14.5,251,44,red,1.2,.25)
    for x in (-27,-14.5):B(x,239,x+6.5,245,44,red,1.2,.22)
    for x in (-26,-9):s.stud(x,223.3,31,4.6,red)
    for x,c in [(12,blue),(28,red)]:
        s.post(x,240,257,34,6.3,white)
        s.post(x,236,240,34,6.3,white,rt=4)
        s.post(x,232.5,236,34,4,c)
        s.post(x,246,252,34,6.45,c)
    # A wall bracket carries the display above the supplies.
    B(-42,148,42,208,14,blue,15,1.4)
    cap(s,-42,142.4,16,14,6,blue)
    B(-39,208,39,212,12,'092974',13,.5)
    B(-39,151,39,205,16,white,3)
    B(-35,156,35,191,17,charcoal,2)
    for x in range(-30,34,8):s.line(x,157,x,190,17.2,.55,'254747')
    for y in range(160,191,8):s.line(-34,y,34,y,17.2,.55,'254747')
    pulse=[(-33,177),(-25,177),(-22,173),(-18,177),(-14,177),(-11,182),
           (-5,161),(0,187),(4,177),(10,177),(15,172),(19,172),(24,177),(33,177)]
    for a,b in zip(pulse,pulse[1:]):s.line(*a,*b,17.6,1.4,'40ee8d',1)
    for x,c in ((-30,'25cf74'),(-19,'ffb715')):
        s.disc(x,198,16.3,4,4,charcoal)
        s.disc(x,198,16.6,3,3,c,1)
    for x in range(-2,33,6):B(x,195,x+2,201,17,steel,1.2)


def _waiting(s):
    from policeFixtures import _brick
    for u in (198,256):
        seat=s.at(u,FLOOR,38)
        seat.post(0,-6,0,0,18,charcoal)
        seat.post(0,-35,-6,0,9,steel)
        seat.post(0,-37,-32,0,12,charcoal)
        seat.block(-23,-43,23,-36,20,blue,42,1.7)
        _brick(seat,-23,-91,23,-40,-24,-16,blue,5.5)
        for x in (-11,11):seat.stud(x,-46.6,5,6.2,blue)
    s.block(183,158,245,216,6,blue,8,1.4)
    _medical(s.at(214,187,13),21)


def _medical(tile,r,color=blue):
    tile.block(-1.15*r,-1.24*r,1.15*r,1.24*r,0,white,8,1.1)
    # A single six-spoke relief, with no overlapping central faces.
    rim=[]
    for i in range(6):
        a=i*pi/3-pi/2
        for u,v in ((.94,-.235),(.94,.235),(.407,.235)):
            rim.append((r*(u*cos(a)-v*sin(a)),r*(u*sin(a)+v*cos(a))))
    for i,b in enumerate(rim):
        a=rim[i-1]
        tile.poly([(*a,0),(*b,0),(*b,1.2),(*a,1.2)],color)
        tile.poly([(*a,1.2),(*b,1.2),(0,0,1.2)],color)
    tile.block(-.055*r,-.68*r,.055*r,.73*r,1.7,white,.6,.15)
    tile.disc(0,-.72*r,1.8,.117*r,.117*r,white)


def build(m):
    from foyerKit import island_map
    s=Space(m)
    # A single horizontal grid meets both wings, including the threshold.
    def plane(y,c,mat):
        s.poly([(-500,y,-40),(1100,y,-40),(1100,y,520),(-500,y,520)],c,mat)
    plane(FLOOR,'9d9991',3)
    plane(CEILING,'c6c6c7',5)
    left=s.at(454,0,14,-.085)
    right=s.at(454,0,14,.55)
    _wall(left,-925,0)
    _wall(right,0,70)
    _wall(right,70,146,136)
    _wall(right,146,700)
    _aid(left.at(-442,0,0))
    _waiting(right)
    for x,z,r in ((84,70,26),(455,43,20)):
        # Individual column courses and rounded shoulder and foot rings.
        for a,b,c,d in ((80,91,blue,2),(91,112,red,1),(112,116,cream,1),
                        (299,304,blue,6),(304,311,blue,7),(311,FLOOR,'062969',6)):
            s.post(x,a,b,z,r+d,c)
        for i in range(6):
            s.post(x,116+i*183/6,116+(i+1)*183/6,z,r,cream)
        for j in range(5):
            a=(j+.5)*pi/5
            s.stud(x+(r+3.1)*cos(a),297.43,z+(r+3.1)*sin(a),2.68,blue)
    # Studs are on the wall lip, clear of the ceiling and column returns.
    for frame,a,n in ((left,-556,31),(right,6,20)):
        cap(frame,a,84,20,18,n,blue)
    # Full-depth frame, map backing, sill and indicator carrier.
    s.block(190,122,404,264,53,'082c71',38,1.4)
    island_map(m,184,124,404,260,58)
    s.block(190,120,404,134,55,blue,39)
    cap(s,185,114.4,56,14,16,blue,range(4,11))
    for x in (190,399):
        for j in range(6):s.block(x,131+j*21,x+5,152+j*21,58,blue,9,.55)
    s.block(189,257,405,265,76,blue,54,1)
    course(s,193,265,401,270,65,40,'082c71',5)
    cap(s,159,128,66,10,3,blue)
    cap(right,183,151.8,13,15.5,4,blue)
    s.block(253,83,327,125,45,steel,24)
    s.block(161,132,191,170,63,steel,34)
    _medical(s.at(174,151,68),14)
    for u in (-189,-99,-62):
        left.block(u,296,u+33,304,18,blue,16)
        left.block(u,304,u+33,FLOOR,18,blue,14)
        for a in (9,24):left.stud(u+a,293.4,10,4.6,blue)
    door=right.at(70,136,0)
    # Layered lawn and treetops through the door, on the exterior side.
    door.block(-110,-24,119,195,-72,'66bdf1',6)
    door.block(-96,93,107,188,-58,'75b83e',12)
    for i in range(7):
        x=-74+i*23
        h=(16,28,11,23)[i%4]
        door.post(x,94-h,114,-47,2.4,'673719')
        for j in range(5):
            y=94-h+j*h*.19
            door.post(x,y,y+h*.37,-47,4+j*1.75,'046431',2.1+j*.6)
    for a in range(-50,88,16):
        door.block(a,113,a+15.95,179,-24,'5f9a28',28,.55)
        door.stud(a+8,110.2,-32,4.8,'5f9a28')
    # The glazed leaf sits inside a fixed three-step surround.
    for x in (-5.5,81.5):pier(door,x,0,179,9,10,1,blue,'072475',blue)
    cap(door,-13,-6.8,16,17,6,blue)
    cap(door,10,170,20,14,4,blue)
    door.block(1,175.6,75,179,20,'17366e',25,.58)
    door.block(9,168.4,67,170,19,blue,14,.27)
    # The jamb returns live in the wall. Only the exposed frame and
    # glazed door should move, without dragging the lintel or threshold.
    for a,b,u,v in ((0,0,9,179),(68,0,76,179),(9,0,68,10),(9,167,68,179)):
        door.block(a,b,u,v,0,'05256a',19,.65)
    m.key=10
    for a,b,u,v in ((0,0,9,179),(68,0,76,179),(9,0,68,10),(9,167,68,179)):
        door.block(a,b,u,v,6,blue,6,1)
    door.poly([(x,y,1) for x,y in ((8,9),(69,9),(69,168),(8,168))],'69c7e4',13)
    door.block(15,23,42,53,4,white,3)
    for i in range(3):
        a=i*pi/3+pi/6
        door.line(28.5-11*cos(a),38-11*sin(a),28.5+11*cos(a),38+11*sin(a),4.6+.2*i,5.1,blue)
    door.line(28.5,30,28.5,46,5.4,1.75,white)
    door.disc(28.5,30,5.6,1.6,1.6,white)
    door.block(3,73,14,89,10,blue,6)
    from policeFixtures import _lathe
    _lathe(door,9,81,9,[(5,0),(5,3),(6.7,5),(6.7,8),(5.3,9.5)],blue,True)
    for y in (21,85,148):
        door.block(65,y,74,y+11,8,'042765',4,.45)
        door.post(71,y-.3,y+11.3,9,2.15,'8192af')
    m.key=0
    _desk(m)
    _dispatch(m)
    _pendants(m)


def _desk(m):
    from math import exp
    from roomSpace import Space
    from policeFixtures import _brick
    blue,red='073b9c','ce1622'
    cream='ffe3ad'
    world=Space(m)
    counter=world.at(205,0,124,-.18)
    counter.block(-66,310,66,FLOOR,27,'082d78',53,1.1)
    course(counter,-68,302,68,310,28,55,blue,2)
    for x in (-61,61):
        for z in (-16,0,16):counter.stud(x,299.5,z,4.25,blue)
    for x in (-48,36,48):counter.stud(x,299.5,21,4.25,blue)
    # Broad bearing wall plus two half-round brick returns. Their full
    # bottom faces sit on the plinth, whose underside is at FLOOR.
    for j in range(3):
        for a,b in ((-55,-28),(21,55)):
            course(counter,a,241+j*61/3,b,241+(j+1)*61/3,4,25,cream,1+j%2)
    counter.block(-29,241,22,302,3,cream,24,.42)
    for x in (-24,10):
        for u,v in ((241,261),(261,281),(281,302)):
            counter.post(x,u,v,6,17,cream)
    # A solid red worktop with two moulded semicircular front returns.
    counter.block(-60,230,60,241,16,red,40,1.7)
    for x in (-24,10):
        counter.post(x,229.85,241,6,17.4,red)
    for x in (-51,-36,36,51):
        for z in (-13,2):counter.stud(x,227.2,z,4.6,red)
    # A 2x2 reception slope printed with the Information symbol.
    from slope3039 import slope
    world.block(184,226,224,230,151,red,40,1)
    slope(world,204,226,131,20,'info','fff9ef',8)


def _dispatch(m):
    from math import exp
    from roomSpace import Space
    from policeFixtures import _lathe
    def pivot(x,y,z):
        k=exp(-z/680)
        return Space(m,320+(x-320)*k,196+(y-196)*k,680*(1-k))
    body,steel='26334a','78828d'
    s=pivot(287,109,121)
    # The black backbox bridges the horizontal wall trim and map frame.
    s.block(-42,-11,42,10,0,body,23,1.2)
    s.block(-39,-9,39,8,-22,steel,51,1.2)
    for j in range(4):
        x=(j-1.5)*18.4
        color='ffd438' if j in (0,3) else 'ec1921'
        s.block(x-8.9,-9,x+8.9,9,3,'b6a483',4,.65)
        _lathe(s,x,0,3,[(8.1,0),(8.1,2),(7.6,2.7)],'6a4937',True)
        _lathe(s,x,0,5.5,[(7,0),(7,2),(6.3,3.2),(4.4,3.9),(1.8,4.2)],color,True)
        m.key=391+j
        _lathe(s,x,0,6,[(6.85,0),(6.85,1.7),(6.3,3.1),(4.4,3.9),(1.8,4.3)],color,True,mat=1)
        s.disc(x-1.5,-2.1,10.2,1.8,1.45,'fff8da',1)
        m.key=0
    s.block(-5,8,5,24,-7,steel,12,1.2)
    s.post(0,15,27,-12,7.2,'6b7281')
    # Paired loudspeaker bells. Two turned parts per side, with an
    # actual flare, rolled red lip and a recessed throat inside the bell.
    for sign in (-1,1):
        horn=s.at(sign*3.8,19,-12,-sign*1.12)
        # Continue the profile around the lip and down the inside. A
        # second capped cylinder here would close off the bell aperture.
        rings=((5,0),(5.6,1.2),(5.6,6),(6.4,11),(9.8,30),(10.55,31),
               (10.55,34),(10.2,35),(8.7,35),(8.15,34),(3.2,13))
        for j,(r,h) in enumerate(rings):
            ring=[(r*cos(i*pi/20),r*sin(i*pi/20),h) for i in range(40)]
            if j:
                dr,dh=r-rings[j-1][0],h-rings[j-1][1]
                norm=(dr*dr+dh*dh)**.5
                ns=[(dh*cos(i*pi/20)/norm,-dh*sin(i*pi/20)/norm,dr/norm) for i in range(40)]
                c='dccaaa' if j<=4 else 'c11921' if j<=9 else '7e151c'
                for i in range(40):
                    horn.poly([prev[i-1],prev[i],ring[i],ring[i-1]],c,0,
                              [ns[i-1],ns[i],ns[i],ns[i-1]])
            prev=ring
        horn.poly(ring,body)
    # Separate lit lens keys let the two original call sites light up
    # independently. The bezel and a dark, unlit lens remain in the room.
    for i,(x,y) in enumerate(((288,215),(349,242))):
        led=pivot(x,y,62)
        _lathe(led,0,0,0,[(7.5,-4),(7.5,1.4),(7,2.1)],body,True)
        _lathe(led,0,0,2,[(5.8,0),(5.8,1.1),(4.4,2.5),(2.8,3)],'7a0f16',True)
        m.key=395+i
        _lathe(led,0,0,2.5,[(5.65,0),(5.65,1.2),(4.5,2.6),(2.6,3.3)],'ff2c17',True,mat=1)
        led.disc(-1.2,-1.25,5.9,1.7,1.2,'ffdfa6',1)
        m.key=0


def _pendants(m):
    from roomSpace import Space
    from policeFixtures import _lathe
    for x,top,bottom,r in [(100,57,119,24),(499,80,128,18),(777,49,112,25),(-135,39,102,25)]:
        k=.7215
        h=(bottom-top)*k
        p=Space(m,320+(x-320)*k,196+(bottom-196)*k,680*(1-k))
        r*=k
        p.post(0,CEILING-p.y,-h+2,0,2.4,'64707d')
        p.post(0,-h-3,-h+2,0,r*.43,'575f71')
        # Open underside. Separate inset diffuser and rounded luminous bulb.
        _lathe(p,0,0,0,[(r-.2,0),(r,1.6),(r,3),(r*.48,h-6),
                        (r*.48,h),(r*.42,h+.5)],'073b9c',n=40)
        _lathe(p,0,0,0,[(r*.82,-1.2),(r*.89,-.65),(r*.89,.4)],'fff8e4',n=40,mat=1)
        _lathe(p,0,0,0,[(3,-2.8),(r*.41,-2),(r*.52,-1.05)],'ffe694',mat=1)
