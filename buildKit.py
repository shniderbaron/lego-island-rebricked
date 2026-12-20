"""Fixed-camera bays for the four construction games.

The old presenter still moves the rack, parts, builder, assembled vehicle,
and inspection preview. Nothing on the working shelf is baked into the room.
Projections are measured in the original 640 x 480 action coordinates.
"""
from math import pi,cos,sin,hypot,log1p,expm1,exp

WHITE='f5f6f1'; STEEL='687484'; ALU='b9c5ce'; SHADE='353f4c'; BLACK='171b24'
RED='d91c26'; WINE='800f18'; GOLD='ffca12'; BLUE='1147bb'; NAVY='0d2857'
TEAL='20688b'; GREEN='068340'; GLASS='21b5cd'; LAMP='fff6c0'; CREAM='f6dbab'


def panel(m,pts,color,depth=3,mat=0):
    """Solid facing with returns parallel to the optical axis."""
    s=exp(-depth/680)
    back=[(320+(x-320)*s,196+(y-196)*s,z-depth) for x,y,z in pts]
    m.poly(pts,color,mat)
    for j in range(len(pts)):
        m.poly([pts[j-1],pts[j],back[j],back[j-1]],color,mat)


def buttons(m):
    return lambda *a,**kw:boss(m,*a,**kw)


def boss(m,x,y,z,rx,ry,c,mat=0):
    """Front cap with a rolled moulding and a real cylindrical skirt."""
    if mat==2:
        return m.disc(x,y,z,rx,ry,c,mat)
    n=36 if max(rx,ry)>9 else 20
    r=min(rx,ry)
    ang=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    def rim(t,h):
        s=exp(-h/680)
        return [(320+(x-320+t*rx*u)*s,196+(y-196+t*ry*v)*s,z-h) for u,v in ang]
    cap,lip,base=rim(.92,0),rim(1,.08*r),rim(1,min(12,.5*r))
    top=[(0,0,-1)]*n
    edge=[(ry*u/r,-rx*v/r,0) for u,v in ang]
    m.poly(cap,c,mat,top)
    for a,b,A,B in ((cap,lip,top,edge),(lip,base,edge,edge)):
        for i in range(n):
            m.poly([a[i-1],a[i],b[i],b[i-1]],c,mat,[A[i-1],A[i],B[i],B[i-1]])


def ring(m,x,y,z,r,bore,c,depth=2,n=40,mat=0):
    """Moulded wheel/rim with rounded shoulders, hub or open bore."""
    shoulder=min((r-bore)/3,depth*.5)
    profile=[(r,-depth,1,0),(r,-shoulder,1,0),(r-shoulder,0,0,1),
             (bore+shoulder,0,0,1),(bore,-shoulder,-1,0),(bore,-depth,-1,0)]
    def vertex(i,k):
        a=2*pi*i/n;u,v=cos(a),sin(a)
        R,h,s,d=profile[k]
        return (x+R*u,y+R*v,z+h),(s*u,-s*v,-d)
    for j in range(n):
        for k in range(len(profile)-1):
            p,N=zip(*(vertex(i,t) for i,t in ((j,k),(j+1,k),(j+1,k+1),(j,k+1))))
            m.poly(p,c,mat,N)


def peg(m,x,y,z,r,c,mat=0,ry=None,n=24):
    """Stud with an elliptical face and smooth barrel in the fixed projection."""
    if ry is None:ry=max(.18,abs(y-196)/680)*r
    h=.47*r
    def pt(i,d):
        a=pi*i/n
        return x-r*cos(a),y+d+ry*sin(a),z+r*sin(a)
    def normal(i):
        a=pi*i/n
        return -cos(a),0,-sin(a)
    for i in range(2*n):
        m.poly([pt(i,h),pt(i,0),pt(i+1,0),pt(i+1,h)],c,mat,
               [normal(i),normal(i),normal(i+1),normal(i+1)])
    m.poly([pt(i,0) for i in range(2*n)],c,mat,[(0,1,0)]*(2*n))


def axle(m,x,y,u,v,z,r,c,n=18):
    """Cylindrical clip or shaft lying parallel to the glass."""
    length=hypot(u-x,v-y)
    if length<.001:return
    nx=(y-v)/length;ny=(u-x)/length
    def vert(i,a,b):
        t=pi*i/n
        f=exp(r*sin(t)/680)
        return 320+(a-320+r*nx*cos(t))*f,196+(b-196+r*ny*cos(t))*f,z+r*sin(t)
    def normal(i):
        t=pi*i/n
        return nx*cos(t),-ny*cos(t),-sin(t)
    for a,b in ((x,y),(u,v)):
        m.poly([vert(i,a,b) for i in range(2*n)],c)
    for i in range(2*n):
        m.poly([vert(i,x,y),vert(i,u,v),vert(i+1,u,v),vert(i+1,x,y)],c,0,
               [normal(i),normal(i),normal(i+1),normal(i+1)])


def oil(m,x,y,z):
    """Small pump oiler with flared base, taper, plunger, bail and curved spout."""
    c=TEAL
    m.post(x,y-4,y,z,10,c)
    m.post(x,y-18,y-4,z,9,c,rt=4.7)
    m.post(x,y-20,y-18,z,5,c)
    m.post(x,y-23,y-20,z,2.35,STEEL)
    axle(m,x-9,y-23,x+1,y-23,z+1,1.65,c)
    for a,b,u,v,r in ((-5,-17,-10,-17,2),(-10,-17,-14,-4,2),(-14,-4,-8,-4,2),
                      (4,-15,15,-19,1.6),(15,-19,24,-20,1.4),(24,-20,29,-19,1.1)):
        axle(m,x+a,y+b,x+u,y+v,z,r,c,10)


def floorZ(y):
    return 680*log1p(expm1(275/680)*(y-244)/246)


def inlay(m,pts,c,z=.3,mat=0):
    outline=[(x,y,floorZ(y)+z) for x,y in pts]
    if mat==0 and z>=1:panel(m,outline,c,z)
    else:m.poly(outline,c,mat)


def courses(m,l,r,t,b,c,opening=None):
    """Construct 1x2 and 1x3 running bond. Leave through-openings for
    the garage door and aquarium. All bricks have a beveled front and
    solid sides. The front of the fitted wall is the datum z=0."""
    pitch=16
    h=pitch*1.2
    for row in range(int((b-t)/h)+1):
        y=t+row*h
        v=min(y+h,b)
        if v-y<.3:continue
        a=l
        for n in range(40):
            if a>=r-.3:break
            x=min(a+pitch*(1 if not n and row%2 else (3 if (n+row)%4==1 else 2)),r)
            left,right=(opening(y),opening(v)) if opening else ((r,r),(r,r))
            for i in (0,1):
                lo=max(a,left[1]) if i else a
                hi=x if i else min(x,left[0])
                lu=max(a,right[1]) if i else a
                hu=x if i else min(x,right[0])
                if hi-lo<.2 and hu-lu<.2:continue
                if abs(hi-hu)+abs(lo-lu)<.01:
                    m.block(lo,y,hi,v,0,c,pitch,.62)
                else:
                    # The recess is underneath the sloped blue edge beams.
                    panel(m,[(lo,y,0),(max(lo,hi),y,0),(max(lu,hu),v,0),(lu,v,0)],c,pitch)
            a=x


