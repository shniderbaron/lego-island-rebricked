"""Octan reception, ISLE 1161. All dimensions below are in the physical room.
The two exterior lights and the central glazed door open onto the active Isle.
"""
from math import atan2, cos, hypot, pi, sin, sqrt
from panelKit import badge
from roomSpace import Space
from policeFixtures import cap,course,_lathe,_brick

WHITE,IVORY,COOL='fffdf1','ead8b3','d6e3ee'
SILVER,STEEL,BLACK='bfcdd8','52647b','101722'
BLUE,NAVY,RED,WINE='094bca','0b2757','e11a1e','951122'
GREEN,YELLOW,RUBBER='008d43','ffc813','20242d'
FLOOR=304
CEILING=-21
WALL=20
TAU=2*pi


def rim(s,x,y,z,profile,n=40,mat=0):
    """Turn a part about its local Z axis. Rings specify radius, depth, color."""
    circle=[(cos(j*TAU/n),sin(j*TAU/n)) for j in range(n)]
    for (r,d,c),(a,t,_) in zip(profile,profile[1:]):
        length=hypot(a-r,t-d)
        def point(j,rad,h):
            u,v=circle[j]
            return (x+rad*u,y+rad*v,z+h),((t-d)*u/length,-(t-d)*v/length,(a-r)/length)
        for j in range(n):
            pts,normals=zip(point(j-1,r,d),point(j,r,d),point(j,a,t),point(j-1,a,t))
            s.poly(pts,c,mat,normals)


def hub(s,x,y,z,r,c,d=3):
    rim(s,x,y,z,[(r,-d,c),(r,-.42,c),(.90*r,0,c)],24)
    s.disc(x,y,z,.90*r,.90*r,c)


def octan(s,x,y,z,r,flat=False):
    # Matching red and green S-shaped lobes on the floor and above the door.
    def pt(u,v,h):
        l=(.961*u-.276*v)*r
        t=(.276*u+.961*v)*r
        return (x+l,y-h,z+t) if flat else (x+l,y+t,z+h)
    layers=((1.06,.35,STEEL),(1.01,.64,BLACK),(.949,.93,WHITE))
    for size,bias,col in layers:
        s.poly([pt(size*cos(j*pi/48),size*sin(j*pi/48),bias) for j in range(96)],col)
    for j in range(48):
        def axis(i):
            a=(i/48-.5)*pi
            return .877*cos(a),.877*sin(a),.51*cos(a)*sin(2*a)
        u,v,k=axis(j)
        a,b,c=axis(j+1)
        for sign,col in ((-1,GREEN),(1,RED)):
            s.poly([pt(k+.026*sign,v,1.22),pt(sign*u,v,1.22),
                    pt(sign*a,b,1.22),pt(c+.026*sign,b,1.22)],col)


