"""Tower observation gallery. The panes between the frames stay open to the island."""
from math import sin,cos,pi,log1p,hypot,exp
from roomSpace import Space
W='f3faff'; ice='c5dfed'; gray='8daec1'; blue='044ec7'; navy='082954'; red='d81923'; dark='263b53'; yellow='ffc928'
def ring(m,x,y,z,rx,ry,r,color,a0=0,a1=2*pi):
    for j in range(60):
        a=a0+(a1-a0)*j/60;b=a+(a1-a0)/60
        m.poly([(x+cos(t)*u,y+sin(t)*v,z) for t,u,v in [(a,rx,ry),(b,rx,ry),(b,rx-r,ry-r*ry/rx),(a,rx-r,ry-r*ry/rx)]],color)

def deck(m,k):
    B,D,P,L,C=m.block,m.disc,m.poly,m.line,m.post
    # Concentric rails and individual 1x1 round bricks, arc constructed from short links.
    bottom,top,drop,width,dx=[(425,341,50,143,42),(389,315,54,148,51),(206,138,83,206,47),(292,225,80,207,43)][k]
    def level(x):return min(300,drop*max(0,(abs(x-320)-(320-width))/width)**2)
    count=128
    def curved(y,h,z,c,ext):
        for j in range(count):
            x=j*1120/count-240;u=x+1120/count
            v=y+level(x);w=y+level(u)
            P([(x,v,z),(u,w,z),(u,w+h,z+ext),(x,v+h,z+ext)],c)
    # The outer edge of the tiled floor follows the balcony, rather than
    # an infinite slab that cuts across the glass outside the rail.
    def floor(y):return 680*log1p((y-bottom+15)*.00040)
    for j in range(count):
        x=j*1120/count-240;u=x+1120/count
        v=bottom+level(x)-15;w=bottom+level(u)-15
        if min(v,w)>485:continue
        P([(x,v,floor(v)),(u,w,floor(w)),(u,530,floor(530)),(x,530,floor(530))],dark,3)
    curved(bottom-16,10,82,navy,6)
    curved(bottom-7,24,80,W,92)
    curved(bottom+17,10,172,gray,0)
    for i in range(-13,14):
        x=320+i*dx
        if x<-245 or x>885:continue
        y=level(x)
        C(x,top+14+y,bottom+3+y,118,6.4,W)
        C(x,bottom-1+y,bottom+7+y,122,10,ice)
        # Hollow collars hidden inside the narrow upper course otherwise
        # poke through the visible curved tile at the edge of the frame.
        C(x,top+20+y,top+24+y,118,7,ice)
    curved(top,15,67,W,81)
    curved(top+15,8,148,ice,0)
    # The studs are actual hollow studs. Seat the bases in the rail
    # instead of projecting a second ellipse over a molded cylinder.
    from policeFixtures import _lathe
    mounts=[(30,609),(44,599),(109,535),(46,564)][k]
    for i in range(-9,10):
        x=320+i*dx
        if (k in (0,3) and abs(i)<2) or min(abs(x-v) for v in mounts)<34:continue
        y=level(x)+top
        if y>468:continue
        p=_Part(m,x,y+8,115)
        _lathe(p,0,0,0,[(11,0),(11,10.2),(10.5,11),(6.8,11),(6.15,10.3),(6.15,5.5)],W,n=24)
        p.post(0,-5.6,-5.2,0,6.03,gray)
    # Low studded margins on the same plane as the deck's floor.
    # Leave the roundel, lift turntable and cupboard swing clear.
    for row in range(10):
        fy=bottom+39+row*24
        if fy>475:break
        for j in range(-16,16):
            fx=320+(j+.5)*31
            if fy<bottom+35+level(fx) or abs(fx-320)>452:continue
            if k==0 and 108<fx<534:continue
            if k==2 and (((fx-312)/241)**2+((fy-355)/117)**2<1 or fx>535):continue
            if k==3 and ((fx-354)/181)**2+((fy-383)/99)**2<1:continue
            C(fx,fy-6.1,fy+1.9,floor(fy),8.7,'35485e')
    # Step the top of each open viewing bay under the real ceiling.
    if k in (0,1):
        h=(77,32)[k]
        P([(-260,-10,165),(900,-10,165),(900,h-6,17),(-260,h-6,17)],ice,5)
        for j in range(-8,8):
            x=320+j*62
            B(x,h-10,x+62,h-2,34,navy,18,.67)
            B(x,h-27,x+62,h-10,62,ice,38,.86)
            for u in (x+15.5,x+46.5):
                _lathe(_Part(m,u,h-18.5,62),0,0,0,[(7.2,0),(7.2,4),(6.7,4.76)],W,True,n=20)
    # panelKit owns the printed cap, its rim and the moving switch.
    for x,h,r in [[(30,247,26),(609,247,26)],[(44,218,33),(599,218,32)],
                  [(109,34,25),(535,34,25)],[(46,132,35),(564,136,24)]][k]:
        y=top+level(x)+4
        C(x,h,y-17,174,6.5,W)
        C(x,y-23,y,158,20,navy)
        C(x,y-27,y-20,158,18,blue)
        B(x-7,h-7,x+7,h+7,194-.31*r,gray,14,1)
    for y in [(77,218),(32,180),(67,),(130,210)][k]:
        B(-240,y-1.8,880,y+1.8,31,navy,9,.48)
        B(-240,y-1.46,880,y-.74,32,gray,1.2,.14)
    for x in [65,585] if k==0 else [55,572] if k==1 else [29,587] if k==2 else [206,491]:
        foot=top+level(x)
        B(x-2.4,-3,x+2.4,foot,36,navy,10,.6)
        B(x+.45,-3,x+1.45,foot,37,gray,1.5,.18)
        if k<2:L(x,(77,32)[k],x+(36 if x>320 else -36),-2,37,3.6,navy)
        # Small injection-moulded cross clips with a hollow pin head.
        for y in [(77,218),(32,180),(67,),(130,210)][k]:
            p=_Part(m,x,y,37)
            p.block(-4.8,-4.8,4.8,4.8,3.5,gray,6,.8)
            _lathe(p,0,0,3.5,[(3,0),(3,1.3),(2.7,1.6),(1.5,1.6),(1.5,.5)],navy,True,n=16)
        C(x,foot-23,foot+3,39,6.7,navy)
        C(x,foot-27,foot-23,39,7.5,gray)
    for x in (-195,-72,712,835):
        y=bottom+level(x)-8
        L(x,-1,x,y,39,5,navy)
        L(x-1,-1,x-1,y,40,1,ice)
        # Diagonal crown brace, continuous mullions and corner sockets.
        h=(77,32,67,130)[k]
        L(x,h,x+(39 if x<320 else -39),-3,41,4,navy)
        B(x-5.5,h-5,x+5.5,h+5,44,gray,5)
        D(x,h,45,3,3,navy)
        C(x,y-25,y+5,43,8,gray)
        C(x,y-27,y-23,43,9,W)

