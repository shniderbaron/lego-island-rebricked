"""Score display and the opened history book in the original fixed lenses.

The score cube is a live scene actor. HistoryBook places its own score
panels and letter tiles over the pages, at 27 pixel line spacing.
"""
from math import sin, cos, pi, log1p, expm1
from buildKit import buttons, boss, panel, axle

blue, navy, sky = '0741c7', '071e78', '145be6'
red, wine, gold, yellow = 'dd131d', '890e17', 'e9a107', 'ffce11'
green, leaf = '087727', '078338'
black, steel, silver = '142034', '657386', 'adbdcc'
white, ivory, pale = 'fffefa', 'fdf2d8', 'd8e1f1'


def face(m, pts, z, c, mat=0):
    m.poly([(x,y,z) for x,y in pts],c,mat)


def arrow(m,x,y,bottom,dim):
    B,C,D=m.block,m.post,buttons(m)
    B(x-25,bottom-12,x+25,bottom,253,wine,14,1)
    B(x-25,bottom-14,x+25,bottom-6,255,red,12,1)
    C(x,bottom-72,bottom-12,252,6.3,red)
    C(x,bottom-21,bottom-13,252,10,red)
    B(x-23,bottom-75,x+23,bottom-67,262,red,14,1)
    C(x,y+3,bottom-84,253,6.3,white)
    C(x,bottom-90,bottom-73,254,14,yellow)
    C(x,bottom-94,bottom-90,254,10,gold)
    if dim:
        # These are part of the view behind the open book. HistoryBook has
        # no individual arrow controls, unlike the room underneath.
        D(x,y,263,18,18,steel)
        D(x,y,264,17,17,silver)
        s=1 if x>320 else -1
        B(x-7,y-3,x+7,y+3,266,wine)
        face(m,[(x+s*12,y),(x+s*3,y-9),(x+s*3,y+9)],267,wine)


def awards(m,x,y):
    # Small sports displays in the new side bays. Keep all the center wall
    # available for the game's own animated score cube and Infomaniac.
    B,C,D=m.block,m.post,buttons(m)
    B(x-53,y-151,x+53,y+18,43,navy,19,2)
    B(x-49,y-147,x+49,y+11,44,blue)
    B(x-44,y-142,x+44,y,45,pale,6,1.2)
    for i in range(8):
        for j in range(2):
            B(x-44+11*i,y-142+11*j,x-33+11*i,y-131+11*j,49,
              black if (i+j)%2 else white,2,.25)
    B(x-55,y-157,x+55,y-147,55,blue,30,.9)
    for j in range(7):m.stud(x-45+j*15,y-159.7,46,4.5,blue)
    for step in (-1,1):
        t=x+step*48
        for j in range(7):
            B(t-4.5,y-147+j*20.7,t+4.5,y-147+(j+1)*20.7,53,blue,13,.4)
    B(x-52,y-2,x+52,y+10,80,gold,31,1.8)
    for t in (-42,42):
        m.stud(x+t,y-4.4,74,4,gold)
        B(x+t-8,y+10,x+t+8,y+18,69,blue,32,.8)
    B(x-35,y-15,x+35,y-2,79,black,27)
    B(x-23,y-12,x+23,y-5,80,gold)
    # A gold cup on stacked round plates, with two clip handles.
    C(x,y-21,y-15,71,20,yellow)
    C(x,y-29,y-21,71,17,gold,8)
    C(x,y-52,y-29,71,7,yellow)
    C(x,y-56,y-49,71,11,gold)
    for s in (-1,1):
        last=None
        for j in range(17):
            a=j*pi/16
            p=(x+s*(14+20*sin(a)),y-72-16*cos(a))
            if last:axle(m,*last,*p,78,2.5,gold,8)
            last=p
    C(x,y-90,y-54,74,9,yellow,23)
    C(x,y-95,y-89,74,25,gold)
    C(x,y-97,y-94,74,25,yellow)
    D(x,y-97,100,21,2.8,gold)
    D(x,y-146,65,13,4,navy)
    D(x,y-146,66,10,3,'b3eeff',1)