def ledge(m,x,y,z,count,pitch,c,depth=None):
    """A plate with one row of ABS studs. y is its bearing surface."""
    from roomSpace import Space
    scale=exp(-z/680)
    local=Space(m,320+(x-320)*scale,196+(y-196)*scale,680*(1-scale))
    p=pitch*scale
    local.block(0,0,p*count,p*.4,0,c,(depth*scale if depth else p),.63)
    for i in range(count):
        local.stud(p*(i+.5),-p*.18,-p*.5,p*.3,c)


def foundation(m,style):
    """Shared deck alignment, tiled platform and studded flanks."""
    b=m.block
    wall,deck,strip=[(CREAM,SHADE,WINE),(ALU,GREEN,GOLD),('898b96',GREEN,RED),
                     ('dbe3ea','d8dfeb',RED)][style]
    opening=None
    if style==2:
        opening=lambda y:(140+(y+24)*42/271,504-(y+24)*42/271)
    courses(m,-220,860,-24,247,wall,opening)
    # One depth datum below the tools along both returns.
    for l,r in ([(-220,182),(462,860)] if style==2 else [(-220,860)]):
        for a in range(l,r,64):
            b(a,232,min(a+64,r),244,3,strip,3,.42)
    inlay(m,[(-220,244),(860,244),(860,490),(-220,490)],deck,.02,3)
    # Tiled centre under the live stage. Guards remain outboard at every depth.
    start=[(190,502),(186,507),(168,472),(190,487)][style]
    stop=[(-107,709),(-100,720),(-33,669),(93,569)][style]
    edge=[GOLD,GOLD,BLUE,STEEL][style]
    left,right=start; endL,endR=stop
    def side(j,t):return start[j]+(stop[j]-start[j])*t
    def plane(t):return 246+244*t
    inlay(m,[(left,246),(right,246),(endR,490),(endL,490)],'ededef' if style==3 else '92969f',.48,5)
    for sideIndex in (0,1):
        d=1 if sideIndex==0 else -1
        def band(t,w):
            return side(sideIndex,t)+d*w*(1+t),plane(t)
        rail=(15,16,5,12)[style]
        for z,w,c in ((1,rail+3,BLACK),(1.5,rail,edge)):
            inlay(m,[band(0,0),band(0,w),band(1,w),band(1,0)],c,z)
        # Individual tile caps follow the continuous rail support. Compute
        # the joints at a constant interval along the lane in camera depth.
        endDepth=1-exp(-275/680)
        def step(n):
            return (246/(1-endDepth*n/9)-246)/(244*expm1(275/680))
        for i in range(9):
            a,bottom=step(i),min(step(i+1),1)
            a+=.0016
            bottom-=.0016
            inlay(m,[band(a,.42),band(a,rail-.42),band(bottom,rail-.42),
                     band(bottom,.42)],edge,2.17)
    # Stud rows share both axes and origin with the physical 58-unit tiles.
    # The depth at each point is the inverse of the Kit projection.
    from math import log,ceil
    d=exp(-275/680)
    slope=(294*d-48)/(680*(1-d))
    c=1/hypot(1,slope);s=slope*c
    n=20
    angles=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    offset=48*s
    for row in range(ceil(offset/29-.5),11):
        run=29*(row+.5)-offset
        Y,Z=-48-s*run,680-c*run
        y=196-680*Y/Z
        if y>497 or y<248:continue
        t=(y-246)/244
        for i in range(-19,19):
            X=29*(i+.5);x=320+680*X/Z
            if x< -190 or x>830:continue
            if side(0,t)-10*680/Z<x<side(1,t)+10*680/Z:continue
            if style==0 and (y<301 and x<120 or y<273 and x>526): continue
            def barrel(u,v,r,h):
                a=X+r*u;b=Y-s*r*v+c*h;z=Z-c*r*v-s*h
                return 320+680*a/z,196-680*b/z,-680*log(z/680)
            foot,lip,cap=([barrel(u,v,r,h) for u,v in angles] for r,h in ((8.5,-.25),(8.5,3.25),(7.95,3.85)))
            lateral=[(u,-s*v,-c*v) for u,v in angles]
            top=[(0,c,-s)]*n
            for a,rimPts,A,B in ((foot,lip,lateral,lateral),(lip,cap,lateral,top)):
                for k in range(n):
                    m.poly([a[k-1],a[k],rimPts[k],rimPts[k-1]],deck,0,[A[k-1],A[k],B[k],B[k-1]])
            m.poly(cap,deck,0,top)
    # Overhead strips mounted on 1 x 4 lamp housings in the extensions.
    for x in (-51,691):
        b(x-38,20,x+38,37,22,SHADE,22)
        ledge(m,x-40,13.6,22,5,16,strip)
        b(x-32,37,x+32,41,19,STEEL,19,.82)
        b(x-32,24,x+32,34,25,LAMP,4,1,1)
        for s in (-1,1):b(x+s*29-1.4,23,x+s*29+1.4,35,27,ALU,4)
    for x in (-148,788):
        for j in range(13):
            y=-12+j*20
            b(x-11,y,x+11,y+20,25,BLUE if style==2 else strip,25)
        ledge(m,x-17,11,31,2,17,ALU)
        b(x-16,229,x+16,254,34,SHADE,17)


def wrench(m,x,y,z,f,g=STEEL):
    """Stud-mounted hand tools. f selects screwdriver, ring or open-end wrench."""
    axle(m,x,y+5,x,y+30,z,2.45,g)
    if f==0:
        axle(m,x,y,x,y+14,z,1.6,ALU)
        m.block(x-2.6,y-2,x+2.6,y+3,z+2,g,3,.6)
        axle(m,x,y+18,x,y+31,z,3.45,BLACK)
    elif f==1:ring(m,x,y+5,z+3,6.5,3.3,g,3,24)
    elif f==2:
        for s in (-1,1):
            axle(m,x,y+10,x+5*s,y+6,z,1.9,g)
            axle(m,x+5*s,y+6,x+5*s,y-1,z,1.9,g)
            boss(m,x+5*s,y+6,z+1.1,1.9,1.9,g)
    elif f==3:
        axle(m,x-7,y+3,x+7,y+3,z+3,2.8,g)
        m.block(x-8,y,x-4,y+7,z+5,g,4)
    m.block(x-5,y+12,x+5,y+19,z-4,GOLD,6)
    for s in (-1,1):
        m.block(x+s*4-1.25,y+11.5,x+s*4+1.25,y+20,z+2,GOLD,5)