class _Part(Space):
    """Model in rigid coordinates about a pivot in the original camera."""
    def proj(self,x,y,z):
        d=1-z/680
        return (320+(self.x-320+x)/d,196+(self.y-196+y)/d,self.z-680*log1p(-z/680))


def _ball(s,x,y,z,r,h,d,color,steps=16):
    for i in range(steps+1):
        a=-pi/2+pi*i/steps
        row=[];normals=[]
        for j in range(steps*2):
            b=pi*j/steps
            u,v,w=cos(a)*sin(b),sin(a),cos(a)*cos(b)
            row.append((x+r*u,y+h*v,z+d*w))
            length=hypot(u/r,v/h,w/d)
            normals.append((u/r/length,-v/h/length,-w/d/length))
        if i:
            for j in range(len(row)):
                s.poly([last[j-1],last[j],row[j],row[j-1]],color,0,
                       [old[j-1],old[j],normals[j],normals[j-1]])
        old,last=normals,row


def _monkey(m):
    # The little brown monkey crawls head first from the left cubby.
    m.key=388
    s=_Part(m,221,395,220)
    brown,tan,black='783719','dc9651','25150c'
    _ball(s,0,3,-5,14,14,17,brown,10)
    _ball(s,0,-8,9,13,12.5,10,brown,12)
    s.post(0,-23,-19,9,5,brown)
    for side in (-1,1):
        _ball(s,side*12,-9,10,4.5,5,3,brown,7)
        _ball(s,side*4,-9,17.5,5.4,5.6,2.4,tan,7)
        _ball(s,side*4,-9,19.5,1.5,2.15,.9,black,6)
        s.disc(side*4-.3,-9.5,20.4,.43,.43,W)
        _ball(s,side*11,12,-12,6.4,8,6,brown,8)
        s.block(side*11-4,16,side*11+4,21,-4,yellow,12,1.6)
        _ball(s,side*16,1,3,5,6.5,6,brown,7)
        s.post(side*16,1,16,6,4.3,brown)
        _ball(s,side*16,15,11,4.5,4.5,7,brown,7)
        # Open clip hands, facing down so the gap reads against the floor.
        for j in range(17):
            a=.84*pi+1.32*pi*j/16
            ring=[]
            for k in range(10):
                b=k*pi/5
                r=4+1.65*cos(b)
                ring.append((side*16+r*cos(a),18+r*sin(a),19+2*sin(b)))
            if j:
                for k in range(10):s.poly([old[k-1],old[k],ring[k],ring[k-1]],yellow)
            else:s.poly(ring,yellow)
            old=ring
        s.poly(ring,yellow)
    _ball(s,0,-2,18,8,5.1,4.6,tan,9)
    for x in (-2,2):s.disc(x,-3,22.4,.85,.65,black)
    for i in range(-4,4):s.line(i,-.5-.094*i*i,i+1,-.5-.094*(i+1)**2,22.5,.7,black)
    # Rising stem and moulded curl behind the head.
    s.post(0,-20,3,-19,2.05,brown)
    for j in range(37):
        a=pi+1.73*pi*j/36
        ring=[(10+(10+2*cos(b))*cos(a),-19+(10+2*cos(b))*sin(a),-19+2*sin(b))
              for b in [k*pi/6 for k in range(12)]]
        if j:
            for k in range(12):s.poly([old[k-1],old[k],ring[k],ring[k-1]],brown)
        old=ring
    s.poly(ring,brown)
    m.key=0