def shell(s):
    B=s.block
    # Single planar ground and ceiling. No background plate crosses the openings.
    s.poly([(-90,FLOOR,WALL),(730,FLOOR,WALL),(730,FLOOR,512),(-90,FLOOR,512)],'656871',3)
    s.poly([(-90,CEILING,WALL),(730,CEILING,WALL),(730,CEILING,460),(-90,CEILING,460)],'bfc8cf',5)
    octan(s,409,FLOOR,429,86,True)
    for x in (-90,730):
        s.poly([(x,CEILING,WALL),(x,FLOOR,WALL),(x,FLOOR,520),(x,CEILING,520)],IVORY,4)
        B(x-3,FLOOR-12,x+3,FLOOR,510,STEEL,490)
        B(x-3,CEILING,x+3,CEILING+15,460,BLUE,440)
    apertures=((-35,132,41,295),(210,302,112,FLOOR),(358,423,102,295))
    # Four uninterrupted vertical piers carry real lintels and sills.
    for x,u in ((-90,-35),(132,210),(302,358),(423,730)):
        s.poly([(x,CEILING,WALL),(u,CEILING,WALL),(u,FLOOR,WALL),(x,FLOOR,WALL)],IVORY,4)
        B(x,FLOOR-12,u,FLOOR,WALL+4,STEEL,5)
    course(s,-90,CEILING,730,CEILING+15,28,13,BLUE,12)
    course(s,-90,CEILING+15,730,CEILING+20,27,11,YELLOW,12)
    course(s,-90,CEILING+20,730,CEILING+26,26,10,RED,12)
    cap(s,-88,10,38,16,51,BLUE)
    course(s,-88,5,728,10,37,16,BLUE,13)
    for i,(x,u,t,b) in enumerate(apertures):
        s.poly([(x,CEILING,WALL),(u,CEILING,WALL),(u,t,WALL),(x,t,WALL)],IVORY,4)
        if b<FLOOR:B(x,b,u,FLOOR,WALL+3,STEEL,9)
        # The rails meet squarely at the opening. The glazing is behind the lip.
        for l in (x-3,u-5):
            B(l,t-5,l+8,b,31,NAVY,21)
            for j in range(6):
                y=t-4+j*(b-t+3)/6
                B(l,y,l+8,y+(b-t+3)/6,35,BLUE,6,.67)
            B(l+1,t+5,l+2.4,b-10,35.3,'1866dc',1,.27)
        # Sixteen-unit stud pitch on lintels, and a dark return seal.
        n=(10,6,4)[i]
        step=(u-x+12)/n
        cap(s,x-6,t-5-.4*step,39,step,n,BLUE,(2,3) if i==1 else ())
        B(x-5,t-5,u+5,t+1,36,BLUE,17,.66)
        B(x+5,t+1,u-5,t+3,35,NAVY,13,.34)
        for v in (t-5,b-8):
            B(x+5,v,u-5,v+8,31,NAVY,21)
            B(x+5,v+1,u-5,v+7,33,BLUE,4,.5)
        if i==1:
            cap(s,x+6,b-9,41,16,5,BLUE)
            B(x+6,b-2.6,u-6,b,41,NAVY,22,.44)
            s.key=346
            for a in (x+5,u-8):B(a,t+3,a+3,b-8,30,STEEL,10,.5)
            B(u-19,207,u-4,226,36,NAVY,10)
            B(u-16,209,u-9,224,42,BLUE,8)
            _lathe(s,u-12.5,216,42,[(5.8,0),(7,1.3),(7,4.1),(5.9,5.6)],BLUE,True)
            for y in (136,198,264):
                B(x-2,y,x+5,y+12,37,NAVY,5,.5)
                s.post(x+1.5,y-1,y+13,38,2.2,STEEL)
        else:
            for v in ((121,203) if i==0 else (168,227)):
                B(x+5,v-3,u-5,v+3,31,NAVY,15,.6)
                B(x+5,v-3.8,u-5,v+1.6,39,BLUE,13,.57)
                span=(u-x-10)/n
                for j in range(n):
                    s.stud(x+5+(j+.5)*span,v-3.8-.176*span,34.1,.28*span,BLUE)
            cap(s,x-6,b-6,42,step,n,BLUE)
        s.poly([(x+4,t+2,24),(u-4,t+2,24),(u-4,b-7,24),(x+4,b-7,24)],'85d1ee',13)
        s.key=0

    # Illuminated workshop sign and steel hanging bracket.
    for x in (252,288):
        s.post(x,CEILING,42,36,2.3,STEEL)
    hub(s,270,61,41,35,STEEL,16)
    octan(s,270,61,41,32.8)
    # The service clock uses a separate dial, a rolled lip and hour studs.
    hub(s,169,103,31,24,BLUE,12)
    hub(s,169,103,32.8,20.5,WHITE,3)
    for j in range(12):
        a=pi*j/6
        hub(s,169+16.2*sin(a),103-16.2*cos(a),34,1.5 if j%3==0 else 1,
            RED if j%3==0 else BLACK,1.5)
    s.line(169,103,161.5,98,34.6,2.4,NAVY)
    s.line(169,103,178.5,94,35.3,1.85,NAVY)
    hub(s,169,103,36,2.2,RED,2)
    # Ceiling fan. Four identical paddle plates snap to a central round hub.
    s.post(386,CEILING,58,115,6.3,BLUE)
    s.post(386,49,65,115,13,WHITE)
    for j in range(4):
        f=s.at(386,64,115,.62+j*pi/2)
        f.block(8,-3,70,1,7,BLACK,14,.85)
        f.stud(19,-5,0,3.6,BLACK)
    s.post(386,64,69,115,10,STEEL)


