"""Service bay in the fixed Garage.SI camera, in disc pixel coordinates."""
from math import cos, sin, pi, sqrt, log1p, expm1

from garageBuggy import buggy, calendar_car


def motor_bay(stage):
    """Recessed workshop seen through the glass build door in GARAGE7."""
    # The rails belong to the distant shutter. Nothing runs across the
    # foreground glass or through the car as the camera travels sideways.
    stage.block(465,76,737,324,-184,'1c2e42',8)
    for x in (465,712):
        stage.block(x,96,x+9,318,-1,'192941',184)
    for j, color in enumerate(('35495e','2d4155','263748','2b3d51','314963')):
        y=85+33*j
        stage.block(470,y,714,y+32.7,-178,color,6,.8)
        stage.block(470,y+29,714,y+33,-174,'95abbf',4,.6)
        stage.block(470,y+28.6,714,y+29.7,-173.5,'dcebf3',2,.3)
    for x in (512,685):
        stage.block(x,80,x+6,268,-170,'182737',14,.5)
        stage.block(x+1,81,x+3,268,-169,'6a8395',3,.3)
    # The lamp and its pool of light are fixed to the rear lintel.
    # A radial falloff on the reflector keeps the glow behind the flag.
    from policeDoor import lens
    def rim(radius):
        return [(641+radius*cos(j*pi/24),151+radius*sin(j*pi/24),-176) for j in range(48)]
    last=rim(31)
    for j in range(1,19):
        inner=rim(31-1.65*j)
        glow=(j/18)**2.2
        tint=bytes(round(c+(255-c)*glow) for c in (45,65,85)).hex()
        for i in range(48):
            stage.poly([last[i-1],last[i],inner[i],inner[i-1]],tint)
        last=inner
    lens(stage,641,151,-169,5.5,8,'c3dded')
    lens(stage,641,151,-168,4.6,1.6,'f9ffff',1)

    # The viewing ramp, shadows and wheel centres share the same pitch.
    scale,pitch=1.085,.165
    mount=stage.at(572,248,-69,-.39)
    floor=scale*34*.40625
    def slab_y(z,offset=0):
        return mount.y+(floor+offset+(z-mount.z)*sin(pitch))/cos(pitch)
    stage.poly([(x,slab_y(z),z) for x,z in
                ((470,-184),(718,-184),(718,0),(470,0))],'687e97')
    stage.poly([(470,slab_y(0),0),(718,slab_y(0),0),(718,310,0),(470,310,0)],'687e97')
    for j,(rx,rz,color) in enumerate(((35,49,'596f85'),(31,45,'485e76'),(27,41,'374a60'))):
        patch=[]
        for a in range(48):
            x,_,z=mount.pos(rx*cos(a*pi/24),0,rz*sin(a*pi/24))
            patch.append((x,slab_y(z,-.14*(j+1)),z))
        stage.poly(patch,color)
    buggy(mount,scale,pitch=pitch)