def _globe(m):
    m.key=390
    s=_Part(m,433,390,198)
    # Deep blue water with an irregular, printed green island and gold roads
    # wrapped onto the sphere. Longitude zero faces the original camera.
    def surface(a,b,r):
        return r*cos(b)*sin(a),r*sin(b),r*cos(b)*cos(a)
    for j in range(56):
        for i in range(32):
            a,b=j*pi/28,(i-16)*pi/32
            patch=[surface(a+u*pi/28,b+v*pi/32,28) for u,v in ((0,0),(1,0),(1,1),(0,1))]
            lon=a+.056
            lat=b+.049
            land=cos(2.8*lat-.26*sin(5*lon))+cos(3*lon+.6*sin(lat*9))+.16*cos(13*lon+3*lat)
            c=('3d9145' if land>1 else '187746') if land>.44 else '0888bc'
            if land>.54 and (i in (13,18) or j%18 in (2,16)):c='edcc5a'
            s.poly(patch,c,0,[(x/28,-y/28,-z/28) for x,y,z in patch])
    m.key=0
    m.post(433,415,428,194,7,navy)
    for id,x,y,d in ((319,473,392,1),(321,393,391,-1)):
        m.key=id
        m.block(x-5.5,y-16,x+5.5,y+16,221,'681321',14,.8)
        p=[(x-5*d,y-15),(x+5*d,y),(x-5*d,y+15)]
        for depth,col in ((222,'b76409'),(226,yellow)):
            m.poly([(u,v,depth) for u,v in p],col)
        for j in range(3):
            m.poly([(*p[j-1],222),(*p[j],222),(*p[j],226),(*p[j-1],226)],'db850a')
    m.key=0