def shelf(m,opened):
    B,D=m.block,buttons(m)
    # Red cupboard with a radiused arch, back panel and illuminated lip.
    B(61,51,184,217,49,red,22,2)
    for x in (61,166):
        for j in range(8):
            B(x,56+20*j,x+18,76+20*j,63,red,21,.8)
    for j in range(6):
        B(61+20.5*j,46,61+20.5*(j+1),56,62,red,20,.7)
        m.stud(71+20.5*j,42.5,55,5.8,red)
    B(74,71,166,197,50,wine,8,1)
    B(77,72,164,195,51,pale)
    for j in range(30):
        a,b=pi*j/30,pi*(j+1)/30
        face(m,[(120,76),(120+45*cos(a),76-18*sin(a)),
                (120+45*cos(b),76-18*sin(b))],51,pale)
        m.line(120+45*cos(a),76-18*sin(a),120+45*cos(b),76-18*sin(b),53,2,wine)
    B(77,168,165,195,54,white)
    B(77,167,165,170,55,steel)
    B(111,171,135,190,60,silver)
    B(113,176,133,188,62,gold)
    B(114,175,132,181,63,red)
    for x in (117,128):m.stud(x,173,66,3,red)
    if not opened:
        shelf_book(m)
    # Display recess and the three individually animated cartons.
    B(31,216,220,352,46,gold,21,2)
    B(34,218,217,350,47,yellow,11,1)
    B(42,225,212,341,48,'a9750d')
    B(35,326,220,350,67,red,21,1)
    B(35,326,220,332,68,wine)
    for x in (35,218):B(x-4,219,x+4,329,70,gold)
    B(30,210,222,222,74,yellow,31,.85)
    for j in range(10):m.stud(39.6+19.2*j,206.55,64,5.73,yellow)
    # Palette indices in the original LegoBox mask run from top to bottom.
    for i,(l,t,r,b) in enumerate(((45,229,188,262),(62,262,205,295),(50,295,206,328))):
        m.key=0 if opened else 7+i
        carton(m,l,t,r,b,(99,96,101)[i],i)
    if not opened:
        for i in range(3):
            m.key=390+i
            miniature(m,i)
    m.key=0


def shelf_book(m):
    """Native HistBook_Flc uses the blue four-stud book, then two green pages."""
    B=m.block
    m.key=6
    m.anchors[6]=(125,135,16,33)
    B(109,103,124,168,87,steel,31,1)
    B(122,103,139,168,84,navy,28,1)
    B(122,104,137,167,85,sky,3,.85)
    for j in range(4):
        y=111+15.7*j
        boss(m,134,y,89,4.9,5.6,blue)
        boss(m,134,y,90,4.3,5,sky)
        B(111,y+4,122,y+5,87.5,'485873',1,.18)
    m.key=393
    m.anchors[393]=(107,135,34,33)
    for x in (73,107):
        B(x,103,x+34,168,83,blue,9,1)
        B(x+1.45,104,x+32.55,167,85,ivory,4,.6)
        B(x+2.4,104.7,x+31.6,166.3,86,white,2,.35)
        B(x+3.8,108,x+30.2,163,87,green,2,.45)
        for row in range(10):
            for col in range(5):
                boss(m,x+6.7+5.14*col,111+5.41*row,88.1,1.54,1.54,leaf)
    m.post(107,104,167,85,1.2,steel)
    m.key=0