def toolbox(m,x,y,z,c):
    b=m.block
    for a in (x+17,x+60):
        m.post(a,y-6,y+2,z,6,STEEL)
        boss(m,a,y+6,z+7,8,8,BLACK)
        boss(m,a,y+6,z+7.3,3.4,3.4,ALU)
    b(x,y-56,x+78,y,z,c,43,1.5)
    b(x+4,y-51,x+74,y-4,z+2,SHADE,3)
    for i in range(3):
        t=y-49+15*i
        b(x+6,t,x+72,t+14,z+5,c,4)
        b(x+27,t+2,x+51,t+6,z+7,ALU,3)
    b(x-2,y-63,x+80,y-56,z+1,BLACK,45)
    oil(m,x+27,y-64,z-4)


def spare(m,x,y,z,r):
    ring(m,x,y,z,r,.62*r,BLACK,r*.32,40,6)
    for i in range(24):
        a=i*pi/12
        m.line(x+.85*r*cos(a),y+.85*r*sin(a),x+1.04*r*cos(a),y+1.04*r*sin(a),z+.1,r*.135,SHADE,6)
    boss(m,x,y,z-.5,r*.64,r*.64,STEEL)
    ring(m,x,y,z+.3,r*.62,r*.49,ALU,3,28)
    boss(m,x,y,z+.4,.27*r,.27*r,BLACK)
    for i in range(4):
        a=(i+.5)*pi/2
        boss(m,x+r*.36*cos(a),y+r*.36*sin(a),z+.6,r*.066,r*.066,WHITE)


def pitwall(m,style):
    # Tire cradle under the ceiling fan. Tools and drawers opposite.
    b=m.block
    x=-51
    b(x-40,55,x+40,132,22,SHADE,22)
    for side in (-1,1):
        for dy in (-30,30):boss(m,x+side*34,93+dy,23,2.6,2.6,ALU)
    boss(m,x,93,23,34,34,BLACK)
    for j in range(6):
        a=j*pi/3
        panel(m,[(x+r*cos(a+b),93+r*sin(a+b),24+d) for r,b,d in
               ((5,0,0),(29,.15,0),(26,.66,2),(5,.6,3))],STEEL)
    ring(m,x,93,30,36,32,ALU,5)
    boss(m,x,93,32,8,8,ALU)
    for j in range(-2,3):
        axle(m,x-31,93+j*11,x+31,93+j*11,33,.75,SHADE,8)
    spare(m,x,189,62,41)
    b(x-44,230,x+44,240,70,RED,46)
    x=691
    b(x-39,57,x+39,148,27,SHADE,27)
    ledge(m,x-40,50.6,28,5,16,STEEL)
    for j in range(7):
        for k in range(8):boss(m,x-31.5+9*k,65+j*12,27.6,1.75,1.75,BLACK)
    for row in range(2):
        for j in range(4):
            wrench(m,x-27+18*j,62+43*row,35,(j+row)%4,ALU)
    toolbox(m,x-39,242,53,BLUE if style else RED)


def lamp(m,x,y,w,z):
    m.block(x-w-3,y-5,x+w+3,y+3,z,SHADE,5)
    m.block(x-w,y-2,x+w,y+2,z+3,LAMP,3,.9,1)


def monitor(m,x,y,w,h,z,round_screen=False):
    """Embossed preview grid. The game draws the actual next part here."""
    if not round_screen:
        m.block(x-w/2,y-h/2,x+w/2,y+h/2,z,'071e20',1,.3)
    for j in range(-5,6):
        v=j*.082
        u=(.25-v*v)**.5 if round_screen else .49
        col='20735d' if j==0 else '11504c'
        m.block(x-u*w,y+v*h-.22,x+u*w,y+v*h+.22,z+.36,col,.58,.075)
        m.block(x+v*w-.22,y-u*h,x+v*w+.22,y+u*h,z+.51,col,.66,.075)


def build(m):
    """Dune buggy workshop. Bottle centres follow the paint-button masks."""
    b,d,p=m.block,buttons(m),m.poly
    foundation(m,0)
    pitwall(m,0)
    # Deep storage bay with the moving white rack drawn by the build game.
    b(183,51,506,247,5,WINE,5)
    for j in range(8):
        for k in range(6):
            x=188+58*k
            y=59+22.5*j
            b(x,y,min(505,x+58),y+22.5,7,'390e18',2,.32)
    p([(470,239,7),(505,59,7),(504,62,16),(504,243,16)],RED)
    p([(194,237,7),(470,239,7),(504,243,16),(188,243,16)],WINE)
    p([(188,59,7),(194,237,7),(188,243,16),(188,59,16)],RED)
    for x in (180,504):
        for j in range(12):
            y=16+19*j
            b(x,y,x+9,y+19,16,RED,11)
            b(x+1.6,y+1,x+7.4,y+18,16.7,WINE,1,.44)
    b(187,240,505,260,26,BLACK,12)
    for j in range(16):
        x=187+j*19.875
        b(x,237,x+19.875,244,27,GOLD,12,.56)
    # Roll-up door. The curved bottom returns to the lintel without facets.
    for x in (172,513):
        b(x-7,6,x+9,100,36,WINE,31)
        for j in range(9):
            b(x-8,9+10*j,x+10,18+10*j,41,RED,18)
    for i in range(4):
        y=12+20*i
        b(179,y,513,y+20,39-i*.5,'516c7c',18,1)
        axle(m,181,y+18,511,y+18,39.3-i*.5,1.3,STEEL,10)
    lamp(m,345,95,143,40)
    for x in (172,522):
        for y in range(14,101,20):
            boss(m,x,y,43,4.6,4.6,WINE)
            ring(m,x,y,45,5.1,3.1,RED,4,20)
    # Preview screen. The live 3D rotating part occupies its own presenter.
    b(57,90,107,122,19,STEEL,13)
    b(58,115,108,122,24,SHADE,14)
    b(19,35,122,105,38,GOLD,20,1.6)
    for i in range(5):peg(m,32+19*i,32,27,5.5,GOLD)
    for x in (22.8,120):
        for y in (43,58,73,88,99):d(x,y,39.8,2.56,2.56,GOLD)
    b(26,41,118,98,39.6,BLACK,2)
    b(29,43,116,96,40.2,'041715',1,.3)
    monitor(m,72.5,69.5,87,53,40.3)
    # Tool clips, barrels, and hand oiler beside the pump.
    b(86,168,155,179,10,GOLD,10,.67)
    for i,f in enumerate((0,3,1,2)):wrench(m,95+17*i,157,18,f,SHADE)
    for x in (9,46):
        for y,v,c in ((193,199,GOLD),(199,240,BLUE),(240,247,GOLD)):
            m.post(x,y,v,33,17,c)
        for a in (x-7,x+7):peg(m,a,190,37,5,GOLD)
    oil(m,150,249,35)
    # Low repair jack extending just past the edge of the original lens.
    inlay(m,[(-41,283),(39,270),(136,274),(61,314),(-43,320)],BLACK,3,6)
    for x in (-53,31):
        d(x,337,146,9,9,BLACK);d(x,337,147,4,4,ALU)
    b(-63,318,41,335,148,WINE,49,1.3)
    b(-64,315,35,328,153,RED,41)
    for a in (-57,-9,19):peg(m,a,311,150,6,RED)
    b(-29,295,-9,320,150,RED,23)
    axle(m,9,322,89,299,156,3,RED)
    axle(m,10,322,52,310,156,6,WINE)
    d(22,319,163,6,6,RED)
    d(22,319,164,2,2,BLACK)
    # Shelf, visible through the gaps between bottles.
    b(529,17,636,225,14,STEEL,12)
    b(542,23,630,169,16,SHADE,3)
    for x in (528,627):b(x,18,x+9,218,43,ALU,32)
    for y in (16,71,123,169):b(528,y,637,y+9,44,ALU,28)
    for j in range(5):peg(m,541+j*20,13,37,5.6,ALU)
    for x in (534,631):
        for y in (20,75,127,173):boss(m,x,y,45,2.5,2.5,STEEL)
    for y in (71,123):b(537,y+2,627,y+5,45.4,WHITE,2,.4)
    for j in range(2):
        for i in range(3):
            x=557.5+25.5*i-2*j; y=71+52*j
            # Plain 1 x 1 cylinders, neck and cap are separate moulds.
            m.post(x,y-22,y,30,9,STEEL if not j or i==0 else (ALU if i==1 else BLACK))
            m.post(x,y-24,y-22,30,9,ALU)
            m.post(x,y-28,y-24,30,7,WHITE)
            m.post(x,y-33,y-28,30,4.3,WHITE)
    # Wall brush, angled handle and natural bristles.
    axle(m,529,92,544,135,51,3.6,TEAL)
    axle(m,527,88,532,102,51,6,NAVY)
    axle(m,527,108,521,122,52,6.2,CREAM)
    # Decal booklet rests on the tool trolley. Its content remains live.
    for x in (561,600):
        m.post(x,253,270,56,7,STEEL)
        d(x,271,67,9,9,BLACK);d(x,271,68,3,3,STEEL)
    b(531,165,628,258,68,RED,52,1.6)
    for j in range(2):
        y=204+21*j
        b(545,y,622,y+20,72,CREAM,4)
        b(570,y+3,592,y+7,75,STEEL,4)
    b(528,186,630,196,73,WINE,32)
    for i in range(5):peg(m,541+i*18,163,55,5.2,RED)
    b(568,147,621,190,81,NAVY,12)
    b(566,140,623,187,84,WHITE,5)
    p([(571,137,86),(620,137,86),(628,181,93),(578,181,93)],BLUE)
    for i in range(3):
        for j in range(2):
            x=581+i*2.6+j*23
            peg(m,x,143+14*i,89+2*i,5,BLUE,ry=3.6)
        d(568+i*2.3,145+14*i,95,4,7,WHITE)
    m.post(586,318,337,128,12,BLUE)
    peg(m,586,314,132,7,BLUE)
    pump(m)