class _Mount(Space):
    """Constant scale and one rigid pitch around the desk's X axis."""
    def __init__(self,parent,x,y,z,theta=0,scale=1):
        self.kit=parent
        self.x,self.y,self.z=x,y,z
        self.c,self.s,self.scale=cos(theta),sin(theta),scale
    def pos(self,x,y,z):
        return (self.x+self.scale*x,self.y+self.scale*(self.c*y-self.s*z),
                self.z+self.scale*(self.s*y+self.c*z))
    def poly(self,points,color,mat=0,normals=None):
        if normals is not None:
            normals=[(x,self.c*y-self.s*z,self.s*y+self.c*z) for x,y,z in normals]
        self.kit.poly([self.pos(*p) for p in points],color,mat,normals)


def _paper_plane(s,id,z):
    # Three folded wings in relief, each with front, back and edge returns.
    s.key=id
    tip=(19,-12,z+1)
    fold=(-9,7,z+2.8)
    for a,b,c in (((-21,2,z+.45),fold,W),(fold,(-1,11,z+.4),ice),
                  ((-10,12,z+.2),fold,gray)):
        pts=[tip,a,b]
        s.poly(pts,c)
        base=[(u,v,w-.5) for u,v,w in pts]
        s.poly(base,ice)
        for j in range(3):s.poly([pts[j-1],pts[j],base[j],base[j-1]],ice)
    s.key=0


def _console(s,left):
    from slope3039 import slope
    keys=[(193,'plane',307)] if left else [(395,'sun',309),(435,'mix',313),(475,'moon',311)]
    for x,name,k in keys:
        s.block(x-19.94,318,x+19.94,326,49,blue,40,.65)
        s.block(x-19.94,310,x+19.94,318,49,blue,40,.65)
        slope(s,x,310,29,20,name,W,k)
    if left:
        _paper_plane(_Mount(s,193,296,39,pi*.25),389,1.4)


def _radio(s):
    from policeFixtures import _lathe,_brick
    s.key=325
    for x in (286,339):s.block(x-7,325,x+7,326,21,navy,27)
    _brick(s,270,275,355,325,-9,27,'743418',5)
    _brick(s,272,279,322,314,27,29,'442413',2)
    for j in range(9):
        y=280+j*3.75
        _brick(s,273,y,319,y+2.6,29,31,'ab5531',.7)
    for r,back,h,c in [(26,-9,41,'713114'),(21.7,32,3,'eca922'),
                       (17.6,35,1.5,navy),(13,36.5,1.4,'b98840'),
                       (8.3,37.9,2.5,'f4c358')]:
        _lathe(s,334,298,back,[(r-.8,0),(r,.6),(r,h-.4),(r-.6,h)],c,True,n=48)
    for j in range(18):
        a=j*pi/9
        s.disc(334+15*cos(a),298+15*sin(a),36.7,.94,.94,W,1)
    s.line(335,299,328,287,40.6,1.8,red)
    for x,t in [(283,-1),(300,1)]:
        _brick(s,x-7,315,x+7,323,27,32,'41281b',1)
        s.poly([(x-6,319-3*t,32.2),(x+6,319-3*t,32.2),(x,319+3*t,32.2)],yellow)
    s.post(311,268,275,8,8,yellow)
    s.key=0