def buggy_print(m,x,y,z):
    """Three-quarter view of the open dune car on the resort boxes."""
    # Fine artwork is a shallow relief. Keep each ink plane separate, with
    # no solid wheel skirts or roll bars cutting through the carton face.
    def ink(h,c,*pts):
        face(m,[(x+a,y+b) for a,b in pts],z+h,c)
    def oval(a,b,h,rx,ry,c):
        ink(h,c,*[(a+rx*cos(j*pi/10),b+ry*sin(j*pi/10)) for j in range(20)])
    oval(.6,2.3,.1,16.6,2.1,'bd8a52')
    oval(12.1,-.4,.23,3.5,4,black)
    ink(.36,black,(-15,-4),(15,-3),(14,1),(-13,.2))
    # Open cockpit, raised seat, and a white tube frame seen over the seat.
    ink(.49,navy,(-8,-4),(-8,-9),(-5,-9),(-4,-4))
    ink(.62,pale,(-10,-6),(-10,-13.5),(-8,-13.5),(-8,-6))
    ink(.62,pale,(-1,-6),(-1,-13.5),(1,-13.5),(1,-6))
    ink(.75,white,(-10,-13.5),(-7,-15),(3,-15),(1,-13.5))
    ink(.88,white,(-10,-13.5),(1,-13.5),(1,-12),(-10,-12))
    ink(.88,silver,(1,-13.5),(3,-15),(3,-7),(1,-6))
    ink(1.01,black,(1,-5),(4,-10),(5,-9),(3,-4))
    ink(1.14,black,(2,-10),(3,-11),(7,-8),(6,-7))
    # Short rear fender, low sill, sloped hood, headlamps and front bumper.
    ink(1.27,wine,(-15,-6),(9,-5),(8,-1),(-15,-2))
    ink(1.4,red,(-16,-6),(-14,-8),(-7,-8),(-4,-5),(-16,-5))
    ink(1.4,red,(0,-5),(4,-8),(9,-6),(9,-3),(0,-3))
    ink(1.53,'ff4330',(4,-8),(11,-8.5),(16,-5.5),(9,-5))
    ink(1.66,red,(9,-5),(16,-5.5),(16,-2),(9,-1))
    for a in (10.6,14.7):oval(a,-3.8,1.79,1,1.1,yellow)
    ink(1.92,pale,(8,-2),(16.8,-2.8),(16.8,-1.1),(8,-.2))
    for a,b in ((-10,-.7),(5,.6)):
        oval(a+1.7,b-.4,2.05,4.7,4.8,black)
        oval(a,b,2.18,4.3,4.8,'263244')
        oval(a,b,2.31,2.4,2.7,white)
        oval(a,b,2.44,1,1.2,steel)


def carton(m,l,t,r,b,z,i):
    """Solid blue box with embossed wordmark and a miniature resort scene."""
    B=m.block
    if m.key:m.anchors[m.key]=((l+r)*.5,(t+b)*.5,(r-l)*.5,(b-t)*.5)
    B(l,t,r,b,z-2.2,navy,31,.85)
    B(l,t,r,t+31,z,blue,2.2,.75)
    B(l+1.1,t+.7,r-1.1,t+2,z+.44,sky,.44,.15)
    # Alternating end panels keep the offset stacks recognizable.
    x=l+3 if i==1 else (l+49 if i==0 else l+5)
    B(x,t+3,x+15,t+15,z+.7,red,.7,.22)
    B(x,t+16,x+39,t+17,z+.76,sky,.76,.22)
    glyph={'L':'44447','E':'74747','G':'74757','O':'75557','S':'74717',
           'Y':'55222','T':'72222','M':'57755'}
    def letters(word,u,v,size):
        for j,ch in enumerate(word):
            for row,code in enumerate(glyph[ch]):
                bits=int(code)
                for left,right in {1:((2,3),),2:((1,2),),4:((0,1),),5:((0,1),(2,3)),
                                   6:((0,2),),7:((0,3),)}[bits]:
                    a=u+(4*j+left)*size
                    b=u+(4*j+right)*size
                    face(m,[(a,v+row*size),(b,v+row*size),
                            (b,v+(row+1)*size),(a,v+(row+1)*size)],z+1.13,white)
    letters('LEGO',x+.82,t+7.1,.7)
    letters('SYSTEM',x+16,t+6.8,1.04)
    for j,c in enumerate((red,gold,yellow,leaf)):
        B(x+17,t+13+j*.58,x+40,t+13.47+j*.58,z+.69,c,.69,.09)
    def scene(u,w):
        B(u,t+3,u+w,t+29,z+.61,sky,.61,.2)
        for top,bottom,c in ((4,19,'76d6fb'),(19,28,'e8d199')):
            face(m,[(u+1,t+top),(u+w-1,t+top),(u+w-1,t+bottom),(u+1,t+bottom)],z+.8,c)
        face(m,[(u+6,t+8),(u+8,t+8),(u+11,t+20),(u+8,t+20)],z+.94,'98512e')
        for s in (-1,1):
            face(m,[(u+7,t+7),(u+7+3*s,t+5),(u+7+5.6*s,t+11),(u+7,t+9)],z+1.1,leaf)
        buggy_print(m,u+w*.57,t+21,z+1.14)
    scene(r-52,50)
    if i==0:scene(l+2,46)
    else:
        for j,c in enumerate((sky,navy,sky)):
            B(l+53+j*7,t+3,l+58+j*7,t+29,z+.5,c,.5,.16)


