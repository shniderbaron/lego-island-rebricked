"""The two views of the police station, in POLICE6 and ISLE1151 coordinates.

Controls live in a later pass. Only the poster prints and door graphics use
the presenter's plate. The three panes have a real opening onto the island.
"""
from math import cos, sin, pi, hypot

white, pearl, cool = 'fbfcff', 'e8ecf6', 'bbd1ec'
slate, stone, dark = '798699', '454f60', '131d2c'
blue, navy, denim = '073ecc', '072573', '14489b'
red, wine, gold, yellow = 'd5161a', '85141a', 'e9940a', 'ffcd08'
steel, wood = 'a8b7cb', 'a14d20'


def face(m, pts, z, color, mat=0):
    m.poly([(x,y,z) for x,y in pts],color,mat)


def tube(m,x,y,u,v,z,r,c):
    """Moulded rail or leg. Sharp cap edges, continuous longitudinal normals."""
    h=hypot(u-x,v-y)
    dx,dy=(y-v)/h,(u-x)/h
    def n(a):return (dx*cos(a),-dy*cos(a),-sin(a))
    def cross(s,t,a):
        return s+dx*r*cos(a),t+dy*r*cos(a),z+r*sin(a)
    for j in range(16):
        a,b=j*pi/16,(j+1)*pi/16
        m.poly([cross(x,y,a),cross(u,v,a),cross(u,v,b),cross(x,y,b)],c,0,[n(a),n(a),n(b),n(b)])


def emblem(m,x,y,w,h,z,ballast=0):
    """Shield and five-point star in perspective on a sign or on the floor."""
    def pt(a,b,d):
        return x+a*w,y+b*h,z+b*ballast+d
    edge=[(-.5,0),(-.19,.015),(0,-.05),(.19,.015),(.5,0)]
    # Fan from the middle to preserve the two concave shoulders.
    edge += [(.52*cos(i*pi/36),.46+.53*sin(i*pi/36)) for i in range(37)]
    for k,(s,c) in enumerate(((1.04,white),(.968,dark),(.868,white))):
        ring=[pt(a*s,.5+(b-.5)*s,k) for a,b in edge]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            m.poly([pt(0,.5,k),a,b],c)
    m.poly([pt(a,b,3) for a,b in ((-.441,.197),(.441,.197),(.46,.426),(-.46,.426))],dark)
    for i in range(10):
        def point(j):
            r=.332 if j%2==0 else .131
            return pt(r*sin(j*pi/5),.371-r*cos(j*pi/5),4)
        m.poly([pt(0,.371,4),point(i),point(i+1)],yellow)


def ceiling(m):
    for x in (131,507):
        m.disc(x,25,115,18,8,navy)
        m.disc(x,26,116,15,6,blue)
        m.disc(x,27,117,12,4.7,'a5eaff',1)


def bulletin(m,x,y,w,h,z,rows):
    m.block(x-3,y-2,x+w+3,y+h+3,z-4,wood,10,1.6)
    m.block(x,y,x+w,y+h,z,gold,7,1.6)
    m.block(x+9,y+10,x+w-9,y+h-11,z+.7,steel,2,.6)
    for i in range(14,int(h)-12,14):
        for j in range(15,int(w)-12,14):
            m.disc(x+j,y+i,z+1.1,4,4,slate)
            m.disc(x+j+.7,y+i-.7,z+1.5,3.5,3.5,cool)
    for l,t,r,b in rows:
        m.block(l-1,t-1,r+1,b+1,z+5,white,3,.5)
        face(m,[(l,t),(r,t),(r,b),(l,b)],z+5.1,white,2)


def rail(m,a,b,y,v,h,back,front,z0,z1,x,cy,r):
    from math import log1p,expm1
    from railKit import fence
    def level(u):return z0+680*log1p(expm1((z1-z0)/680)*(u-back)/(front-back))
    def path(t):
        u=y+(v-y)*t
        return a+(b-a)*t,u-6,u+h+7
    fence(m,path,level,red)
    _,bottom,foot=path((x-a)/(b-a))
    z=round(level(foot))
    arrow_post(m,x,cy,bottom,r,z)