def observe(m):
    deck(m,0)
    # The desk is one model. Its front is at the two surveyed hinge
    # positions. Every shelf, side return and fastening shares that frame.
    k=exp(-245/680)
    s=_Mount(Space(m),320*(1-k),196*(1-k),680*(1-k),scale=k)
    B=s.block
    wood='930f15'
    B(142,335,497,441,-114,'580f1a',7)
    B(142,339,497,359,-5,wood,109,1.5)
    B(142,434,497,441,-5,wood,109,1)
    B(142,427,497,435,-5,wood,13,1)
    for l,r in ((142,149),(253,270),(374,386),(490,497)):
        B(l,358,r,435,-5,wood,109,1)
    B(270,358,374,427,-5,'701125',106)
    for key,x,y,h in [(315,149,359,67),(317,386,359,68),(323,270,358,34),(324,270,393,34)]:
        s.key=key
        B(x,y,x+104,y+h,0,ice,5,1)
        if key in (323,324):
            B(x+39,y+8,x+64,y+19,2,gray,4,1.2)
            B(x+40,y+8,x+63,y+17,10,blue,8,1.4)
        else:
            u=x+87 if key==315 else x+10
            B(u-2,381,u+10,409,2,gray,4,1.4)
            B(u,383,u+8,407,9,blue,7,1.2)
        s.key=0
    # A ten-stud-deep top supports even the leading edge of all four
    # slope bases. A row of small studs follows the exposed rear ledge.
    B(140,330,500,339,57,ice,186,1.35)
    B(140,326,500,330,57,W,186,.82)
    for x in range(150,500,20):
        s.stud(x,322.4,-26,6,W)
    for x in (150,230,370):
        for z in (14,34):s.stud(x,322.4,z,6,W)
    _console(s,True)
    _console(s,False)
    _radio(s)
    # Bolted transmitter pedestal and aerial.
    B(238,319,263,326,43,navy,37)
    s.key=307
    s.post(250,294,321,30,8,dark)
    s.post(250,232,296,30,3.8,navy)
    _ball(s,250,229,30,6.6,6.6,6.6,navy,8)
    s.key=0
    _globe(m)
    _monkey(m)


def sea(m):deck(m,1)
def welcome(m):
    deck(m,2)
    B,D,P,L=m.block,m.disc,m.poly,m.line
    # Only a narrow arc of the landing is visible behind the emblem.
    # Project each patch onto the same floor as deck(2) so the lens cannot
    # slide the logo across the tiles when it turns.
    def on_floor(x,y,z):
        return x,y,680*log1p((y-191)*.00040)+z
    def inlay(points,c,d):
        P([on_floor(x,y,d) for x,y in points],c)
    for x,y,w,h,c,d in ((312,355,219,98,W,.68),(312,355,195,87,navy,1.22),
                        (312,355,172,78,W,1.77),(312,290,45,17,red,2.16)):
        inlay([(x+w*cos(a*pi/72),y+h*sin(a*pi/72)) for a in range(144)],c,d)
    for j in range(96):
        a,b=j*pi/48,(j+1)*pi/48
        P([on_floor(312+219*cos(t),355+98*sin(t)+y,z)
           for t,y,z in ((a,0,.68),(b,0,.68),(b,5,.35),(a,5,.35))],ice)
    inlay([(241,318),(352,318),(352,334),(240,334)],red,2.16)
    inlay([(258,334),(352,334),(363,373),(254,373)],red,2.16)
    inlay([(220,373),(402,373),(402,398),(220,398)],red,2.16)

    # Side view of the red console. Use a rigid, upright assembly, including
    # the real angled print, even where it is partially outside the frame.
    from slope3039 import slope
    k=exp(-342/680)
    local=Space(m).at(320+350*k,196+167*k,680*(1-k),-.55)
    s=_Mount(local,-142*k,-441*k,0,scale=k)
    s.block(142,339,497,441,-6,red,112,1.5)
    s.block(136,355,142,428,-15,ice,88,1)
    s.block(130,382,136,408,-32,blue,10,1.1)
    for x in (149,263,377):
        s.block(x,358,x+104,426,0,ice,6,1)
        s.block(x+82,381,x+94,409,2,gray,4,1.4)
        s.block(x+84,383,x+92,407,9,blue,7,1.2)
    s.block(140,330,500,339,57,ice,186,1.35)
    s.block(140,326,500,330,57,W,186,.82)
    for x in range(150,500,20):s.stud(x,322.4,-26,6,W)
    for x in (150,230):
        for z in (14,34):s.stud(x,322.4,z,6,W)
    s.block(173,318,213,326,49,blue,40,.65)
    s.block(173,310,213,318,49,blue,40,.65)
    slope(s,193,310,29,20,'plane',W)
    s.block(238,319,263,326,43,navy,37)
    s.post(250,294,319,30,8,dark)
    s.post(250,232,294,30,3.8,navy)
    _ball(s,250,229,30,6.6,6.6,6.6,navy,8)