def well(m,x,y,z,r,c):
    boss(m,x,y,z,r,r,c)
    ring(m,x,y,z+1.5,r,.74*r,STEEL,2,22)


def numeral(m,x,y,z,h,digit,c):
    """Solid raised digits on the podium and the lineup scale."""
    segments=((0,0,5,1),(4,0,5,4.9),(4,5,5,10),(0,9,5,10),
              (0,5,1,10),(0,0,1,4.9),(0,4.5,5,5.5))
    for j in ('012345','12','01643','01623','5612','05623','056234','012','0123456','012356')[digit]:
        a,b,u,v=segments[int(j)]
        m.block(x+a*h*.1,y+b*h*.1,x+u*h*.1,y+v*h*.1,z+.045*int(j),c,.64,.055)


def octan(m):
    """Hand-shaped Octan badge, elliptical counters and an S-shaped seam."""
    def arc(x,y,w,h,v,a,b,color,z,n=32):
        for i in range(n):
            left=a+(b-a)*i/n
            right=a+(b-a)*(i+1)/n
            def pt(t,d):return x+(w-d)*cos(t),y+(h-.78*d)*sin(t),z
            pts=[pt(left,0),pt(right,0),pt(right,v),pt(left,v)]
            m.poly(pts,color)
            for k,l in ((0,1),(2,3)):
                m.poly([pts[k],pts[l],(*pts[l][:2],z-1.4),(*pts[k][:2],z-1.4)],color)
            if b-a<6.27:
                if i==0:m.poly([pts[0],pts[3],(*pts[3][:2],z-1.4),(*pts[0][:2],z-1.4)],color)
                if i==n-1:m.poly([pts[1],pts[2],(*pts[2][:2],z-1.4),(*pts[1][:2],z-1.4)],color)
    # The two lobes share a narrow dark channel.
    boss(m,216,59,49.8,41,23,BLACK)
    for s,c in ((1,RED),(-1,GREEN)):
        def ends(t):
            q=sin(t)
            y=59+s*q*20.5
            a=216+s*38*cos(t)
            b=216+s*38*cos(t)*(-.79*q**3-.095*q)+s*1.2*cos(t)
            return (a,y,51.4),(b,y,51.4)
        for i in range(32):
            (u,v),(r,d)=ends(pi*(i/32-.5)),ends(pi*((i+1)/32-.5))
            panel(m,[u,r,d,v],c,1.78)
    for w,c,g,z in ((1.7,BLACK,BLACK,50.1),(0,RED,GREEN,51.6)):
        arc(300,59,27+w,20+w,13+2*w,0,2*pi,c,z)
        arc(361,65,24+w,15+w,11+2*w,.84-w*.035,2*pi-.84+w*.035,c,z)
        arc(438,65,22+w,15+w,11+2*w,0,2*pi,g,z)
        arc(490,61,19+w,11+w,10+2*w,pi,2*pi,g,z)
        for l,t,r,b in ((401,49,410,55),(379,49,386,55),(448,50,460,80),
                         (471,50,481,80),(499,61,509,80)):
            m.block(l-w,t-w,r+w,b+w,z+.07,g,1.7,.29)
        panel(m,[(386-w,49-w,z),(396-w,40-w,z),(401+w,40-w,z),
                 (401+w,71,z),(386-w,71,z)],g,1.7)
        panel(m,[(386-w,71,z),(401+w,71,z),(409+w,70,z),
                 (409+w,77+w,z),(401,80+w,z),(390-w,78+w,z)],g,1.7)