def arrow_post(m,x,y,bottom,r,z):
    m.post(x,y+1,bottom-11,z,6,white)
    m.block(x-6,y-6,x+6,y+6,z+17-.31*r,slate,12,1)
    m.post(x,bottom-24,bottom-19,z,10,slate)
    m.post(x,bottom-20,bottom,z,15,denim)
    m.post(x,bottom-5,bottom+1,z,16,navy)


def cabinet(m,x,y,z):
    # White recycling bin with a red pair of roof slopes.
    m.block(x-32,y-59,x+32,y,z,pearl,40,2)
    m.block(x-32,y-62,x+32,y-57,z+1,gold)
    face(m,[(x-32,y-62),(x-17,y-78),(x+9,y-78),(x+32,y-62)],z+3,red)
    face(m,[(x+8,y-78),(x+18,y-78),(x+32,y-62),(x+5,y-62)],z+4,wine)
    m.block(x-13,y-62,x+13,y-58,z+6,dark)


def lockers(m,x,y,z):
    # Two lockers on a single shared brick plinth. Repeated vents are recessed grilles.
    m.block(x-4,y-12,x+104,y,z,navy,30)
    m.block(x,y-196,x+100,y-12,z,slate,20,2)
    for j in (0,50):
        a=x+j
        m.block(a+1,y-195,a+49,y-13,z+5,cool,5)
        m.block(a+6,y-183,a+44,y-167,z+7,denim)
        for r in (0,1,2):
            m.block(a+10,y-46+7*r,a+40,y-44+7*r,z+7,stone)
        m.disc(a+40,y-107,z+8,5,5,slate)
        m.disc(a+40,y-107,z+8.5,3.5,3.5,dark)
        m.block(a+36,y-99,a+44,y-82,z+9,steel)
        emblem(m,a+25,y-155,21,25,z+10)


def counter(m,left,right,top,color,trim):
    # Front lower edge sits on the surveyed pavement at y=364. The narrow
    # gold course and overhanging worktop are full depth moulded plates.
    from math import log1p,expm1
    z=4+680*log1p(expm1(104/680)*(364-325)/165)
    B=m.block
    B(left+8,353,right-8,364,z,red,24,1)
    B(left+16,top+14,right-16,354,z-3,color,21,1.5,4)
    # Socketed end piers and an alternating course along the work surface.
    for x in (left+17,right-17):
        B(x-4,top+14,x+4,354,z-1,trim,24,1)
        m.stud(x,348,z-2,4,red)
    B(left+3,top+9,right-3,top+19,49,gold,40,1)
    B(left,top,right,top+12,53,trim,45,1.5)


def radio(m):
    B,D=m.block,m.disc
    counter(m,379,548,279,cool,dark)
    m.key=16
    B(445,225,533,275,39,dark,18,4)
    B(450,220,528,233,39.5,dark,12,3)
    B(453,224,527,275,41,stone,7,2)
    B(458,227,523,262,45,gold,8,2)
    B(462,230,519,258,47,'ff8523',6,2)
    for i in range(8):B(466,232+i*3,516,233.4+i*3,48,'ffbc46',2,.4)
    B(449,260,532,279,50,gold,7,2)
    B(481,266,512,273,52,dark)
    for x in range(483,512,4):m.line(x,268,x,272,54,1,yellow,1)
    for x in (467,522):
        D(x,270,57,6.6,6.6,stone)
        D(x,269.4,58,5,5,dark)
        m.line(x,269,x+1,265,60,1,white)


    m.key=0

