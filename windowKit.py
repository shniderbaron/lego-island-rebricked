"""Recessed Town window assemblies in the surveyed 640 by 480 lens."""
from math import cos,sin,pi,exp,log

BLUE,EDGE,INK='0852cc','143b96','0a275a'
IVORY,ICE,RED='f9f8ea','acd8ef','d91124'


def bar(m,pts,color,depth=10):
    # Solid mullions around the two live street views. Preserve the survey
    # silhouette. Each side returns past the masonry on the rear plane.
    cx,cy=(sum(p[k] for p in pts)/4 for k in (0,1))
    low=[(cx+(x-cx)*exp(-depth/680),cy+(y-cy)*exp(-depth/680),z-depth) for x,y,z in pts]
    bevel=[]
    for j,(x,y,z) in enumerate(pts):
        u,v,_=pts[j-1];a,b,_=pts[(j+1)%4]
        l=max(1,((u-x)**2+(v-y)**2)**.5);r=max(1,((a-x)**2+(b-y)**2)**.5)
        bevel.append((x+.5*((u-x)/l+(a-x)/r),y+.5*((v-y)/l+(b-y)/r),z+.48))
    m.poly(bevel,color)
    for back,front in ((low,pts),(pts,bevel)):
        for j in range(4):m.poly([back[j-1],back[j],front[j],front[j-1]],color)


def island(s,light):
    # Waterline at y=0. Three staggered rows of 2x2 outcrop bricks support
    # the two top courses and the lighthouse's round base.
    for j in (-1,0,1):
        for i in range(-3+abs(j),4-abs(j)):
            h=2+2*(abs(i)<3)+2*(abs(i)<2)
            a=i*5
            b=j*4.8
            s.block(a-2.5,-h,a+2.5,1,b+2.4,('a96640','c97d37','e7b96a')[(i+2*j)%3],4.8,.27)
            s.block(a-2.5,-h-1.5,a+2.5,-h,b+2.4,'348941',4.8,.12)
            if abs(i)>1:
                for d in (-1.2,1.2):s.stud(a+d,-h-2.03,b,.79,'348941')
    for x,h in ((-11,8),(11,5),(7,8)) if light else ((-9,8),(-3,14),(3,11),(9,6)):
        for j in range(4):
            y=-5-h*(j+1)*.25
            s.post(x,y-3,y+1.35,0,3.7-.68*j,'076235',.68)
    if not light:return
    s.post(-2,-9,-7.4,0,5.1,INK)
    for j in range(4):
        s.post(-2,-13-4*j,-9-4*j,0,4.1-.33*j,IVORY if j%2 else RED,3.77-.33*j)
    s.post(-2,-26,-24.9,0,4.52,INK)
    s.post(-2,-30,-26,0,2.64,'ffbc21',mat=1)
    for a in (-2.3,2.3):s.post(a-2,-30,-26,1.38,.42,INK)
    s.post(-2,-32,-30,0,4.33,RED,1.86)
    s.stud(-2,-33,0,1.2,RED)
    s.block(-2.68,-10,-1.32,-8,4.15,INK,1,.12)


def sailboat(s):
    # The hull mould curls up at both ends of the keel. Its flare and
    # gunwales are separate rings around a recessed white deck.
    last=None
    for rx,rz,h,color in ((14,2,0,INK),(16.6,3.8,-1.3,RED),(18,4.55,-4.8,IVORY),
                          (18,4.56,-5.8,RED),(16.9,3.7,-5.95,RED),(16.9,3.7,-4.6,IVORY)):
        loop=[]
        for j in range(40):
            u,v=cos(j*pi/20),sin(j*pi/20)
            loop.append((rx*u,h*(1+.33*u**4),rz*v))
        if last:
            for j in range(40):s.poly([last[j-1],last[j],loop[j],loop[j-1]],color)
        last=loop
    for j in range(40):s.poly([(0,-4.6,0),last[j-1],last[j]],IVORY)
    for x in (-10,-7,7,10):
        for z in (-1.56,1.56):s.stud(x,-5.42,z,.97,IVORY)
    s.post(-1,-36,-4,0,.68,INK)
    s.post(-1,-8,-4,0,1.98,BLUE)
    s.block(-1,-10,14,-9,.82,INK,1.64,.25)
    # Full and jib sails curve independently into the wind.
    for side in (-1,1):
        for j in range(6):
            def pt(i,t):
                return (-1+side*(.8+13*t*i/6),-10-(22 if side>0 else 18)*(1-t),
                        sin(i*pi/6)*t*2.62+.32*side)
            for k in range(5):
                a=k/5;b=(k+1)/5
                color=IVORY if side<0 or k%2 else RED
                s.poly([pt(j,a),pt(j+1,a),pt(j+1,b),pt(j,b)],color)
    s.poly([(-1,-36,0),(6,-35,1.4),(-1,-32,0)],RED)