def miniature(m,variant):
    """Three builds occupy the same section of the green baseplate in turn.
    All their parts use one keyed transform per kit, including the plinth."""
    m.anchors[m.key]=(118,382,72,32)
    B=m.block
    x=118
    def ground(y):return 3+680*log1p(expm1(129/680)*(y-351)/139)
    width=(132,78,87)[variant]
    y0,y1=377,401
    c=(blue,red,blue)[variant]
    # Interlock with the studded plane. The underside clears the tile tops.
    for h in (5.5,8.7):
        pts=[(a,y-h,ground(y)) for a,y in ((x-width/2,y0),(x+width/2,y0),
                                              (x+width/2,y1),(x-width/2,y1))]
        if h==5.5:underside=pts
        else:
            m.poly(pts,c)
            for k in range(4):m.poly([pts[k-1],pts[k],underside[k],underside[k-1]],c)
    def unit(a,b,top,cornice):
        B(a,top,b,381,42,white,13,.58)
        B(a-1,top-2,b+1,top+1,43,cornice,16,.33)
        B(a,377.7,b,381,43,cornice,14,.44)
        for u in (a+2,b-2):
            B(u-1,top+1,u+1,377.7,43.7,pale,4,.3)
        for u in range(a+2,b,5):m.stud(u,top-3,39,1.58,cornice)
    def pane(a,b,top,bottom):
        B(a,top,b,bottom,43,blue,2,.31)
        B(a+1,top+1,b-1,bottom-1,43.5,'52a6de',1,.24)
        B((a+b)*.5-.44,top,(a+b)*.5+.44,bottom,44,white,1.5,.16)
    def mast(u,v):
        m.post(u,v,v+17,38,.69,white)
        B(u,v,u+7,v+3.6,39.2,yellow,1.8,.3)
    if variant==0:
        # Service station, pumps, observation booth and filling canopy.
        unit(59,88,357,red)
        for a in (62,70,78):
            pane(a,a+7,360,368)
            B(a,369,a+7,378,43,red,2,.4)
            B(a+1,374,a+6,375.3,43.7,white,1,.2)
        unit(88,114,367,blue)
        pane(91,111,369,377)
        unit(114,137,351,blue)
        pane(117,134,353,361)
        pane(117,127,363,378)
        B(114,361,137,363,44,red,3,.37)
        B(138,359,174,362,44,white,16,.47)
        B(138,359,174,360,44.5,red,1,.23)
        for u in (142,169):
            m.post(u,362,381,39,1.4,white)
            B(u-3,371,u+3,381,44,blue,7,.41)
            B(u-2,372,u+2,375,44.6,white,1,.22)
        for a in (62,78,94,120,162):mast(a,333 if a==120 else 342)
        # LegoBox1_Flc ends on the strip of pumps in front of the shop.
        # Bed the island on the keyed blue plate, under its own canopy.
        z=ground(397)
        B(112,385,155,388.3,z,white,4,.43)
        B(113,386,154,387,z+.31,red,.31,.1)
        B(113,367,138,370,z-.6,white,4,.38)
        B(113,367,138,368,z-.29,red,.31,.1)
        for a in (117,133):
            B(a-1.1,370,a+1.1,375,z-1.3,white,2,.21)
            B(a-2.5,375,a+2.5,385,z-.53,red,3,.26)
            B(a-2,375.5,a+2,379,z-.12,white,.41,.14)
            B(a-1.5,376,a+1.5,377.5,z+.21,navy,.33,.11)
        for a in (144,151):
            B(a-1.5,379,a+1.5,385,z-.4,blue,3,.24)
            B(a-1.5,378,a+1.5,379,z-.4,yellow,3,.24)
    else:
        cottage=variant==1
        roof=white if cottage else red
        a,b=(95,141) if cottage else (92,144)
        unit(a,b,359,roof)
        for u in (a+4,b-15):pane(u,u+11,362,375)
        B(112,362,124,381,43.5,blue,3,.44)
        B(113,363,123,380,44,gold,2,.44)
        boss(m,121,372,45,.9,.9,steel)
        for j in range(4):
            B(a-4+j*3,356-j*2.7,b+4-j*3,358.9-j*2.7,44-j*1.5,roof,18,.31)
        B(b-10,340,b-5,354,39,red if cottage else white,6,.38)
        B(b-11,340,b-4,343,40,roof,8,.26)
        B(109,381,127,384,46,white,7,.27)
        B(107,384,129,387,49,white,7,.27)
        for u in (a-7,b+7):
            m.post(u,372,381,39,1.1,leaf)
            for j in range(3):m.post(u,365+j*3,370+j*3,39,2.7+j*.86,green,rt=.77+j*.55)