def build(m):
    box, face, post, disc, line, stud = m.block, m.poly, m.post, m.disc, m.line, m.stud
    cream, white, silver, steel = 'f1dcb0', 'fffdf0', 'b5c3ce', '59687b'
    black, tire, blue, navy = '151c26', '16191f', '084aca', '042270'
    red, scarlet, darkred, gold = 'dd1419', 'f71c17', '8b0f18', 'ffbc08'

    def quad(a,b,c,d,col,mat=0):
        face([a,b,c,d],col,mat=mat)

    def floor(y):
        # Screen-space interpolation is linear in reciprocal camera depth.
        # Use the exact floor plane so medallion facets stay above the tiles.
        return 680.*log1p(expm1(270./680.)*(y-315.)/165.)

    # Wall behind the bench, return at the floor and tiled forecourt.
    from buildKit import courses,ledge,axle,boss,ring,panel
    # The bonded rows are aligned with the blue door head and threshold.
    courses(m,-224,864,-23.6,130,cream)
    courses(m,-224,500,130,302.8,cream)
    courses(m,607,864,130,302.8,cream)
    courses(m,-224,864,302.8,315,cream)
    for x,y in [(105,63),(84,82.2),(438,101.4),(631,197.4),(611,216.6)]:
        box(x,y,x+21,y+8,1.7,'d2bd9d',2,.64)
    quad((-224,315,0),(864,315,0),(864,480,270),(-224,480,270),'666972',3)
    for x in range(-224,864,64):box(x,307,x+64,315,4,'48505a',depth=4)

    # Octan inlay. Lay the two lobes and the white separator directly in
    # the floor plane, with the same screen-space tangencies as the original.
    def inlay(points,col,offset):
        face([(x,y,floor(y)+offset) for x,y in points],col)

    def oval(rx,ry,color,dz):
        pts = [(330+rx*cos(i*pi/56),438+ry*sin(i*pi/56)) for i in range(112)]
        for a,b in zip(pts,pts[1:]+pts[:1]):
            inlay([(330,438),a,b],color,dz)

    oval(195,60,'e8ebec',.36)
    oval(191,58,black,.71)
    oval(186,55,'f7f5eb',1.06)
    # Each strip is bounded by the measured S curve and its outer arc.
    green=[(395,238,238),(398,218,261),(402,210,267),(410,181,292),
           (418,166,303),(426,156,309),(434,150,313),(442,149,318),
           (450,151,326),(458,157,336),(466,166,351),(474,180,372),
           (478,190,385),(487,223,412),(491,270,391),(493,330,330)]
    crimson=[(383,330,330),(386,270,393),(390,279,421),(398,312,455),
             (406,328,477),(414,338,491),(422,345,501),(430,350,507),
             (438,358,508),(446,369,505),(454,389,493),(458,400,486),
             (462,419,468),(464,445,445)]
    for arc,color in ((green,'07843a'),(crimson,scarlet)):
        for d,tint,z in ((4,black,1.41),(0,color,1.76)):
            for (y,l,r),(v,a,b) in zip(arc,arc[1:]):
                if l!=r or d:inlay([(l-d,y),(r+d,y),(a-d,v)],tint,z)
                if a!=b or d:inlay([(a-d,v),(r+d,y),(b+d,v)],tint,z)

    from roomSpace import Space
    from foyerKit import island_map
    stage=Space(m)
    # The ground rises toward the back wall. Project each row from this
    # same plane so studs and support feet keep their floor contact.
    import math
    scale=math.exp(-270/680)
    tilt=(284*scale-119)/(680*(1-scale))
    def ground(z):return 315+tilt*z
    c=1/math.hypot(1,tilt)
    for j in range(9):
        z=29*(j+.5)*c
        y=ground(z)
        for i in range(-16,16):
            x=320+(i+.5)*29
            u,v,_=stage.proj(x,y,z)
            if not -128<u<770 or v>489:continue
            if 8<u<631 or v<339:continue
            if v>=343 and (-80<u<8 or 631<u<713):
                if any(abs(v-(368+29*k))<10 for k in range(5)):continue
            # On the extensions, leave room for the hazard stripes.
            stage.post(x,y-4.9,y+3.5,z,8.2,'666972')
    motor_bay(stage)
    # Studded fascia, jambs, lift rails and a recessed door sill.
    for x in (478,609):
        for j in range(10):
            y=121+19.2*j
            stage.block(x,y,x+10,y+19.2,8,blue,8,.55)
        stage.block(x-2,293,x+12,315,13,navy,13,.75)
    ledge(m,477,115.4,16,8,18,blue)
    stage.block(476,122.6,621,126.4,16,navy,16,.65)
    stage.block(490,305,606,315,22,steel,22,.76)
    for i in range(7):stage.block(493+16*i,306,507+16*i,312,22.7,silver,1,.4)
    # The complete shutter, latch, glass and overhead sign share the native mask.
    m.key=15
    for l,t,r,b in ((488,123,499,305),(597,123,608,305),(499,123,597,137),(499,292,597,305)):
        stage.block(l,t,r,b,13,blue,15,1.1)
    stage.poly([(x,y,5) for x,y in ((498,136),(598,136),(598,293),(498,293))],'82c5ea',13)
    # Inset latch on the right stile, clear of the front fender.
    stage.block(590,209,604,228,18,navy,7,.6)
    stage.block(589,211,601,225,22,blue,6,.6)
    stage.block(589,212,592,224,22.5,'3076dd',2,.4)
    # Concentric steel bezel around the original silver-on-dark car.
    from policeDoor import lens
    lens(m,556,78,5,30,5,steel)
    lens(m,556,78,6.2,27.8,1.5,'262f3a')
    lens(m,556,78,7.2,26.5,1.2,'e9f4f7')
    lens(m,556,78,8.2,25.3,1.2,'061711')
    buggy(stage.at(547,93.2,28,-.31),.332,white=True,pitch=.61)
    m.key=0
    box(17,12,95,103,5,white,depth=5)
    box(20,16,92,56,5.6,'8fcde9',1,.3)
    calendar_car(m)
    for i in range(8):line(21+i*10,60,21+i*10,99,6,.58,steel)
    for i in range(5):line(21,60+i*9.75,91,60+i*9.75,6,.58,steel)
    for i in (0,2,3):disc(26+i*10,64.5+i*9.75,6.3,2,2,red)
    for x in (30,80):
        box(x-2,10,x+2,17,8,steel,depth=3)
        disc(x,13,8.5,1,1,silver)

    # Pegboard and two rows of snap clips with the classic black tool set.
    def rod(x,y,u,v,z,r,c=steel):
        axle(m,x,y,u,v,z,r,c,12)
        for a,b in ((x,y),(u,v)):boss(m,a,b,z+r,r,r,c)
    for y,xs in ((146,(48,65,83)),(186,(49,67,95))):
        box(41,y-3,94,y+3,5,gold,depth=5)
        for x in xs:
            box(x-5,y-3.6,x+5,y+3.6,8,'df8b00',depth=3)
            for dx in (-4,4):box(x+dx-1.4,y-4,x+dx+1.4,y+4,14,gold,depth=6)
    for x in (48,65,83):
        rod(x,132,x,158,10,1.5)
        rod(x,149,x,158,11,2.7,black)
    line(48,123,48,134,10,2.8,silver)
    box(46,123,50,127,11,steel,depth=2)
    rod(59,126,71,126,11,2.8)
    box(63,127,67,134,11,steel,depth=3)
    disc(83,130,11,7.4,7.4,steel)
    disc(83,130,11.3,4.5,4.5,black)
    disc(83,129,11.6,3.6,3.6,silver)
    # Hand drill, open-end wrench and oil can.
    rod(50,175,50,191,10,3.8,black)
    rod(16,167,45,174,9,1.4,silver)
    rod(30,171,50,176,11,5.6)
    rod(36,171,41,172,12,1.3,silver)
    rod(67,173,67,198,11,2.6)
    for s in (-1,1):
        rod(67,174,67+s*5.4,171,11,1.85)
        rod(67+s*5.4,171,67+s*4.7,165,11,1.85)
    # Frustum, rolled base and thumb plunger on the moulded oil can.
    post(100,181,195,17,8,steel,rt=4)
    post(100,194,196.7,17,8.6,steel)
    post(100,179,182,17,4.4,steel)
    post(100,176,180,17,1.6,silver)
    post(100,174,176.7,17,4,steel)
    for x,y,u,v in [(95,193,88,191),(88,191,88,180),(88,180,97,180),
                    (103,181,110,180),(110,180,117,176),(117,176,122,176),(122,176,124,178)]:
        rod(x,y,u,v,19,1.22)

    # A rack on the left return carries three spare rims above the tyres.
    # The drawer cabinet and the drum on the opposite wall repeat the
    # green/red Octan livery from the floor, without extending any mask.
    green='07843a'
    for x in (-89,654):
        box(x-5,10,x+84,31,9,steel,8)
        box(x-3,11,x+82,27,14,blue,7)
        box(x,15,x+78,24,17,'ffe8ba',3,1,1)
        box(x+5,31,x+76,34,12,navy,4)
        for j,col in enumerate([red,white,green]):
            box(x+27*j,42,x+27*j+27,52,6,col,6)
    ledge(m,-95,58.6,21,5,18,blue)
    for x in (-85,-16):
        for y in range(66,310,24):box(x-5,y,x+5,min(y+24,311),13,blue,13)
        box(x-7,293,x+7,316,26,navy,17)
        post(x,60,65,10,3.9,blue)
    for j,rim in enumerate((white,silver,gold)):
        y=129+59*j
        # Offset backs, tread bands and stepped wheel centre.
        ring(m,-50,y-24,28,24,15,tire,19,56,6)
        ring(m,-50,y-24,30,15,11,rim,6,48)
        for k in range(20):
            a=pi*k/10
            axle(m,-50+21*cos(a),y-24+21*sin(a),-50+24*cos(a),y-24+24*sin(a),27.8,1.75,black,7)
        for r,c,z in [(11.4,steel,31),(8.6,rim,32),(5,black,33),(2.3,silver,34)]:
            disc(-50,y-24,z,r,r,c)
        for k in range(6):
            a=pi*k/3
            disc(-50+11*cos(a),y-24+11*sin(a),32.5,1.94,1.94,black)
        box(-94,y,-6,y+7,43,gold,32)
        for x in (-85,-16):disc(x,y+3.5,44,1.9,1.9,steel)
    # A compact wheeled tool chest, studs hidden by its worktop. Its
    # left wheel has a clear path beside the original blue locker.
    for x in (659,719):
        post(x,300,322,28,4,steel)
        disc(x,325,36,9,9,tire,6)
        disc(x,325,37,5,5,silver)
        disc(x,325,38,2,2,steel)
    box(646,210,732,313,50,darkred,44,2)
    box(647,210,731,307,53,red,5,1.2)
    for j in range(4):
        y=220+21*j
        box(651,y,727,y+20,56,scarlet,6)
        box(668,y+3,710,y+9,60,steel,5)
        box(669,y+3,709,y+6,62,silver,3,.6)
    box(643,204,735,214,55,black,48)
    box(644,204,734,209,56,silver,6)
    # Open bottle rack with smooth minifigure-scale 1x1 cylinders.
    box(650,81,728,168,8,steel,8)
    for x in (649,725):box(x,79,x+5,170,30,silver,22)
    ledge(m,644,72.6,35,5,16,white)
    for j,y in enumerate((119,161)):
        for k in range(3):
            x=665+k*24
            c=(blue,gold,green,red,blue,black)[k+j*3]
            post(x,y-24,y,19,9,c)
            post(x,y-28,y-24,19,9,c,rt=5)
            post(x,y-32,y-28,19,5.6,white)
            post(x,y-16,y-7,19,9.09,white)
            post(x,y-13,y-10,19,9.22,c)
        box(646,y,733,y+6,35,white,30)
    # Oil drum with rolled edges, nesting bands and filler cap.
    post(774,258,356,65,36,green)
    post(774,293,329,65,36.2,white)
    post(774,258,293,65,36.2,red)
    for y in (257,285,326,352):post(774,y,y+5,65,38,steel)
    disc(774,257,104,37,3.6,silver)
    post(758,249,257,108,7,black)
    disc(758,249,116,7,1.3,steel)
    # Stripe inlays are part of the floor plane, beyond the wheel ramps.
    for x,s in ((-22,-1),(653,1)):
        for j in range(5):
            y=362+29*j
            u=x+s*10*j
            inlay([(u,y),(u+43*s,y),(u+64*s,y+12),(u+16*s,y+12)],gold,.45)

    # Three spare wheels with matte tread, deep hubs and axial holes.
    for cx in (105,59,13):
        z=23+(105-cx)*.015
        ring(m,cx,297,z,22.4,13.2,tire,18,52,6)
        ring(m,cx,297,z+.7,13.2,10.5,silver,5,40)
        boss(m,cx,297,z,11,11,steel)
        for j in range(5):
            a=pi*j*.4
            boss(m,cx+8*cos(a),297+8*sin(a),z+1.4,1.4,1.4,black)
        for j in range(16):
            a=2*pi*j/16
            axle(m,cx+20*cos(a),297+20*sin(a),cx+22*cos(a),297+22*sin(a),z-1,1.55,tire,7)
        ring(m,cx,297,z+2,6.4,3.8,silver,3)
        boss(m,cx,297,z+.5,3.85,3.85,black)

    # Original island panel and indicator positions are kept unobstructed.
    box(180,101,414,234,8,'71461c',depth=8)
    box(184,105,410,230,10,'352925',depth=2)
    island_map(m,188,109,404,224,10.5)
    disc(322,190,14,8,8,'22222d')
    disc(322,190,15,6,6,'871616')
    m.key=395
    disc(322,190,16,6,6,'ff3122',1)
    m.key=0
    for x in (183,411):
        for y in (104,231):disc(x,y,10.7,1.5,1.5,gold)

    # Fire-red service gantry and white sloping end bricks.
    for x in (130,428):
        for j in range(12):
            y=55+j*19.2
            box(x,y,x+33,y+19.2,33,red,depth=33,r=.67)
        box(x-3,61,x+36,68,37,darkred,depth=38,r=.67)
        box(x-3,55,x+36,62,39,red,depth=39,r=.67)
        box(x-3,254,x+36,269,39,darkred,depth=39,r=.67)
    ledge(m,176,21.6,47,15,16,red)
    box(174,28,420,56,47,red,depth=27,r=1.6)
    for left,right,inner in ((129,175,157),(419,463,437)):
        end=[(left,48),(inner,28),(right,28),(right,56),(left,56)] if left==129 else [
             (left,28),(inner,28),(right,48),(right,56),(left,56)]
        panel(m,[(x,y,47.4) for x,y in end],white,27)
        box(left,54,right,56,47.1,white,depth=23,r=.5)
    for x in (218,301,389):
        boss(m,x,42,51,5.8,5.8,red)
        ring(m,x,42,53,5.8,3.2,red,6,28)
        box(x-10,56,x+10,62,37,black,depth=13)
        post(x,61,65,36,5,'b17909')
        post(x,64,78,36,8.4,gold,rt=4.4,mat=1)
        disc(x,78,45,8.4,2.1,'ffcf31',mat=1)
        disc(x,78.2,45.4,5.6,1.52,'fff5c0',mat=1)
    for s in (-1,1):
        a,b=303+s*7,303+s*24
        from panelKit import bell
        bell(m,a,39,54,(s,0),17,7.6,blue,navy,'09183c')
    box(294,29,312,49,63,blue,19,.85)
    post(303,26,29,54,5.4,blue)
    bell(m,303,39,62,(0,-1),11,7.4,blue,navy,'09183c')

    # Paired wheel ramps. Each sloped top spans its two courses without
    # studs. The exposed flat red plate carries the upright arrow post.
    for right in (False,True):
        def xs(l,r):
            return (630-r,630-l) if right else (l,r)
        slide=10 if right else 0
        sections=[]
        for l,r,foot,surface,top in ((36,95,419,386,386),(61,113,385,354,321),
                                     (90,138,353,326,297),(131,164,321,297,273)):
            x1,x2=xs(l,r)
            # The shorter rear right foot meets the skirting, with the
            # sloped tread still aligned to the original ramp.
            y=max(317,foot-slide)
            z=floor(y)+.5
            sections.append((x1,x2,z,(y,y-6,y-11,surface-slide,top-slide)))
        for j,(a,b) in enumerate(zip(sections,sections[1:])):
            l,r,z,ys=a
            u,v,d,vs=b
            quad((l,ys[4],z),(r,ys[4],z),(v,vs[4],d),(u,vs[4],d),scarlet if not j else red)
            for k,c in enumerate((black,gold,blue,red)):
                for x,t in ((l,u),(r,v)):
                    if j==0 and k==3:
                        face([(x,ys[3],z),(t,vs[3],d),(t,vs[4],d)],c)
                    else:
                        quad((x,ys[k],z),(x,ys[k+1],z),(t,vs[k+1],d),(t,vs[k],d),c)
                if j==0 and k!=3:
                    quad((l,ys[k],z),(r,ys[k],z),(r,ys[k+1],z),(l,ys[k+1],z),c)
        px,py=(522,243) if right else (100,246)
        z=floor(365-slide)
        for x in ((505,539) if right else (87,112)):
            stud(x,302-slide,z+5,6,red)
        post(px,300-slide,316-slide,z,12,'498bba')
        post(px,py+12,302-slide,z,4.5,white)

    # Workbench and the low wheeled creeper below the work surface.
    for x in (210,250,377,405):
        stage.post(x,286.5,ground(34)-5,34,6.2,black)
        stage.post(x,ground(34)-5,ground(34)+3,34,8.5,navy)
    for x,y in ((362,328),(423,323)):
        disc(x,y,35,9,9,tire,mat=6)
        disc(x,y,36,3,3,steel)
    box(357,316,430,323,41,darkred,depth=14)
    box(361,291,371,321,36,red,depth=9)
    box(411,320,415,342,45,red,depth=3)
    box(427,320,431,335,42,red,depth=3)
    box(253,295,331,340,42,'8d421e',depth=32)
    box(251,293,333,305,44,'642b18',depth=30)
    for x in (256,279,305,325):
        box(x,309,x+2,338,44,'6e331c',depth=2,r=.6)
    box(285,301,299,307,46,steel,depth=3)
    box(289,303,295,310,47,silver,depth=2)
    # The counter is a plank assembly in one horizontal plane. The front edge
    # passes under the radio and aligns with both pairs of supporting legs.
    for j in range(8):
        stage.block(135+43*j,273.5,178+43*j,281.7,90,white,84,.61)
    stage.block(135,281.7,479,286.5,80,navy,75,.55)
    # Counter accessories, retaining the live radio and Info controls.
    box(134,226,184,277,43,white,depth=11)
    stage.block(143,270,198,273.5,55,blue,37,.58)
    # Red Bakelite radio.  The original 17/19 sprites supply just the
    # centre and state; every visible piece is a keyed mesh on the counter.
    m.key=17
    box(344,217,457,283,77,darkred,depth=25,r=3)
    box(349,219,456,282,79,red,depth=6,r=2)
    # Speaker grille, brass lattice and stepped chrome valve rails.
    box(357,225,399,265,82,'853410',depth=4)
    box(359,227,397,263,83,'441e16',depth=2)
    for k in range(10):
        line(361+k*3.7,228,361+k*3.7,262,84,1.52,'cd8327')
        line(360,229+k*3.5,396,229+k*3.5,84.2,.75,'ffca69')
    for j in range(3):
        y=231+6*j
        x=369+6*j
        rod(x,y,x,282,86,1.53,darkred)
        rod(x,y,418-j,y,86,1.53,darkred)
        rod(x,y,x,282,88,1.02,silver)
        rod(x,y,418-j,y,88,1.02,silver)
        rod(445,y,454,y,88,1.02,silver)
    # Moulded dial with an amber bezel, two raised triangular rockers.
    for r,col,z in [(12,darkred,81),(10.6,'a65309',82),(9.5,gold,83),
                    (7.7,'ffce51',84),(6.4,'431f13',85),(5,'74431a',86)]:
        disc(431,237,z,r*.94,r*1.18,col)
    for j in range(12):
        a=pi*j/6
        disc(431+7.6*cos(a),237+9.6*sin(a),87,.63,.8,white)
    line(431,237,428,232,88,1.1,'fff1be')
    for x,s in [(405,-1),(437,1)]:
        for z,d,c in [(81,2,darkred),(83,1,'d48804'),(85,0,gold)]:
            face([(x-12,270-5*s+d,z),(x+12,270-5*s+d,z),(x,270+6*s+d,z)],c)
    m.key=0
    stage.post(295,254,273.5,72.75,6.88,white)
    disc(292,261,85,7.7,2.1,white)
    disc(292,261,85.4,5.8,1.5,'9e9384')
    rod(298,264,309,264,79,2,white)
    rod(309,264,309,277,79,2,white)
    rod(309,277,298,277,79,2,white)
    # Swivel chair in front of the desk with a studded seat.
    chair=stage.at(232,315,137,-.59)
    foot=ground(137)-315
    chair.post(0,foot-8,foot+5,0,16,black)
    chair.post(0,-28,foot-8,0,8.6,black)
    chair.block(-23,-35,23,-28,17,blue,34,.9)
    chair.block(-23,-69,23,-35,19,blue,6,1.23)
    for x in (-10,10):chair.stud(x,-38.6,-1,6,blue)