def doughnuts(m):
    # Patrol desk. Smooth tower of the hot drinks machine behind the tray.
    B,P,C=m.block,m.poly,m.post
    counter(m,59,224,267,blue,blue)
    B(157,244,206,267,48,slate,35,1.6)
    B(157,254,206,265,50,dark,8)
    C(181,180,247,27,22,steel)
    C(181,180,195,28,22,slate,15)
    C(181,173,180,28,10,red)
    C(181,170,174,28,5,wine)
    B(165,193,198,248,50,slate)
    B(169,197,193,244,52,dark)
    C(180,195,211,57,7,steel,11)
    C(180,210,217,57,4,slate)
    C(182,226,246,58,11,white,12)
    m.disc(182,226,71,11,1.8,'6a3212')
    m.line(191,230,198,230,61,3,white)
    m.line(198,229,198,240,61,3,white)
    m.line(191,240,198,240,61,3,white)
    m.key=14
    # The hinged lid stands at the back of an open, folded carton.
    # Its sides terminate inside the front lip, leaving the pastries exposed.
    pink,berry,cream='f56377','b6304d','ffe4cf'
    B(95,219,155,264,29,pink,3,.6)
    B(98,222,152,253,29.5,'ff9c9c',1,.4)
    B(94,263,156,267,52,berry,24,.6)
    B(96,262,154,264,51,cream,22,.4)
    for u in (94,153):
        B(u,253,u+3,266,52,pink,24,.55)
    for x,y,c in [(106,254,'df8f2b'),(125,253,'ffbe57'),(144,254,'c87830')]:
        def ring(i,j):
            a=i*pi/13
            b=j*pi/6
            r=6.1+3.25*cos(b)
            return (x+r*cos(a),y+r*sin(a)*.86,40+3.25*sin(b)),(cos(a)*cos(b),-sin(a)*cos(b),-sin(b))
        for i in range(26):
            for j in range(12):
                pts,n=zip(ring(i,j),ring(i+1,j),ring(i+1,j+1),ring(i,j+1))
                P(pts,c,0,n)
    B(94,257,156,267,53,berry,3,.55)
    B(94,256,156,259,53.6,pink,3,.4)
    B(118,258,132,264,54,pink,1.4,.4)
    m.key=0

def police(m):
    B,P,D=m.block,m.poly,m.disc
    # Walls, soffit and the tower door. The room bends away at the outer piers.
    B(-230,-20,870,491,-50,pearl,2)
    for a,b,top,btm,top2,btm2,c in [(-224,180,31,407,76,330,pearl),
                  (180,486,76,330,65,326,white),(486,864,65,326,124,383,cool)]:
        face(m,[(a,top),(b,top2),(b,btm2),(a,btm)],0,c,4)
        face(m,[(a,top-52),(b,top2-52),(b,top2),(a,top)],10,'9ab9e5',4)
        m.line(a,top,b,top2,12,2,stone)
        m.line(a,145,b,145,13,5,gold)
        m.line(a,btm-5,b,btm2-5,13,11,wine)
    m.pavement([(-224,407),(180,329),(486,325),(864,381),(864,490),(-224,490)],stone,325,490,4,108)
    for i in range(8):
        face(m,[(473-i*9,391+i*11),(555+i*8,397+i*11),(560+i*8,404+i*11),(469-i*9,398+i*11)],111,slate)
    emblem(m,302,376,175,62,119,15)
    ceiling(m)
    lockers(m,-99,359,92)
    lockers(m,662,347,95)
    bulletin(m,41,96,124,137,12,[(91,110,115,150),(133,110,155,149),(69,152,94,192),(135,152,154,189)])
    bulletin(m,213,113,103,107,26,[(282,123,304,161),(233,148,254,184),(262,174,283,211)])
    B(331,110,408,332,37,dark,16,2)
    B(341,115,405,323,40,slate,6,1)
    # Door decal and crest. The large surround, grate and overdoor are separate pieces.
    face(m,[(342,132),(355,114),(396,114),(405,130),(405,287),(342,292)],41,'7a899d')
    face(m,[(343,157),(400,157),(381,196),(343,204)],42,'482f3a')
    face(m,[(349,155),(355,129),(400,129),(402,156)],42,white,2)
    face(m,[(341,230),(407,235),(407,256),(341,250)],43,white,2)
    B(339,231,350,248,49,dark)
    for i in range(4):
        B(341,293+i*8,405,301+i*8,45,steel)
        for x in range(345,405,10):D(x,296+i*8,46,3.3,1.4,slate)
    B(349,75,398,107,48,steel)
    B(351,77,396,105,49,white)
    face(m,[(353,81),(391,81),(391,100),(353,100)],50,white,2)
    B(480,66,507,264,33,steel,12,2)
    B(505,113,537,329,18,cool)
    emblem(m,518,151,19,46,20)
    B(409,111,475,134,61,dark)
    D(420,123,66,10,10,wine)
    D(420,123,67,7,7,red,1)
    tube(m,439,123,483,123,65,10,steel)
    D(483,123,76,4,10,slate)
    m.post(84,243,266,29,10,blue)
    m.stud(84,239,29,7,gold)
    cabinet(m,251,324,82)
    radio(m)
    doughnuts(m)
    rail(m,-131,126,393,382,79,325,490,4,108,55,281,21)
    rail(m,524,768,380,386,80,325,490,4,108,595,279,21)
    m.block(439,177,453,191,21,slate,22,1)