def race(m):
    """Octan racing pit with raised two-colour sponsor lettering."""
    b,d,p=m.block,buttons(m),m.poly
    foundation(m,1)
    pitwall(m,1)
    for x in range(-165,808,57):
        b(x,140,x+57,163,9,GOLD,9,.6)
        b(x,163,x+57,168,11,BLUE,10,.35)
    for x in list(range(-110,167,19))+list(range(544,786,19)):
        d(x,151,12,6,6,GOLD)
    ledge(m,48,111,34,6,17,GREEN)
    for x in (10,23,36):
        for y in (111,124):d(x,y,17,5.5,5.5,GOLD)
    b(183,57,506,246,14,SHADE,10)
    b(206,77,487,242,16,BLACK,3)
    for y in range(177,243,22):
        for x in range(207,487,56):b(x,y,x+56,y+22,17,'314669',2,.5)
    for x in (187,487):
        for y in range(87,248,23):
            b(x,y,x+21,y+23,34,STEEL,20)
            b(x+3,y+3,x+18,y+20,34.5,SHADE,1,.3)
    b(185,240,508,263,40,RED,12)
    for j in range(17):
        x=185+j*19
        b(x,239,x+19,248,42,GOLD,9,.53)
    # Outward-tapered trusses with open bays.
    for side in (0,1):
        def tx(x):return 185+x if not side else 509-x
        def point(y,x):return tx(x),y,30
        for y,k in ((90,-27),(145,-36),(193,-44),(249,-52)):
            b(tx(k+3),y,tx(0),y+6,29,WHITE,14,.54)
            for x in (tx(k+4),tx(-3)):d(x,y+3,32,2.3,2.3,ALU)
        panel(m,[point(91,-26),point(91,-19),point(254,-46),point(254,-53)],WHITE,15)
        b(tx(-6),92,tx(0),255,30,WHITE,15)
        for y in (114,170,222):
            for x in (tx(-3),tx(-22-(y-91)*.165)):
                d(x,y,31,2.16,2.16,ALU)
                d(x,y,31.2,1.33,1.33,STEEL)
    b(148,29,558,90,48,WHITE,42,1.5)
    b(151,31,555,88,48.5,'a5a5a1',1,.15)
    octan(m)
    ledge(m,149,21,48,20,20,WHITE)
    for x in (155,551):
        for y in (37,81):d(x,y,50,2.35,2.35,STEEL)
    lamp(m,346,93,135,46)
    # Pit crane, chain, hook and diagnostic display.
    b(38,-20,142,133,23,BLACK,18)
    b(45,7,153,111,32,STEEL,12)
    b(45,4,153,9,34,WINE,4)
    b(45,105,153,110,35,GREEN,4)
    b(62,20,146,82,34,BLACK,4)
    monitor(m,104,51,82,60,34.5)
    b(-99,134,-19,148,71,RED,43)
    axle(m,-62,141,25,70,57,15,RED)
    d(-62,136,73,15,15,WINE)
    d(-62,136,74,7,7,ALU)
    d(25,70,73,12,12,WINE);d(25,70,74,4.4,4.4,ALU)
    for y in (88,117):
        b(16,y,40,y+17,65,STEEL,26)
        for t in (y,y+16):
            d(28,t,66,12,12,STEEL);d(28,t,67,6,6,SHADE)
    axle(m,29,140,34,155,58,5,STEEL)
    for j in range(16):
        a=pi*(1-j/16);v=a-pi/16
        axle(m,45+11*cos(a),153+10*sin(a),45+11*cos(v),153+10*sin(v),59,4.5-j*.135,STEEL,8)
    # Numbered victory blocks. Their printed faces move neither with the
    # flag nor the shifter.
    for x,y in ((10,241),(45,222),(83,241)):
        b(x,y,x+38,270,51,WHITE,22)
        for s in (x+9,x+28):peg(m,s,y-4,43,6,STEEL)
    for x,y,j in ((29,250,2),(64,233,1),(102,250,3)):
        col=(GOLD,STEEL,'b4602b')[j-1]
        numeral(m,x-(4.5 if j==1 else 3.2),y-6.5,53,13,j,col)
        for side in (-1,1):
            for k in range(6):
                a=.2+k*.45
                u=x+side*(5+6*sin(a));v=y-7*cos(a)
                panel(m,[(u-2*side,v-.9,52.5),(u+1.4*side,v-1.1,52.5),
                         (u+1.7*side,v+.2,52.5),(u,v+1.1,52.5)],GREEN,1.6)
    for x,c in ((4,BLUE),(50,RED),(95,BLUE)):
        p([(x+9,267,73),(x+48,267,73),(x+43,299,155),(x-6,299,155)],c)
        b(x-6,299,x+43,305,156,c,9)
        for s in (x+16,x+36):peg(m,s,262,74,6,c)
    # Pit lights/paint wells and a closed sticker album.
    b(559,46,624,125,24,STEEL,19)
    b(559,46,624,67,27,WHITE,5)
    ledge(m,558,39.4,28,4,17,WHITE)
    for j in range(6):
        b(562+j*10,52,569+j*10,62,30,BLACK,5,.42)
        b(563+j*10,53,568+j*10,59,31,RED if j<3 else GREEN,2,.45,1)
    b(557,125,626,131,27,SHADE,26,.86)
    for y in (95,114):
        for x in (571,591,610):well(m,x,y,34,9,BLACK)
    b(535,218,625,283,87,WHITE,43)
    for x in (541,616):
        for y in (227,262):d(x,y,88,2.2,2.2,ALU)
    b(535,275,625,283,89,NAVY,4,.6)
    b(535,245,625,253,91,BLUE,17)
    b(553,203,610,244,96,WHITE,6)
    p([(552,189,96),(600,189,96),(611,236,108),(563,236,108)],RED)
    for i in range(3):
        for j in range(2):peg(m,563+i*3+j*21,195+15*i,101+4*i,5,RED,ry=3.8)
        d(551+i*3,198+15*i,112,4,7,SHADE)
    flag(m)


def buoy(m,x,y,z):
    ring(m,x,y,z,34,20,WHITE,9)
    for j in range(4):
        a=pi*.5*j
        for k in range(-4,4):
            m.poly([(x+r*cos(a+t*.09),y+r*sin(a+t*.09),z+.2) for t,r in
                ((k,21),(k,33),(k+1,33),(k+1,21))],RED)