def panel(m,cx,top,s,z):
    B,D,P,L=m.block,m.disc,m.poly,m.line
    def box(x,y,w,h,c,d=0):B(cx+s*x,top+s*y,cx+s*(x+w),top+s*(y+h),z+d,c,6*s,1.3*s)
    ring(m,cx,top+102*s,z,130*s,102*s,23*s,blue,pi,2*pi)
    for j in range(48):
        a=pi+pi*j/48;b=a+pi/48
        P([(cx,top+102*s,z-1),(cx+115*s*cos(a),top+(102+88*sin(a))*s,z-1),(cx+115*s*cos(b),top+(102+88*sin(b))*s,z-1)],yellow)
    for j in (-1,0,1):
        L(cx+70*s*j,top+s*(27+26*abs(j)),cx+60*s*j,top+s*(45+22*abs(j)),z+1,8*s,'278334')
    if s==1:m.key=387
    L(cx,top+95*s,cx-53*s,top+64*s,z+2,8*s,red)
    m.key=0
    D(cx,top+98*s,z+3,20*s,17*s,navy)
    box(-130,93,260,18,blue,4)
    box(-124,111,248,24,navy,1)
    for side in (-124,105):
        for j in range(6):box(side,135+j*30,19,30,blue)
        box(side-3,133,25,8,blue,1)
        box(side-3,306,25,9,blue,1)
    box(-124,315,248,18,blue,1)
    if s==1:
        # Deep blue sill bridges the live view without closing the aperture.
        B(cx-129,top+315,cx+129,top+325,z+22,blue,23,.84)
        B(cx-124,top+325,cx+124,top+333,z+16,navy,17,.68)
        for j in range(12):m.post(cx-110+j*20,top+311.4,top+315,z+11,6,blue)
        for side in (-1,1):
            x=cx+side*116
            B(x-15,top+333,x+15,top+344,z+9,blue,10,.7)
    for j in range(3):
        if s==1:
            # Only the actual lift's 3 keys receive interactive faces.
            # The scale replica on the landing keeps its miniature print.
            u=231.5+90*j
            B(u-40,top+341,u+40,top+428,z,navy,24,1.48)
            B(u-37,top+344,u+37,top+425,z+6,red,6,1.3)
            B(u-10,416,u+10,436,66,navy,3,1)
            continue
        box(-122+86*j,344,74,81,red,3)
        D(cx+s*(j*90-90),top+s*395,z+5,23*s,23*s,navy)
        D(cx+s*(j*90-90),top+s*395,z+6,20*s,20*s,W)
        u=cx+s*(j*90-90);v=top+s*395
        if not j:
            D(u,v-9*s,z+7,s*3.8,s*3.8,red)
            L(u,v-2*s,u,v+11*s,z+7,6*s,red)
            L(u-7*s,v+10*s,u+7*s,v+10*s,z+8,3*s,red)
        else:
            for a,b in [((-7,-9),(8,-9)),((8,-9),(8,0)),((8,0),(-7,0)),((-7 if j==1 else 8,0),(-7 if j==1 else 8,10)),((-7,10),(8,10))]:
                L(u+a[0]*s,v+a[1]*s,u+b[0]*s,v+b[1]*s,z+7,4*s,red)