def room(m,opened):
    B,P=m.block,m.poly
    m.key=0
    def ground(y):return 3+680*log1p(expm1(129/680)*(y-351)/139)
    # Wrap around the score display. Vertical blue beams frame each facet.
    B(-224,-32,864,498,-42,'afb9cb' if opened else pale)
    corners=[(-224,405),(17,369),(231,355),(424,351),(600,355),(864,404)]
    for j,((a,t),(b,u)) in enumerate(zip(corners,corners[1:])):
        c=(steel if opened else white) if j==1 else ('8494ac' if opened else pale)
        front,back=ground(t),ground(u)
        P([(a,-12,front),(b,-12,back),(b,u,back),(a,t,front)],c,4)
        panel(m,[(a,t-6,front+2),(b,u-6,back+2),(b,u,back+2),(a,t,front+2)],navy,2)
    # Chamfered tile supports across the skirting with studded landing strips.
    for x,y in corners[1:-1]:
        B(x-10,-15,x+10,y,23,navy,22,1)
        B(x-8,-17,x+7,y,24,blue)
        for v in range(7,y,19):
            boss(m,x,v,25,5.4,5.4,navy)
            boss(m,x,v-.7,26,4.8,4.8,blue)
    m.pavement(corners+[(864,490),(-224,490)],'353e4b' if opened else '545e71',351,490,3,132)
    for j in range(3):
        for k in range(36):
            x=-21+19*k
            y=426+j*8
            z=ground(y)
            m.post(x,y-3.34,y+.48,z,5.32,'48566b' if opened else '58667e')
    awards(m,-66,306)
    awards(m,686,300)
    shelf(m,opened)
    # Use the same inverse depth as pavement. Raise the plate along
    # world Y, so that the sides actually contact the tiles.
    foot=[(-18,381),(274,363),(334,395),(26,421)]
    def raised(x,y,h):
        z=ground(y)
        return x,y-h*(1+expm1(z/680)),z
    top=[raised(x,y,3) for x,y in foot]
    base=[raised(x,y,-.4) for x,y in foot]
    P(top,green)
    for i in range(4):P([top[i-1],top[i],base[i],base[i-1]],green)
    for j in range(8):
        t=(j+.5)/8
        for i in range(15):
            u=(i+.5)/15
            x=-18+44*t+(292+16*t)*u
            y=381+40*t-(18+8*t)*u
            x,y,z=raised(x,y,3)
            m.post(x,y-2.55,y+.12,z,5.7,leaf)
    arrow(m,25,308,462,opened)
    arrow(m,614,295,442,opened)