def aquarium(m):
    """Underwater workshop window. Depth separates the brick courses,
    coral, fish and the clear front sheet while the assembly rack moves."""
    B=m.block
    colors=('35d6c5','26c9c1','16beb9','15b6b7','0dadaf','059ea7',
            '038ca1','067d91','066881','055c75','084c69','093d58')
    # A dark tank shell closes the reveals at all camera angles.
    B(133,-28,511,252,-82,'063756',10,.7)
    for j,c in enumerate(colors):
        left=137-32*(j%2)
        for i in range(7):
            x=left+64*i
            if x>=508:break
            B(max(x,136),-25+23*j,min(x+64,509),-2+23*j,-77,c,6,.35)
    for x,s in ((140,1),(504,-1)):
        m.poly([(x,-24,9),(x+42*s,245,9),(x+38*s,249,-81),(x,-26,-81)],'045e7a')
        for j in range(4):
            a=x+46*s
            u=a+20*j*s
            z=-26-6*j
            h=13+9*((j+1)%3)
            l,r=sorted((u,u+21*s))
            B(l,243-h,r,250,z,'0b5367',22,.9)
            for d in (5.5,15.5):peg(m,l+d,241-h,z-5,2.9,'106475',n=9)
        # Fan-shaped kelp elements confined to the sides of the window.
        for i in range(2):
            u=x+s*(67+30*i)
            y=211+i*9;z=-39+13*i
            m.post(u,y-8,y+16,z,5.5,'126f68')
            for j in (-1,0,1):
                bezier(m,(u,y-1),(u+j*16,y-25),(u+j*14+4*s,y-45+j*9),z,3.3,'119174',tip=1.8,N=7)
                boss(m,u+j*14+4*s,y-45+j*9,z+.8,1.8,1.8,'119174')
    def fish(x,y,s,z,c):
        def part(outline,t,color):
            panel(m,[(x+s*u,y+v,z+t) for u,v in outline],color,4.1)
        part([(-7,0),(-16,-5),(-16,5)],0,c)
        part([(-5,-3),(-5,-9),(4,-4)],.1,c)
        part([(-11,0),(-4,-5),(4,-5),(10,-2),(12,1),(4,5),(-4,5)],1,c)
        part([(-1,0),(-7,-1),(-6,3)],2,'e78a23')
        boss(m,x+s*6,y-1,z+2.2,1.65,1.65,WHITE)
        boss(m,x+s*6.25,y-1,z+2.63,.92,.92,NAVY)
    fish(202,92,1,-54,'f8af37')
    fish(438,134,-1,-48,'f4c857')
    for x,y,r in ((219,85,2.7),(224,72,4.1),(220,58,2.1),(420,122,3.1),(416,108,2.1)):
        ring(m,x,y,-40,r,.74*r,'79ded3',1.2,18)
    m.poly([(139,-24,9),(505,-24,9),(462,246,9),(181,246,9)],'74dacf',13)


def jetski(m):
    """Harbour, twin round portholes, winches, dock rail and life rings."""
    b,d,p=m.block,buttons(m),m.poly
    foundation(m,2)
    aquarium(m)
    for side in range(2):
        x=140 if not side else 504
        s=1 if not side else -1
        panel(m,[(x-9,-15,22),(x+9,-15,22),(x+9+s*42,247,22),(x-9+s*42,247,22)],NAVY,26)
        for j in range(13):
            a=x+s*j*3.2
            y=-6+19.3*j
            panel(m,[(a-9,y,23),(a+9,y,23),(a+9+s*3.2,y+18.95,23),(a-9+s*3.2,y+18.95,23)],BLUE,3)
            d(a+1.6*s,y+9.5,26,5.8,5.8,BLUE)
    b(166,244,474,264,35,NAVY,18)
    ledge(m,166,242,37,16,19.25,GREEN)
    for j in range(11):
        x=200+24*j
        b(x-12,235,x+12,245,4,GREEN,30,.84)
        m.post(x,231,235,-6,7.35,GREEN)
    lamp(m,323,6,122,40)
    for x,y,r,n in ((71,79,65,22),(570,62,58,19)):
        ring(m,x,y,23,r+2,r-5,NAVY,23,64)
        ring(m,x,y,23,r-11,r-15,ALU,16,64)
        d(x,y,10,r-2,r-2,GLASS)
        if x==71:
            # Live spinning part preview sits inside this monitor.
            ring(m,x,y,18,r-10,r-14,NAVY,9,56)
            d(x,y,12,r-14,r-14,'082b2f')
            monitor(m,x,y,101,101,12.3,True)
        ring(m,x,y,34,r,r-13,RED,17,56)
        for j in range(n):
            a=2*pi*j/n
            d(x+(r-7)*cos(a),y+(r-7)*sin(a),36.4,4.9,4.9,RED)
    for x,y in ((593,50),(540,60),(558,90),(568,34),(567,65),(591,81)):
        d(x,y,17,12,8,STEEL)
        d(x,y,18,10,6,SHADE)
    # Straight railing modules with paired horizontal plates, four
    # collared bars and two exposed studs at the ends of each segment.
    from roomSpace import Space
    wall=Space(m)
    for s in (-1,1):
        for j in range(5):
            rail=wall.at(320+s*(192+j*64),0,35)
            rail.block(-32,200,32,206,8,RED,16,.74)
            rail.block(-32,242,32,248,8,RED,16,.74)
            for x in (-24,-8,8,24):
                rail.post(x,206,242,0,3.28,RED)
                rail.post(x,237,242,0,4.7,RED)
            for x in (-24,24):rail.stud(x,197.12,0,4.8,RED)
    for x in (-55,696):
        b(x-41,54,x+41,150,22,WHITE,19)
        b(x-35,59,x+35,144,24,NAVY,3)
        buoy(m,x,101,38)
        for a in (-1,1):
            q=x+15*a
            m.post(q,175,246,59,14,GOLD)
            m.post(q,168,175,59,14,BLACK)
            m.post(q,162,168,59,7,STEEL)
            m.post(q,157,162,59,4,BLACK)
            m.post(q,218,224,60,14.5,BLACK)
            axle(m,q-7,157,q+7,157,59,2.2,STEEL)
    # Substantial pedestal, with the native turning wheel centred at (68,230).
    for x,y,w in ((-23,283,74),(25,260,49),(46,222,58)):
        b(x,y,x+w,325,126,BLUE,41)
        b(x,y,x+w,y+8,127,GOLD,26)
    b(-17,312,104,325,129,BLUE,28)
    for x,y,n in ((-22,277,2),(22,254,1),(44,222,3)):
        ledge(m,x,y,136,n,18,BLUE)
    for y in (284,300):
        b(45,y,104,y+16,128.2,BLUE,12,.52)
    b(22,308,59,316,131,GOLD,15)
    b(507,225,616,305,102,BLUE,40)
    b(504,250,621,263,105,GOLD,35)
    b(505,291,618,308,108,GOLD,36)
    # Round cap on a broad drum. All concentric profiles return to
    # the same 3D axis, including the stud and brim.
    cap=wall.at(518,224,106)
    cap.post(0,-2,5,0,41,NAVY)
    cap.post(0,-7,-2,0,42,GREEN)
    cap.post(0,-14,-7,0,40,GREEN,28)
    cap.post(0,-17,-14,0,28,GREEN,11)
    cap.post(0,-25,-17,0,10,GREEN)
    # Wheel shaft seats into the console behind the turning hub.
    ring(m,68,230,174,10,3,GOLD,51)
    helm(m)


def radio(m,x,y,z,c):
    m.block(x,y,x+43,y+27,z,c,18)
    m.block(x+3,y+4,x+40,y+24,z+2,BLACK,2)
    m.block(x+6,y+6,x+37,y+11,z+4,'87e9a7',2,.4,1)
    for j in range(4):boss(m,x+9+j*8,y+18,z+5,2.6,2.6,ALU)
    axle(m,x+37,y+2,x+21,y-20,z,1.2,SHADE)
    boss(m,x+21,y-20,z+1,2.2,2.2,BLACK)