def window(m,corners,scene):
    from roomSpace import Space
    # Take only the center and extent of the old action-space opening. Build
    # a rectangular sash with plumb jambs and identical square cross sections.
    px=sum(x for x,y,z in corners)*.25
    py=sum(y for x,y,z in corners)*.25
    plane=sum(z for x,y,z in corners)*.25
    k=exp(-plane/680)
    width=abs(corners[1][0]-corners[0][0])
    height=sum(y for x,y,z in corners[2:])*.5-sum(y for x,y,z in corners[:2])*.5
    a=px-width/2
    t=py-height/2
    w=width*k;h=height*k
    m0=Space(m,320+(a-320)*k,196+(t-196)*k,680*(1-k))
    # The sky closes the rear of the recess. The sloping water extends
    # from its horizon to the inner sill, behind the transparent pane.
    def plane_at(x,y,d):
        f=k+d/680
        return (320+(x-320)*f,196+(y-196)*f,680*(1-f))
    sky=Space(m)
    l=a-1.2;r=a+width+1.2;base=t+height+2
    sky.poly([plane_at(x,y,22) for x,y in ((l,t-2),(r,t-2),(r,201),(l,201))],'47b8fa',7)
    sky.poly([plane_at(l,201,22),plane_at(r,201,22),plane_at(r,base,8),plane_at(l,base,8)],'139fd5',8)
    # Each aperture is sealed to the sky behind the outer trim. Left and
    # right reveals are real columns. The top and bottom rails meet end-on.
    B=m0.block
    mid=h/2
    for x in (-2.2,w-2.2):
        B(x,-2.2,x+4.4,h+2.2,4.5,'e9e9df',26.6,.54)
    for y in (-2.2,h-2.2):
        B(2.2,y,w-2.2,y+4.4,4.5,'e9e9df',26.6,.54)
    # Five- or six-stud windows sit between a pair of separate moulded
    # uprights. The top and bottom rail engage behind their face plates.
    pitch=w/(6 if w<100 else 7)
    for x in (-3.8,w-5.4):
        for j in range(4):
            B(x,h*j/4,x+9.2,h*(j+1)/4,11,BLUE,16,.65)
    for y in (0,mid-2.85,h-5.7):
        B(5.4,y,w-5.4,y+5.7,9,BLUE,11,.54)
    B(5.4,mid+2.85,w-5.4,mid+4.15,8.7,EDGE,7,.21)
    # Build a load-bearing cornice with a projecting, studded blue plate.
    # Its bottom reveal stays visible from below through the camera sweep.
    B(-4,-4,w+4,0,13,EDGE,19,.48)
    B(-6,-11,w+6,-4,18,BLUE,24,.68)
    for j in range(round(w/pitch)):
        m0.stud((j+.5)*pitch,-11-.18*pitch,9,.3*pitch,BLUE)
    for y,v in ((5.7,mid-2.85),(mid+2.85,h-5.7)):
        for x in (5.4,w-7.5):B(x,y,x+2.1,v,4,EDGE,6,.34)
        for z in (y,v-1.8):B(7.5,z,w-7.5,z+1.8,4,EDGE,6,.34)
        m0.poly([(x,b,1.45) for x,b in ((7.25,y+1.6),(w-7.25,y+1.6),
                                         (w-7.25,v-1.6),(7.25,v-1.6))],'74c8e5',13)
        for x in (7.5,w-8.24):B(x,y+1.8,x+.74,v-1.8,2,ICE,1.1,.11)
    B(-6,h,w+6,h+7,22,BLUE,26,.72)
    B(-4,h+7,w+4,h+11,15,EDGE,19,.52)
    for j in range(round(w/pitch)):
        m0.stud((j+.5)*pitch,h-.18*pitch,15.8,.3*pitch,BLUE)
    # Keep the masthead and the light above the water and below the
    # mullion, including the shallower transom on the revolving-door floor.
    bar_y=py+5.5/k
    if scene in (0,3):
        # Boat bows cross the sightline at 3/4 view; the water's surface
        # hides the bottom of the keel.
        boat=Space(m,*plane_at(px,max(231,bar_y+37/k),11.0),.28 if scene==0 else -.36)
        sailboat(boat)
    else:
        rock=Space(m,*plane_at(px,max(222,bar_y+34/k),11.7),-.08 if scene==1 else .08)
        island(rock,scene==1)


def wing(m,jamb,side):
    for k,a in enumerate((-203,-97)):
        b=a+88
        window(m,[jamb(x,y,30) for x,y in ((a,87),(b,87),(b,258),(a,258))],k+2*side)
        for top,base,color in ((42,56,BLUE),(56,64,'ffcb12'),(64,69,RED)):
            low,high=([jamb(x,y,d) for x,y in ((a-9,top),(b+9,top),(b+9,base),(a-9,base))]
                      for d in (-8,4))
            m.poly(high,color)
            for j in range(4):
                m.poly([low[j-1],low[j],high[j],high[j-1]],color)