def front_desk(s):
    # Table top height, seat depth and monitor base all share the same units.
    d=s.at(126,FLOOR,107)
    for x in (-73,73):
        for z in (-21,21):
            d.post(x,-45,-4,z,8.6,WHITE)
            d.post(x,-4,0,z,8.7,STEEL)
            d.post(x,-45,-40,z,9.3,COOL)
    d.block(-84,-48,84,-45,31,BLUE,62,.7)
    d.block(-85,-54,85,-48,32,WHITE,64,1.2)
    for x in (-75,75):
        for z in (-20,0,20):d.stud(x,-57.3,z,5.51,WHITE)
    # A moulded swivel chair and backrest.
    seat=d.at(-48,0,60,-.29)
    seat.post(0,-5,0,0,17,BLACK)
    seat.post(0,-32,-5,0,7,STEEL)
    seat.block(-17,-35,17,-27,17,BLUE,34,1.8)
    _brick(seat,-17,-70,17,-33,14,20,BLUE,5.1)
    for x in (-8,8):seat.stud(x,-37.4,0,4.1,BLUE)
    # Hollow white mug with a small handle made from three joined bars.
    cup=d.at(-43,-54,-8)
    cup.post(0,-19,0,0,8.8,WHITE)
    cup.post(0,-19.32,-18.98,0,7.2,'633018')
    for y in (-17,-6):cup.block(7,y,15,y+2.6,1.4,WHITE,2.8,.5)
    cup.post(14,-16,-4,0,1.5,WHITE)
    # Desktop terminal on a single 2x2 jumper base.
    from slope3039 import slope
    pc=d.at(47,-54,-2,.08)
    pc.block(-22,-8.8,22,0,22,COOL,44,.6)
    slope(pc,0,-8.8,0,22,'screen')


def dispenser(s):
    d=s.at(333,FLOOR,62)
    d.block(-15,-14,15,0,19,WINE,34)
    d.block(-15,-54,15,-14,15,WHITE,30)
    d.post(0,-59,-54,0,13,RED)
    d.post(0,-97,-59,0,13.2,'70cbee',mat=13)
    d.post(0,-96,-59,0,11.2,'328dd3')
    d.post(0,-100,-96,0,13,RED)
    d.stud(0,-104,0,6,RED)
    d.block(-8,-52,8,-42,26,RED,12,1)
    d.post(0,-43,-34,23,3.2,WINE)
    d.post(0,-58,-50,22,2,RED)
    d.block(-6,-60,6,-56,25,RED,6)
    d.block(-15,-16,15,-12,36,SILVER,23)
    for i in range(-2,3):d.block(i*5-1.1,-17,i*5+1.1,-15,32,STEEL,13,.3)


def tyre(s,x,y,z,r):
    profile=[(.52,-.23),(.52,.19),(.59,.25),(.88,.25),(.98,.17),(.98,-.16),(.88,-.23),(.52,-.23)]
    rim(s,x,y,z,[(a*r,b*r,RUBBER if j in (1,2,3) else BLACK) for j,(a,b) in enumerate(profile)],48,6)
    for j in range(20):
        a=j*pi/10
        def pt(i,h):
            rad,t=((.92,-.106),(1.06,-.09),(1.06,.09),(.92,.106))[i]
            return x+r*rad*cos(a+t),y+r*rad*sin(a+t),z+h*r
        for h in (-.185,.185):s.poly([pt(i,h) for i in range(4)],RUBBER,6)
        for i in range(4):
            s.poly([pt(i-1,-.185),pt(i,-.185),pt(i,.185),pt(i-1,.185)],BLACK,6)