def copter(m):
    """Police helicopter bay with line-up board, locker doors and radios."""
    b,d,p=m.block,buttons(m),m.poly
    foundation(m,3)
    for x in (180,461):
        for j in range(13):
            y=-13+j*20
            b(x,y,x+34,y+20,35,RED,35,.76)
        for y in (27,218):
            b(x-3,y,x+37,y+7,38,WINE,38,.62)
            b(x-4,y-7,x+38,y,40,RED,40,.68)
        b(x+4,231,x+30,246,37,WINE,37,.62)
    b(210,-12,475,242,9,'bdc4df',9)
    d(345,96,10,116,121,WHITE)
    for j in range(16):
        y=-3+13*j
        b(249,y,460,y+13,11.45,'f6f7f7',1.44,.29)
    b(225,4,248,201,12,'dde6f5',4,.45)
    for j in range(15):
        y=10+13*j
        b(249,y-.5,449,y+.5,13,BLACK,3.1,.2)
        # The original police chart runs from 9 feet down to 2 feet
        # in half-foot increments. Each numeral follows its own tick.
        numeral(m,229,y-3.7,13,7.4,9-(j+1)//2,NAVY)
        numeral(m,237,y-3.7,13,7.4,6 if j%2 else 0,NAVY)
        for a in (234,242,243.8):
            b(a,y-4,a+.8,y-2,13.2,NAVY,1.4,.13)
        b(246,y-.54,248,y+.54,13.2,STEEL,1.5,.13)
    lamp(m,346,4,116,31)
    b(195,229,487,243,32,BLACK,17)
    b(190,241,489,259,38,SHADE,16)
    ledge(m,215,232,40,14,17.5,WHITE,25)
    for x in (196,479):
        for y in range(35,220,20):d(x,y,38.5,5.3,5.3,RED)
    # Hanging monitor and surveillance camera at the upper left.
    m.post(65,-10,91,34,7,BLACK)
    b(46,25,85,64,46,WHITE,28)
    b(48,45,86,68,49,STEEL,16)
    b(32,83,129,158,64,RED,36)
    b(41,96,119,151,67,BLUE,4)
    b(43,99,110,131,69,SHADE,3)
    monitor(m,76.5,115,66,31,69.5)
    ledge(m,32,75.4,64,5,19,RED)
    for x in (37,124):
        for y in (90,152):d(x,y,65,2,2,WINE)
    b(45,136,77,146,71,NAVY,6,.48)
    for j in range(3):d(51+10*j,141,73,3,3,(GREEN,GOLD,RED)[j])
    axle(m,146,-3,146,47,24,2.4,ALU)
    for q in (130,144):
        d(q,52+(q-130)*.35,49,8,8,STEEL)
        d(q,52+(q-130)*.35,50,5,5,BLACK)
    axle(m,126,50,157,61,31,11,BLACK)
    # Paint dispenser and sockets.
    b(534,31,615,137,25,WHITE,25)
    ledge(m,534,24.6,29,5,16,WHITE)
    b(534,137,615,142,27,NAVY,26)
    for j in range(6):b(545+10*j,36,549+10*j,43,26,STEEL,3,.3)
    b(539,47,615,65,31,ALU,12)
    b(556,67,610,133,32,STEEL,10)
    for y in (81,99,117):
        for x in (570,590):well(m,x,y,38,9,SHADE)
    b(504,188,634,206,46,SHADE,32)
    radio(m,556,168,59,TEAL)
    # Yellow sticker album on the dark police desk.
    for x in (546,602):b(x,244,x+19,315,100,BLACK,12)
    b(549,223,626,299,107,NAVY,36)
    for y in (263,279):
        b(550,y,626,y+15,109,TEAL,6)
        b(578,y+2,601,y+6,112,ALU,5,.61)
    b(548,243,628,256,112,WHITE,38)
    b(578,209,626,256,118,GOLD,10)
    for j in range(3):
        for i in range(2):peg(m,589+22*i,216+j*15,122,6,GOLD,ry=4)
    # Sergeant's desk and seat.
    m.post(150,193,244,29,4.2,WHITE)
    m.post(150,237,245,29,11,WHITE)
    b(47,221,117,269,55,BLACK,27)
    b(48,211,117,225,58,WHITE,26)
    radio(m,62,186,66,RED)
    b(41,236,51,270,85,RED,12)
    b(45,260,95,273,92,RED,17)
    for x in (66,83):m.stud(x,257,84,5,RED)
    m.post(69,269,290,76,10,BLACK)
    b(28,366,111,404,218,BLACK,34)
    b(53,351,86,383,224,'884027',18)
    b(561,403,583,431,249,SHADE,29)
    balance(m)
    for x in (-54,694):
        b(x-42,55,x+42,248,33,NAVY,28)
        for j in range(2):
            a=x-40+j*40
            b(a,58,a+39,240,37,BLUE,5)
            for k in range(4):b(a+6,71+k*6,a+33,74+k*6,39,NAVY,2,.3)
            b(a+5,108,a+33,119,39,WHITE,3)
            b(a+28,143,a+34,165,42,ALU,5)
            d(a+31,172,41,3,3,BLACK)
        for j,c in enumerate((RED,BLUE)):
            u=x-19+j*38
            m.post(u,49,55,41,11,BLACK)
            m.post(u,39,49,41,9,c,rt=7,mat=1)


def bezier(m,a,b,c,z,r,col,tip=None,N=12):
    """A bend with tangent-smooth normals. The handle and hose move as one part."""
    def vertex(j,k):
        t=j/N; h=1-t
        x,y=(h*h*A+2*t*h*B+t*t*C for A,B,C in zip(a,b,c))
        u,v=(h*(B-A)+t*(C-B) for A,B,C in zip(a,b,c))
        l=max(.001,hypot(u,v))
        f=k*pi/10
        nx=-v*cos(f)/l;ny=u*cos(f)/l;s=sin(f)
        radius=r if tip is None else r*h+tip*t
        scale=exp(radius*s/680)
        return (320+(x-320+nx*radius)*scale,196+(y-196+ny*radius)*scale,z+radius*s),(nx,-ny,-s)
    for j in (0,N):
        m.poly([vertex(j,k)[0] for k in range(20)],col)
    for j in range(N):
        for k in range(20):
            pts,n=zip(*(vertex(i,t) for i,t in ((j,k),(j,k+1),(j+1,k+1),(j+1,k))))
            m.poly(pts,col,0,n)


def switch_base(m,x,y,z,r,c):
    m.post(x,y,y+10,z,r,c)
    m.post(x,y-4,y,z,r*.73,c)
    boss(m,x,y-4,z+r, r*.71,.22*r,c)
    boss(m,x,y-4,z+r+.2,r*.36,.13*r,BLACK)


def pump(m):
    # Two quarter-round end bricks over a 2x4 plinth. Curved returns are
    # lofted between each rail rather than painted across a flat panel.
    b,d=m.block,buttons(m)
    b(23,282,116,293,156,BLUE,54)
    b(73,271,133,282,110,BLUE,18)
    m.poly([(116,282,156),(133,270,110),(133,282,110),(116,293,156)],BLUE)
    for s,col in ((18,WHITE),(11,RED),(6,WHITE),(0,WHITE)):
        z=151-s*2; y=284-s*.54
        b(23+s,y-18,116+s,y,z,col,14,.1)
        b(41+s,y-36,98+s,y-18,z,col,14,.1)
        for i in (-1,1):
            center=(41 if i<0 else 98)+s
            curve=[]
            for j in range(17):
                a=j*pi/32
                curve.append((center+i*18*cos(a),y-18-18*sin(a),z))
            m.poly([(center,y-18,z)]+curve,col)
            for j in range(16):
                a1,a2=curve[j:j+2]
                b1,b2=((x+6.2,u-3.25,z-12.5) for x,u,z in (a1,a2))
                normals=[(i*cos(f*pi/32),sin(f*pi/32),0) for f in (j,j+1,j+1,j)]
                m.poly((a1,a2,b2,b1),col,0,normals)
    m.poly([(41,248,151.2),(98,248,151.2),(121,235,103),(64,235,103)],WHITE)
    for x in (56,79,102):
        peg(m,x,241,141,6.6,WHITE)
        peg(m,x+10,235,122,6,WHITE)
    # Static grommets below the moving nozzle.
    m.post(84,235,244,147,8.7,SHADE)
    m.post(91,235,241,144,3.6,ALU)
    m.key=67
    bezier(m,(84,238),(75,205),(81,186),157,5.1,BLACK)
    bezier(m,(93,237),(84,205),(93,188),157,2.2,BLACK)
    bezier(m,(97,147),(110,119),(129,111),157,5.2,STEEL,1.3)
    axle(m,81,189,95,149,158,5.6,WINE)
    axle(m,91,188,105,149,158,3.4,ALU)
    axle(m,78,182,83,166,158,3.6,RED)
    for x,y,r in ((89,185,4),(97,151,8)):
        axle(m,x-12,y-4,x+12,y+4,166,r,RED)
        d(x+12,y+4,167,r*.54,r,WINE)
    m.key=0

    # Control lever, including the little collar around its axle.
    m.post(589,310,325,172,22,CREAM)
    d(589,309,195,22,5,WHITE)
    for x in (576,599):peg(m,x,306.5,196,5.6,CREAM)
    for x in (578,596):b(x-3,277,x+5,312,191,CREAM,13)
    axle(m,568,281,610,281,195,4.6,CREAM)
    m.key=69
    axle(m,589,280,606,201,199,5.6,GOLD)
    d(606,201,201,5.5,5.7,GOLD)
    axle(m,589,279,593,257,200,8,BLACK)
    axle(m,587,276,591,264,208,2.5,RED)
    d(589,281,210,6.8,6.7,GOLD)
    d(589,281,211,3,3,WINE)
    m.key=0


def flag(m):
    m.key=66
    axle(m,82,266,79,184,171,4,STEEL)
    for y in (192,226):
        axle(m,70,y,83,y,176,4,ALU)
        m.disc(82,y,177,3.7,4,STEEL)
    # Screen-printed white and black checks on a 2x2 waving pennant.
    def vertex(i,j,z):
        return (22+8.72*i+.35*j,188.5+8.97*j+.10*i,z+4*sin(i*1.15))
    m.poly([(21,187,171),(68,187,171),(70,235,171),(23,235,171)],WHITE)
    for i in range(5):
        for j in range(5):
            m.poly([vertex(ii,jj,176) for ii,jj in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))],
                   BLACK if (i+j)%2==0 else WHITE)
    m.key=0
    switch_base(m,582,322,156,10,ALU)
    m.key=68
    axle(m,582,322,582,265,170,3.2,ALU)
    ring(m,582,266,181,19,13,WHITE,8)
    m.disc(582,266,183,13.3,13.3,BLUE)
    ring(m,582,266,184,13.3,10,BLUE,4)
    m.key=0