def scores(m):
    room(m,False)


def page(m,left):
    # A 20 by 30 baseplate with a low bevel around the exposed top rim.
    # Reuse the radial normal table for all the matching studs.
    m.block(left-2,114,left+192,399,345,green,6,1.2)
    m.block(left,116,left+190,397,346,'036528',4,.8)
    ring=[(cos(a*pi/6),sin(a*pi/6)) for a in range(12)]
    normals=[(.91*u,-.91*v,-.415) for u,v in ring]
    top=(0,0,-1)
    for j in range(30):
        for i in range(20):
            x,y=left+9.5*(i+.5),116+(281/30)*(j+.5)
            rim=[(x+2.93*u,y+2.93*v,346) for u,v in ring]
            cap=[(x+2.58*u+.0024*(x-320),y+2.58*v+.0024*(y-196),347.7) for u,v in ring]
            for a in range(12):
                m.poly([rim[a-1],rim[a],cap[a],cap[a-1]],green,0,
                       [normals[a-1],normals[a],top,top])
            m.poly(cap,'138a3d')


def binding(m):
    # Blue binding rails grip actual page ends, clear of the name and score plates.
    for left,right in [(107,330),(344,567)]:
        count=11
        pitch=(right-left)/count
        for j in range(count):
            x=left+pitch*j
            m.block(x,79,x+pitch,88,340,blue,24,.57)
            m.stud(x+pitch*.5,75.65,332,5.4,blue)
            m.block(x,418,x+pitch,428,340,blue,24,.55)
    from buildKit import boss
    for x in (110,565):
        for j in range(10):
            t=88+33*j
            m.block(x-6,t,x+6,t+33,340,blue,22,.53)
        for y in (96,408):
            boss(m,x,y,342,4.1,4.1,navy)
            boss(m,x,y-.45,344,3.7,3.7,blue)
    # Rolled brass hinge inside the free strip between the page studs.
    m.post(337,78,422,341,3.05,gold)
    for y in (78,411):
        m.post(337,y,y+9,341,6,gold)
        m.post(337,y+1,y+3.2,341,6.4,yellow)
    for y in (147,242,337):
        m.block(330,y,344,y+14,341,navy,11,.7)
        m.post(337,y,y+14,341,5.8,blue)
        m.post(337,y+1,y+3,341,6.1,sky)


def history(m):
    room(m,True)
    B=m.block
    B(102,84,575,430,303,navy,34,3)
    B(108,85,568,428,305,blue,21,1.8)
    B(300,90,378,437,307,'62533b',21,1.4)
    for a,b in [(121,336),(338,552)]:
        # Exposed page edges and shallow recessed panels. Native names begin
        # at (144,121) and (344,121); score panels extend to x=531, y=390.
        for j in range(5):
            B(a+j*2,85,b-j*2,419,313+j*4,ivory if j%2==0 else 'dbcfb6',5,.7)
        B(a+10,85,b-10,418,334,white,8,1.1)
    B(332,85,342,418,336,ivory,5,.8)
    B(336,86,338,417,337,steel,2,.4)
    binding(m)
    page(m,143)
    page(m,342)