def workshop(s):
    # Wall-mounted rubber wheels and the standing tyre on a studded pallet.
    for x,y,r in ((542,146,17),(605,175,13),(645,121,13)):
        s.block(x-3,y-r,x+3,y-r+8,36,STEEL,17)
        tyre(s,x,y,34,r)
    rack=s.at(553,FLOOR,68)
    rack.block(-69,-8,69,0,32,NAVY,64,1.5)
    for j in range(2):
        rack.post(0,-25-j*17,-8-j*17,0,33,RUBBER,mat=6)
        rack.post(0,-22-j*17,-12-j*17,0,33.6,BLACK,mat=6)
    tyre(rack,0,-79,0,35)
    for d in (-1,1):
        rack.block(40*d-11,-15,40*d+11,-8,27,BLUE,54)
        for z in (-17,0,17):rack.stud(40*d,-17.5,z,4.3,BLUE)
    # Wheeled balancing stand, red and green column gauges.
    t=s.at(460,FLOOR,58,-.14)
    for x in (-17,17):
        for z in (-12,12):
            hub(t,x,-6,z,6,BLACK,6)
            hub(t,x,-6,z+1,2.4,SILVER,2)
    t.block(-23,-26,23,-10,14,WHITE,30)
    t.block(-20,-79,20,-26,10,WHITE,12,1.5)
    t.block(-17,-76,17,-31,12,COOL,4,.8)
    for x in (-8,8):
        t.block(x-2,-73,x+2,-34,14,GREEN,2)
        for y in (-63,-44):hub(t,x,y,16,3.1,STEEL)
    t.block(-22,-30,22,-26,21,WHITE,14)
    for x in (-14,0,14):t.stud(x,-32,17,3.75,BLACK)
    for x in (-71,699):
        w=s.at(x,0,22)
        w.block(-30,56,30,75,12,STEEL,14)
        w.block(-26,60,26,70,14,'ffe8ad',4,.6,1)
        for j,c in enumerate((GREEN,WHITE,RED)):
            w.block(-30+j*20,75,-10+j*20,81,12,c,10)
        w.block(-30,114,30,126,12,BLUE,14)
        for j in range(4):
            u=-22+14.5*j
            w.block(u-4,116,u+4,125,16,YELLOW,6)
            w.post(u,109,155+j%2*10,17,2.4,STEEL)
            if j%2:rim(w,u,168,17,[(6,-2,STEEL),(6,2,STEEL),(3.5,2,STEEL),(3.5,-2,STEEL)],20)
            else:
                w.block(u-5,154,u+5,157,19,STEEL,4)
                for side in (-1,1):w.post(u+4*side,155,163,17,1.8,STEEL)
    # Compressed air cylinders with bands, narrow necks and pressure gauges.
    for x,c in ((643,BLUE),(680,RED)):
        s.post(x,221,FLOOR,80,17,c)
        s.post(x,212,221,80,17,c,8)
        s.post(x,202,212,80,7,STEEL)
        s.post(x,244,258,80,17.4,WHITE)
        s.post(x,296,FLOOR,80,18,NAVY)
        hub(s,x,206,89,7,STEEL)
        hub(s,x,206,90,5.5,WHITE,1.2)
        s.line(x,206,x+2,203,91,1.2,RED)


def guides(s):
    # Only the centers of the two click targets enter in presenter units.
    # Unproject them once so that shafts and caps share a true 3D axis.
    s.anchors={}
    for px,py,pitch,key,side,z in ((86,205,30,342,-1,351),(532,234,18,344,1,249)):
        f=(680-z)/680
        x,y,r=320+(px-320)*f,196+(py-196)*f,pitch*f
        axis=z-11
        s.post(x,y,FLOOR-12,axis,r*.34,WHITE)
        s.post(x,FLOOR-19,FLOOR,axis,r*.88,NAVY)
        s.post(x,FLOOR-21,FLOOR-15,axis,r*.69,SILVER)
        badge(s,key,x,y,r,'left' if side<0 else 'right',z=z)
        s.kit.anchors[key]=(px,py,pitch,pitch)
        # Guide rails made from straight 2-stud links with rounded joints.
        height=65 if side<0 else 39
        prev=(x,axis)
        for j in range(1,12):
            a=.08*max(0,j-4)
            u=prev[0]+side*18*cos(a)
            v=prev[1]+18*sin(a)
            q=s.at(prev[0],0,prev[1],atan2(v-prev[1],u-prev[0]))
            for h in (FLOOR-height,FLOOR-8):
                q.block(.03,h-3,17.97,h+3,6,WHITE,12,.6)
            s.post(u,FLOOR-height+3,FLOOR-11,v,3.15,WHITE)
            s.post(u,FLOOR-15,FLOOR-11,v,4.75,WHITE)
            s.post(u,FLOOR-5,FLOOR,v,4.9,WHITE)
            if j%4 in (0,1):
                s.post(u,FLOOR-height-6.15,FLOOR-height-3,v,4.9,WHITE)
                s.post(u,FLOOR-height-6.3,FLOOR-height-6.1,v,2.86,COOL)
            else:s.post(u,FLOOR-height-3.15,FLOOR-height-3,v,2.7,COOL)
            prev=(u,v)


def build(m):
    space=Space(m)
    shell(space)
    front_desk(space)
    dispenser(space)
    workshop(space)
    guides(space)