def helm(m):
    m.key=66
    ring(m,68,230,182,40,32,'893919',7)
    for j in range(8):
        u=cos(j*pi/4);v=sin(j*pi/4)
        axle(m,68+6*u,230+6*v,68+33*u,230+33*v,177,1.85,'893919')
        axle(m,68+39*u,230+39*v,68+53*u,230+53*v,177,2.35,'893919')
        boss(m,68+53*u,230+53*v,178,2.35,2.35,'893919')
    boss(m,68,230,180,10,10,'893919')
    ring(m,68,230,182,6,3,'893919',4)
    boss(m,68,230,183,2.8,2.8,ALU)
    m.key=0
    switch_base(m,604,364,219,11,GOLD)
    m.key=68
    # A thin swept paddle with a round grip and a broad, slightly convex blade.
    color='94451f'
    axle(m,604,363,606,307,233,3.9,color)
    rows=[(246,1),(247,7),(250,11),(256,14),(265,14),(298,10),(316,6),(320,3.8)]
    def point(k,j):
        y,r=rows[k];a=j*pi/14
        return (606+(320-y)*.061+r*cos(a),y,233+5*sin(a)),(cos(a),0,-sin(a))
    for j in range(14):
        for k in range(len(rows)-1):
            q,n=zip(*(point(i,t) for i,t in ((k,j),(k+1,j),(k+1,j+1),(k,j+1))))
            m.poly(q,color,0,n)
    m.key=0


def balance(m):
    # Scales of justice. Fixed pedestal and axle; pans move with the beam.
    m.post(68,345,375,247,19,'893919',rt=17)
    m.post(68,320,345,247,11,'893919')
    m.post(68,314,324,247,10,GOLD)
    m.post(68,284,314,247,2.7,GOLD)
    m.key=67
    axle(m,68,285,66,269,257,2,GOLD)
    axle(m,24,297,101,270,255,1.45,GOLD)
    boss(m,68,282,260,5,5,GOLD)
    boss(m,66,270,261,4,4,BLACK)
    for x,y in ((27,296),(102,270)):
        for i in (-1,0,1):axle(m,x,y,x+17*i,y+31,256,.72,GOLD,8)
        boss(m,x,y,257,2.6,2.6,GOLD)
        m.post(x,y+32,y+39,261,12,GOLD,rt=19)
        boss(m,x,y+32,282,19,6,GOLD)
        boss(m,x,y+32,283,15,4.3,'df8c09')
    m.key=70
    axle(m,571,408,581,327,258,4.7,SHADE)
    ring(m,581,329,269,22,20,WHITE,5)
    boss(m,581,329,270,20.2,20.2,RED)
    m.block(560.7,324,601.3,334,271,WHITE,1,.2)
    m.key=0