def coatstand(m):
    # Round base and arms of the pegged coat rack.
    m.post(300,306,312,94,16,wood)
    m.post(300,304,307,94,9,wood)
    tube(m,300,305,292,143,96,4,wood)
    m.disc(292,143,100,4,4,wood)
    for x,y,u,v in [(295,242,269,218),(294,201,323,162),(295,180,323,163),(295,228,277,195)]:
        tube(m,x,y,u,v,95,2.4,wood)
    # White patrol baton, blue helmet and the black peaked cap.
    tube(m,257,230,278,209,112,6,white)
    m.disc(284,205,123,14,16,navy)
    m.disc(282,201,124,12,12,blue)
    m.disc(281,199,125,10,10,dark)
    m.line(280,193,276,196,126,1.8,steel)
    tube(m,316,167,327,154,112,10,dark)
    m.disc(326,156,124,9,8,dark)
    tube(m,310,164,329,178,125,3,dark)
    m.line(314,175,328,187,125,5,dark)
    m.line(324,152,330,157,126,2,slate)
    m.disc(318,164,127,2.5,3,gold)


def waiting(m):
    # Single-post swivel seats point toward each other. Smooth round
    # pedestal feet, flat backs and separate seat pans with underside braces.
    for x,s in [(390,1),(523,-1)]:
        m.post(x,303,310,93,12,dark)
        m.post(x,286,306,93,7,dark)
        m.post(x,282,291,93,9,stone)
        B=m.block
        a=x-11*s
        B(a-12,243,a+12,282,103,navy,8,2)
        B(a-10,244,a+11,281,107,blue,6,1.5)
        B(x-16,277,x+18,286,119,blue,8,1.3)
        B(x-14,284,x+15,288,117,navy,6,1)
        for j in (0,1):
            m.disc(a-5+10*j,250,108,3,3,denim)
    m.block(423,284,497,293,99,blue,14,1)
    for x in (423,473):
        m.block(x,289,x+24,312,111,navy,22,1)
        m.block(x+2,291,x+21,310,112,blue)
    m.block(425,282,496,291,115,blue)
    for x in (429,444,478,491):m.stud(x,280,115,4,blue)