def lift(m):
    # The shaft visible through the center is the live elevator animation.
    B=m.block
    B(-400,-1,214,481,32,ice,mat=4)
    B(426,-1,1040,481,32,ice,mat=4)
    B(213,-1,427,166,32,ice,mat=4)
    B(213,347,427,482,32,ice,mat=4)
    for x in (-89,0,625,714):
        B(x,-1,x+15,481,41,gray)
        B(x+1,89,x+14,174,44,navy)
        for y in (101,126,151):B(x+3,y,x+12,y+10,46,'7adfff',mat=1)
    # Twin handrails fastened to the ribbed returns of the cabin. Keep
    # the live central shaft and its three floor switches completely free.
    for side in (0,1):
        def x(u):return 640-u if side else u
        for u,v in ((-225,-89),(-74,0),(15,155)):
            B(x(u),-4,x(v),14,40,navy)
            B(x(u),14,x(v),23,40,blue)
            B(x(u),447,x(v),490,40,navy)
            B(x(u),438,x(v),447,40,blue)
        for u in (-81,7,129):
            B(x(u-11),296,x(u+11),335,51,navy)
            m.disc(x(u),315,52,15,15,gray)
            m.disc(x(u),315,53,12,12,W)
            B(x(u-7),308,x(u+7),322,60,gray)
        # Lathed horizontal rail seen edge-on, with collars around the
        # three mounting brackets and a recessed axle cap at the hand end.
        from policeFixtures import _lathe
        p=_Part(m,320,315,65)
        def rail(start,stop,r,c):
            for i in range(32):
                a,b=i*pi/16,(i+1)*pi/16
                def q(u,t):return (x(u)-320,r*cos(t),r*sin(t))
                def n(t):return (0,-cos(t),-sin(t))
                p.poly([q(start,a),q(stop,a),q(stop,b),q(start,b)],c,0,[n(a),n(a),n(b),n(b)])
            for u in (start,stop):p.poly([q(u,i*pi/16) for i in range(32)],c)
        rail(-225,136,8.5,blue)
        for u in (-81,7,129):
            rail(u-6,u+6,10.1,navy)
            _lathe(p,x(u)-320,0,9,[(7.6,0),(7.6,1),(6.8,2),(4.8,2),(4.8,.5)],blue,True,n=20)
        for u in (-46,49,91):
            _lathe(_Part(m,x(u),35,32),0,0,0,[(8,0),(8,5),(7.5,6),(4.5,6),(4.1,1)],W,True,n=24)
        # Shoulder course and two-tone toe kick. Feet stay behind the rail.
        for a,b in ((-225,-89),(-74,0),(15,155)):
            n=round((b-a)/18)
            pitch=(b-a)/n
            B(x(a),428,x(b),438,54,blue,22,.82)
            for i in range(n):m.post(x(a+(i+.5)*pitch),428-.18*pitch,428,44,.3*pitch,blue)
    panel(m,320,30,1,58)

def down(m):
    deck(m,3)
    B,D,C,P=m.block,m.disc,m.post,m.poly
    B(-240,-10,880,48,88,'890b1a',mat=5)
    # Round landing. The front apron follows the same edge as the tiles
    # and the yellow wedges fit inside the blue rubber lip.
    def edge(i,r,h):
        a=i*pi/48
        return 354+158*r*cos(a),382+77*r*sin(a)-h,214+55*r*sin(a)
    for j in range(96):
        for ri,ro,h,c in ((.91,1,2,navy),(.64,.91,3,yellow),(0,.64,4,'10233c')):
            P([edge(j,ri,h),edge(j,ro,h),edge(j+1,ro,h),edge(j+1,ri,h)],c)
        for r,a,b,c in ((1,-6,2,navy),(.91,2,3,'db8c10'),(.64,3,4,dark)):
            P([edge(j,r,a),edge(j+1,r,a),edge(j+1,r,b),edge(j,r,b)],c)
    # The blue side studs are mounted on the outboard halves of the piers.
    from policeFixtures import _lathe
    for x in (189,438):
        for j in range(11):
            top=j*32.4-2
            B(x,top,x+54,top+32.4,218,red,41,1.1)
            lug=_Part(m,x+(12 if x<300 else 42),top+16.2,218)
            _lathe(lug,0,0,0,[(8.1,0),(8.1,4.15),(7.46,4.86)],blue,True,n=24)
        B(x-3,354.4,x+57,366,226,navy,44,1)
        B(x-2,344,x+56,354.4,225,blue,36,.9)
    B(237,0,295,373,222,ice,mat=4)
    for j in range(11):
        y=32.4*j-1
        C(439,y,y+32.4,223,15,gray)
    C(439,355.4,365,223,17,navy)
    B(294,12,432,138,201,W)
    B(294,191,432,345,201,W,mat=4)
    B(358,132,432,195,201,W)
    panel(m,328,101,.27,205)
    C(370,-35,78,229,85,blue)
    C(370,78,84,229,87,navy)
    C(370,84,89,229,87,yellow)
    _lathe(_Part(m,391,34,307),0,0,0,[(30,0),(30,9),(28,12)],navy,True,n=48)
    D(391,34,320,28,29,W)
    P([(372,23,324),(411,23,324),(392,51,324)],'5fc330',1)