def foyer(m):
    # The outside world is drawn first. Use individual beams and piers
    # rather than masking the plate to key out its magenta windows.
    P,B,L=m.poly,m.block,m.line
    def wall(pts,c=pearl,z=0,mat=4):face(m,pts,z,c,mat)
    wall([(-224,-24),(864,-24),(864,7),(595,60),(277,89),(-224,108)],cool,-16)
    # Recessed backing across the two wall joins and the angled threshold.
    wall([(203,50),(351,50),(354,311),(211,331)],cool,-12)
    wall([(595,41),(625,41),(625,303),(600,298)],cool,-12)
    wall([(128,328),(212,309),(220,346),(126,355)],stone,-12)
    wall([(-224,-41),(122,48),(135,339),(-224,422)],cool)
    wall([(122,49),(207,67),(208,130),(124,115)],'9ab9e5')
    wall([(207,55),(277,80),(284,311),(214,316)],pearl)
    wall([(277,67),(346,55),(354,306),(284,311)],white)
    wall([(342,50),(602,0),(598,54),(345,97)],cool)
    wall([(592,-9),(864,-27),(864,356),(611,297)],cool)
    # Crown courses angle into the white return, matched at each joint.
    for a,b,t,u,c in [(-224,122,2,49,'92afe3'),(122,277,48,91,'7f9fda'),
                       (277,598,91,32,cool),(598,864,32,-14,steel)]:
        wall([(a,t-37),(b,u-37),(b,u),(a,t)],c,22)
        L(a,t,b,u,24,2,slate)
    wall([(260,54),(279,49),(281,92),(263,86)],white,33,0)
    for a,t,b,u in [(-224,139,125,166),(208,176,265,181),(265,181,350,174),(604,151,864,129)]:
        L(a,t,b,u,27,5,gold)
    # Hinged exit and transom. The geometry ends at the aperture.
    for pts in [[(121,113),(206,128),(207,142),(124,131)],
                [(190,139),(206,132),(215,319),(197,317)],
                [(127,317),(198,304),(214,314),(131,331)]]:
        wall(pts,dark,17,0)
    L(122,115,130,325,19,3,stone)
    L(204,128,213,316,20,3,stone)
    # Dark mullions shared by both windows and the clerestory above them.
    from windowKit import bar
    for pts in [[(346,96),(363,94),(371,303),(354,307)],
                [(357,94),(597,54),(597,72),(358,107)],
                [(357,161),(599,135),(599,147),(358,170)],
                [(361,224),(601,212),(602,225),(362,235)],
                [(457,86),(477,83),(487,298),(465,298)],
                [(590,57),(598,54),(609,296),(599,296)],
                [(351,290),(604,288),(610,300),(351,308)]]:
        upright=abs(pts[0][1]-pts[3][1])>100
        bar(m,[(x,y,24 if upright else 22) for x,y in pts],dark,26)
    L(347,96,355,305,28,7,steel)
    L(351,96,597,55,28,2,slate)
    # Recessed rails and shield prints between panes. No sampled pink pixels.
    for i in range(4):
        L(127,208+i*10,193,208+i*10,11,3,pearl)
    for i in range(5):
        for a,b in [(370,463),(485,597)]:
            L(a,248+i*8-.045*(a-370),b,248+i*8-.045*(b-370),11,3,pearl)
    for x,y in [(156,209),(415,245)]:
        emblem(m,x,y,16,29,17)
    m.pavement([(-224,411),(134,334),(213,316),(286,309),(355,305),
                (610,294),(864,350),(864,488),(-224,488)],stone,294,488,5,120)
    # The reverse face of the star on the entry mat, just inside the lens.
    emblem(m,545,410,433,147,125,15)
    ceiling(m)
    # Finish the out-of-frame bays. The exposed left portion of the poster
    # board carries the one small disc print visible in this direction.
    bulletin(m,-95,64,151,146,59,[(16,128,43,175)])
    for x,y in [(-82,90),(-41,99),(-13,80),(-64,150),(-18,154)]:
        B(x,y,x+28,y+44,67,white)
        B(x+3,y+4,x+25,y+13,69,steel)
        for j in range(5):L(x+4,y+19+4*j,x+24,y+19+4*j,70,1.4,slate)
        m.disc(x+14,y+3,70,2.3,2.3,red)
    lockers(m,645,315,108)
    cabinet(m,37,338,121)
    coatstand(m)
    waiting(m)
    rail(m,-100,116,376,335,70,294,488,5,120,92,231,22)
    rail(m,554,770,296,282,60,294,488,5,120,570,213,18)
