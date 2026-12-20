from terrain import *
import math,struct,random,os
from pathlib import Path
from collections import defaultdict
os.chdir(Path(__file__).resolve().parent)
rng=random.Random(72346)
batches=defaultdict(list)
I=np.eye(3)
X,Y,Z=I
def V(v):return np.asarray(v,dtype=float)
def norm(a):return a/max(1.e-7,np.linalg.norm(a))
def rot(a):return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def pitch(a):return np.array([[1,0,0],[0,cos(a),sin(a)],[0,-sin(a),cos(a)]])
def aim(v):
    y=norm(V(v));x=norm(np.cross(y,X if abs(y[2])>.9 else Z));return np.array([x,y,np.cross(x,y)])
def group(key,center=(0,0,0),basis=I):
    global region,M,T
    region=key;T=V(center);M=basis
def emit(c,pts,kind=16):
    batches[(region,kind,c)].append(np.array(pts).reshape(-1,3)@M+T)
cube_faces=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
cubepts=np.array([[(i>>2)-.5,(i>>1&1)-.5,(i&1)-.5] for i in range(8)])
triidx=[0,1,2,0,2,3]
cubetris=cubepts[cube_faces[:,triidx].reshape(-1)]
def box(c,center,size,rot=I,kind=16):
    emit(c,(cubetris*size)@rot+center,kind)
def bar(c,a,b,w,h=None,kind=16):
    a=V(a);b=V(b);box(c,(a+b)*.5,[w,np.linalg.norm(b-a),h or w],aim(b-a),kind)
def spindle(c,p,basis,profile,segs=10,kind=16):
    # Revolved parts. Rings are ordered from the bottom face to the top.
    alpha=np.arange(segs+1)*2*pi/segs
    rings=np.array([np.stack((np.cos(alpha)*r,alpha*0+y,np.sin(alpha)*r),axis=1) for y,r in profile])
    q=np.stack([rings[:-1,:-1],rings[1:,:-1],rings[1:,1:],rings[:-1,1:]],axis=2)
    emit(c,q[:,:,triidx].reshape(-1,3)@basis+p,kind)
def cylinder(c,a,b,r,r2=None,N=10,kind=16):
    a,b=V(a),V(b)
    length=np.linalg.norm(b-a)
    if length<.00001:return
    if r2 is None:r2=r
    spindle(c,a,aim(b-a),[(0,0),(0,r),(length,r2),(length,0)],N,kind)
def stud(c,p,r=.095,basis=I,kind=16,N=10):
    spindle(c,V(p),basis,[(0,r),(.46*r,r),(.56*r,.88*r),(.56*r,0)],N,kind)
def panel(c,a,b,d,e,kind=16,both=False):
    vs=V([a,b,d,e]);emit(c,vs[triidx],kind)
    if both:emit(c,vs[triidx][::-1],kind)
red='d41420';coral='fa342b';dark='891127';gold='ffb512';yellow='ffd321';milk='fff2cf';white='fff9ef';blue='1368be'
teal='008877';mint='31b78b';leaf='198843';apple='5fbd25';pine='02604b';ink='20283a';cocoa='934723';brown='6c3923';sand='f2c16b';navy='123867'
palette=[red,teal,gold,blue]
def flower(p,s,c):
    p=V(p)
    for j in range(5):
        d=rot(j*2*pi/5)[0]
        stud(c,p+d*.067*s,.056*s,N=6)
    stud(yellow,p+.02*s*Y,.052*s,N=7)
def planter(p,l=1.24):
    p=V(p)
    box('b64b30',p+.12*Y,(l,.24,.4))
    box('f88d55',p+.248*Y,(l+.075,.086,.48))
    box(brown,p+.30*Y,(l-.066,.04,.35))
    for i,x in enumerate(np.arange(-l/2+.12,l/2,.24)):
        a=p+X*x+Y*.29+Z*rng.uniform(-.06,.06)
        b=a+Y*rng.uniform(.15,.36)
        bar(pine,a,b,.046)
        bar(leaf,a,b*.5+a*.5+Z*.16,.10,.052)
        bar(apple,a,b*.44+a*.56-X*.13,.11,.044)
        flower(b,.97,[red,white,gold,'fd4268'][i%4])
def pizza_sign(cx):
    """A white brick fascia over each original pizza01.gif pier.

    The two prints in the disc model use a square bitmap stretched ~1.9:1.
    Use that aspect and lettering in relief, so the type and the slice gaps
    keep sharp edges in the close pass over the counter.
    """
    cy=2.34
    def xyz(x,y,z):return V((cx+x,cy+y,z))
    white='fffefa'
    # Ten studs wide. Each mounting block meets the old print plane so the
    # low-resolution logo cannot peek through from an oblique angle.
    box(white,xyz(0,-.048,-.159),(1.348,.734,.331))
    box('c6cbd4',xyz(0,0,-.359),(1.848,.804,.135))
    for j in range(4):
        edges=[0,3,7,10] if j%2 else [0,2,6,10]
        for a,b in zip(edges,edges[1:]):
            box(white,xyz((.5*(a+b)-5)*.186,(j-1.5)*.204,-.435),
                ((b-a)*.186-.005,.199,.079),kind=17)
    for side in (-1,1):
        for i in range(3):
            stud(white,xyz(side*(.837-i*.186),.306,-.474),.055,aim(-Z),16,16)
        stud(white,xyz(side*.837,.102,-.474),.055,aim(-Z),16,16)
        stud('ffe892',xyz(side*.837,.102,-.505),.031,aim(-Z),19,12)
    # The shared physical pizza tile sits between the fascia and its lettering.
    # Raised, arched slab-serifs. Each outline is in its own 128-unit em
    # square. Counter loops run backwards. The white keyline follows the
    # outline rather than placing an opaque strip across the pizza.
    eye=[(47,21),(47,59),(59,59),(66,57),(71,52),(73,44),(73,35),(71,28),(66,23),(59,21)]
    bowl=[(0,0),(62,0),(75,1),(86,6),(95,15),(100,26),(101,40),(99,52),(94,62),(86,70)]
    letters={
        'P':(101,[bowl+[(76,75),(62,77),(47,77),(47,108),(66,111),(66,128),
                        (0,128),(0,111),(13,108),(13,20),(0,17)],eye]),
        'I':(59,[[(0,0),(59,0),(59,17),(46,20),(46,108),(59,111),(59,128),
                   (0,128),(0,111),(13,108),(13,20),(0,17)]]),
        'Z':(102,[[(2,0),(101,0),(101,15),(43,107),(77,107),(82,89),(102,89),(102,128),
                    (0,128),(0,111),(58,21),(26,21),(22,38),(2,38)]]),
        'E':(96,[[(0,0),(95,0),(95,37),(75,37),(71,21),(46,21),(46,52),(63,52),(65,43),
                   (81,43),(81,82),(65,82),(63,73),(46,73),(46,107),(72,107),(76,90),(96,90),
                   (96,128),(0,128),(0,111),(13,108),(13,20),(0,17)]]),
        'R':(115,[bowl+[(79,73),(102,108),(115,111),(115,128),(76,128),(51,78),(47,78),(47,108),
                        (58,111),(58,128),(0,128),(0,111),(13,108),(13,20),(0,17)],eye]),
        'A':(126,[[(0,111),(10,108),(46,0),(80,0),(116,108),(126,111),(126,128),(65,128),
                    (65,111),(78,108),(73,90),(38,90),(33,108),(47,111),(47,128),(0,128)],
                  [(44,69),(67,69),(56,31)]])
    }
    def plaque(contours,z,depth,c,edge):
        # Slice polygons into trapezoids between successive vertices. The
        # even/odd rule preserves the holes through P, R, and A.
        loops=[np.c_[q,np.full(len(q),z)] for q in contours]
        segments=[(a,b) for q in loops for a,b in zip(q,np.roll(q,-1,0))]
        for a,b in segments:panel(edge,a,a+Z*depth,b+Z*depth,b,17)
        levels=sorted(set(np.concatenate(loops)[:,1]))
        for lo,hi in zip(levels,levels[1:]):
            if hi-lo<1e-7:continue
            mid=(lo+hi)/2
            hits=[]
            for a,b in segments:
                if (a[1]>mid)==(b[1]>mid):continue
                d=(b-a)/(b[1]-a[1])
                hits.append((a+(hi-a[1])*d,a+(lo-a[1])*d))
            hits.sort(key=lambda p:p[0][0]+p[1][0])
            for (tl,bl),(tr,br) in zip(hits[::2],hits[1::2]):
                panel(c,tl,tr,br,bl,17)
    word='PIZZERIA'
    width=sum(letters[ch][0] for ch in word)+7*9
    left=-width/2
    for ch in word:
        advance,outline=letters[ch]
        loops=[]
        for path in outline:
            xx,yy=np.array(path,float).T
            x=(left+xx)*1.744/width
            y=(64-yy)*.00213
            loops.append(np.stack([cx+x*(1+.32*y),cy-.064+y-.174*x*x],axis=1))
        q=loops[0]
        d=np.roll(q,-1,0)-q
        n=np.stack([-d[:,1],d[:,0]],axis=1)/np.linalg.norm(d,axis=1)[:,None]
        join=n+np.roll(n,1,0)
        border=q+.008*join/np.maximum(.51,(join*n).sum(axis=1)[:,None])
        plaque([border],-.517,.045,white,'ebe8dc')
        plaque(loops,-.535,.019,'c50d1b','891127')
        left+=advance+9

def pizzeria():
    m=g['pizza'][0][4]
    group('pizzeria',m[3,:3],m[:3,:3])
    # Baked ceramic slopes and rounded cap bricks on both sides of the old roof.
    for side in [-1,1]:
        for j in range(5):
            for i in range(22):
                u=-3.88+(i+.5)*7.58/22
                t=(j+.5)/5
                y=3.45-.6875*t
                z=1.25+side*1.565*t
                mat=pitch(pi/2+side*.423)
                c=rng.choice(['de161e','dd1720','ec2420','f03925','c50e24'])
                # Curled red roof tiles.
                cylinder(c,(u,y+.074,z-side*.159),(u,y-.074,z+side*.159),.113,.135,9)
        box(dark,(-.09,2.66,1.25+side*1.585),(7.76,.17,.19))
        box(milk,(-.09,2.586,1.25+side*1.606),(7.79,.055,.22))
    for i in range(16):
        x=-3.95+.48*i
        cylinder(red,(x,3.53,1.25),(x+.475,3.53,1.25),.156,N=12)
    for x in (-1.335,1.196):pizza_sign(x)
    for side in [-1,1]:
        for i in range(5):
            x=-.085+side*(2.382+i*.302)
            c=[pine,leaf,white,coral,red][i]
            panel(c,(x-.152,2.62,-.37),(x+.152,2.62,-.37),(x+.152,2.29,-.93),(x-.152,2.29,-.93),both=True)
            box(c,(x,2.22,-.93),(.300,.145,.09))
            stud(c,(x,2.151,-.94),.138,aim(-Z))
        planter((-.085+side*3.35,0,-2.46),.93)
    # Checkerboard kitchen trim, chimney cap, enamel pizza medallion.
    for i in range(23):
        for j in range(2):
            box(white if (i+j)%2 else red,(3.70,2.275+.138*j,-.29+.134*i),(.065,.132,.131))
    # Three courses envelop the narrow original 1x2 flue, with a red
    # coping course and a recessed, open throat aligned over the brickwork.
    cx=3.50
    for j in range(3):
        y=3.248+(j+.5)*.303
        for k in range(2):
            w=.623 if j!=1 else .623+(.31 if k==0 else -.31)
            left=cx-.623 if not k else cx+.31*(j==1)
            box(('28313a','222832','303540')[(k+j)%3],(left+w/2,y,1.25),(w-.008,.296,.703))
    box('971521',(cx,4.182,1.25),(1.289,.088,.747))
    box('140f18',(cx,4.221,1.25),(.745,.042,.476))
    for sign in (-1,1):
        box(red,(cx,4.272,1.25+sign*.303),(1.292,.104,.153))
        box('db1b23',(cx+sign*.487,4.272,1.25),(.31,.104,.452))
        for z in (1.094,1.406):stud(coral,(cx+sign*.485,4.324,z),.095,N=18)
    def badge(c,x,y,z,r):
        cylinder(c,(x,y,z),(x,y,z-.078),r,N=24)
    box(dark,(0,3.865,1.147),(.624,.71,.334))
    badge(dark,0,4.21,.99,.812);badge(milk,0,4.21,.905,.759)
    # The same yellow tile sits in this ivory mounting ring.
    for x in [-.29,.29]:box(dark,(x,3.55,1.223),(.11,.77,.12))
    # Curved strings of bulbs over the side railings.
    for side in [-1,1]:
        x=-.09+side*3.69
        cylinder(pine,(x,.72,-2.37),(x,2.27,-2.37),.037)
        last=None
        for i in range(9):
            p=V([x,2.35-.19*sin(i/8*pi),-2.37+i*.293])
            if last is not None:bar(ink,last,p,.018)
            last=p
            cylinder(ink,p,p-Y*.062,.032,N=8)
            cylinder(gold,p-Y*.047,p-Y*.087,.046,N=10)
            cylinder('ffdf48',p-Y*.07,p-Y*.178,.027,.038,N=8,kind=19)
            spindle('ffcc09',p,I,[(-.216,.07),(-.216,.101),(-.184,.101),(-.078,.052),(-.058,.052),(-.058,.036)],14,22)
            cylinder('ffbe09',p-Y*.2,p-Y*.214,.096,N=14,kind=22)
pizzeria()


def palm(x,z,scale=1.,seed=0):
    h,mat=surface(x,z)
    if h<=-1.8:return
    group('palm'+str(seed//5),(x,h-.16,z),rot(seed*1.7))
    S=scale
    p=V([0.,0.,0.])
    for k in range(11):
        b=p+V([.062*sin(k*.39),.33,.059*cos(.23*k)])*S
        r=S*(.19-.005*k)
        cylinder([cocoa,'ae6332','994420'][k%3],p,b,r*.9,r*1.21,N=9)
        p=b
    palmCrown(p,S)

def palmCrown(p,S):
    # Shared with the gardener's last transformation.
    # Single moulded cross with a bored hub. Each blade is a closed thin shell,
    # split lengthwise along a low rib. The pin remains below the central hole.
    color='00782d'
    hub=p+Y*.052*S
    spindle(color,hub,I,[(.078*S,.081*S),(.003*S,.081*S),(.003*S,.274*S),(.078*S,.274*S),(.078*S,.081*S)],24)
    cylinder(color,p-Y*.22*S,p+Y*.058*S,.164*S,.226*S,20)
    for j in range(4):
        d=rot(j*pi*.5+.23)[0];side=np.cross(d,Y)
        def point(u,v,level):
            h=.047+.35*sin((u-.12)*pi/2.27)-.181*u-abs(v)*.163
            return hub+S*(d*u+side*v+Y*(h+.058*level))
        # Alternating, swept notches. Both the upper and lower faces and all
        # cutout edges are built explicitly so they also cast shaped shadows.
        outline=[(.169,.131),(.296,.227),(.433,.314),(.52,.32),(.53,.283),(.438,.143),
                 (.731,.373),(.776,.362),(.77,.321),(.616,.122),(.998,.407),(1.037,.394),
                 (1.023,.339),(.841,.121),(1.27,.399),(1.296,.362),(1.268,.322),(1.086,.105),
                 (1.519,.354),(1.568,.328),(1.539,.269),(1.346,.092),(1.797,.301),(1.838,.27),
                 (1.793,.208),(1.611,.069),(2.045,.206),(2.082,.181),(2.037,.124),(1.915,.069),
                 (2.246,.054),(2.309,.0)]
        for sign in [-1,1]:
            for i in range(len(outline)-1):
                u,v=outline[i];a,b=outline[i+1]
                h0=point(u,v*sign,1);h1=point(a,b*sign,1)
                l0=point(u,v*sign,0);l1=point(a,b*sign,0)
                panel(color,h0,h1,l1,l0,both=True)
        knots=[0,5,9,13,17,21,25,29,31]
        for k,(ia,ib) in enumerate(zip(knots,knots[1:])):
            u0,v0=outline[ia];u1,v1=outline[ib]
            for sign in [-1,1]:
                for lev in [0,1]:
                    chain=[point(u,v*sign,lev) for u,v in outline[ia:ib+1]]
                    start=point(u0,0,lev);end=point(u1,0,lev)
                    faces=[]
                    for a,b in zip(chain,chain[1:]):faces.append([chain[0],a,b])
                    faces.extend([[start,chain[0],chain[-1]],[start,chain[-1],end]])
                    data=V(faces)
                    # Orient faceted plastic consistently, top and bottom.
                    ids=np.cross(data[:,1]-data[:,0],data[:,2]-data[:,0])[:,1]*(lev-.5)<0
                    data[ids]=data[ids,::-1]
                    emit(color,data)
        bar(color,point(.136,0,1),point(.424,0,1),.072*S,.066*S)

    for j in range(3):
        d=rot(j*2.12)[0]
        a=p+.21*S*d-.16*S*Y
        cylinder('a95727',a,a-Y*.235*S,.141*S,.103*S,8)
def umbrella(x,z,col,ang=0.,sz=1.):
    y,_=surface(x,z)
    group('stripes'+str(int(x)//12),(x,y,z),rot(ang))
    s=sz; h=2.20*s
    # Six-stud shallow parasol, rounded return, molded socket and hollow stud.
    pole=red if col==red else white
    cylinder(pole,(0,-.23,0),(0,h,0),.061*s,N=24)
    spindle(white,V((0,0,0)),I,[(-.21*s,.143*s),(.078*s,.143*s),(.11*s,.102*s),(.18*s,.09*s),(.18*s,0)],28)
    pos=Y*h
    group('dish%.3f'%x,(x,y,z),rot(ang))
    def ring(c,profile,mat=16):
        spindle(c,pos,I,[(a*s,b*s) for a,b in profile],80,mat)
    ring(white,[(-.31,.922),(-.305,.935),(-.235,.935),(-.225,.93),(-.22,.917)])
    ring(white,[(-.226,0),(-.226,.10),(-.143,.117),(-.136,.157),(-.160,.37),(-.212,.68),(-.281,.902),(-.31,.906),(-.31,.922)])
    ring(col,[(-.22,.917),(-.184,.838),(-.142,.713),(-.103,.582),(-.067,.437),(-.036,.287),(-.017,.158),(-.017,.105)],73 if col in (red,teal) else 74)
    ring(white,[(-.021,.16),(-.009,.16),(.002,.15),(.002,.101),(.058,.101),(.064,.092),(.064,.067),(.059,.062),(-.021,.062),(-.021,0)])
    group('stripes'+str(int(x)//12),(x,y,z),rot(ang))
    for sign in [-1,1]:
        c=V([sign*.52,0,-.16])*s
        for i in [-1,1]:
            # Extend the feet into the sand on the downhill side without
            # pitching the seats, their occupants or the umbrella pole.
            rail=c+X*(.27*i*s)
            box(milk,rail+Y*.22*s,(.062*s,.13*s,1.21*s))
            for k in [-1,1]:
                box(milk,rail+Z*(.53*k*s)-Y*.05*s,(.062*s,.45*s,.12*s))
        for j in range(4):
            o=c+X*((j-1.5)*.126*s)
            box(col if j%2 else white,o+Y*.29*s,(.124*s,.062*s,1.19*s))
            box(col if j%2 else white,o+Y*.48*s+Z*.79*s,(.124*s,.063*s,.57*s),pitch(-.81))
for i,(x,z,sz) in enumerate([(-17.45,-52.74,1.04),(-20.64,-58.5,.76),(-9.48,-55,.88),(-3.4,-53.56,.76),(4,-57,1.02),(23.36,-55.25,.93),(29,-58,1.21),(-29.7,-60.3,.97),(-37.3,-60.8,.73),(-15.1,-83.4,1.15),(-17.87,-80.65,.86),(-11.5,-37.85,.9),(-27.7,-44.0,1.22),(-24.2,-38.1,.8),(19.5,-38.5,.83),(54.5,-65.7,1.),(72.4,-76.8,1.04)]):
    palm(x,z,sz,i)
from shoreSlopes import CHAIRS
for (x,z,a,s),shade in zip(CHAIRS,(red,blue,teal,coral,gold,teal,red,blue)):
    umbrella(x,z,shade,a,s)
# Molded grass fitting. A hollow socket carries three unequal, round-tipped
# blades. Keep the normals in lockstep with the non-indexed Island stream.
grassNormals=defaultdict(list)
def grassPiece(p,wall=False):
    origin=V(p)@M+T
    key=('blades%d,%d'%(int(origin[0]//48),int(origin[2]//48)),16,'118249')
    def lathe(base,axes,profile,count):
        # Height, radius and the radial/axial components of the normal.
        h,r,nr,ny=V(profile).T
        a=np.arange(count+1)*2*pi/count
        radial=np.stack([np.cos(a),a*0,np.sin(a)],axis=1)
        def rings(height,radius):
            pts=height[:,None,None]*Y+radius[:,None,None]*radial
            q=np.stack((pts[:-1,:-1],pts[1:,:-1],pts[1:,1:],pts[:-1,1:]),axis=2)
            return q[:,:,triidx].reshape(-1,3)@axes@M
        batches[key].append(rings(h,r)+V(base)@M+origin)
        grassNormals[key].append(rings(ny,nr))
    lathe((0,0,0),I,[
        (-.006 if wall else -.055,.124,1,0),(.168,.124,1,0),(.180,.115,.6,.8),
        (.181,.079,-.6,.8),(.172,.069,-1,0),(.062,.069,-1,0),
        (.058,.062,-.6,.8),(.058,0,0,1)],16)
    for base,tip in (
        ((-.089,.094,.025),(-.301,.527,.157)),
        (( .089,.105,.024),( .233,.681,.142)),
        (( .000,.112,-.087),(.036,.879,.097 if wall else -.148)),
    ):
        d=V(tip)-base
        h=np.linalg.norm(d)
        lathe(base,aim(d),[(0,.041,1,0),(h-.035,.035,1,0),
            (h-.014,.028,.8,.6),(h-.004,.016,.47,.882666),(h,0,0,1)],12)

def titleLawn(x,z):
    # Extra room for the pull-up and the two curved title palms.
    return abs(x-13)<11 and abs(z+31)<6.5

# Low flowering planters and scattered single sprigs. Use the same half-pitch
# phase as the lawn material and leave the lot around the title bare.
def shrub(x,z,idx):
    pitch=.3125
    x,z=[(floor(q/pitch)+.5)*pitch for q in (x,z)]
    y,tex=surface(x,z)
    if tex!='grassx.gif' or titleLawn(x,z):return
    limit=.012 if idx%2 else .055
    if any(abs(surface(x+u,z+v)[0]-y)>limit for u,v in
           ((.13,0),(-.13,0),(0,.13),(0,-.13))):return
    key='garden'+str(int(x//32))+','+str(int(z//36))
    if idx%2==0:
        group(key,(x,y,z),rot(idx*1.72))
        grassPiece((0,-.005,0))
        return
    group(key,(x,y,z),I)
    # A single 1x1 brick and its lower companion plates are seated on
    # distinct studs. Never turn or overlap square bricks to fake a bush.
    box(leaf,(0,.185,0),(.307,.375,.307))
    stud(leaf,(0,.3725,0),.093,N=16)
    flower((0,.406,0),1.29,[coral,'ff5c84',white,yellow][idx//2%4])
    for j in range(2):
        d=rot((idx//2+j)*pi/2)[0]*pitch
        level,mat=surface(x+d[0],z+d[2])
        if mat!='grassx.gif' or abs(level-y)>.02:continue
        p=d+(level-y-.002)*Y
        col=(pine,apple)[j]
        box(col,p+Y*.0625,(.307,.125,.307))
        stud(col,p+Y*.125,.093,N=16)
i=0
for x,z in [(-25.9,-45.6),(-25.4,-36.9),(-16.3,-40.62),(-15.35,-39.68),(-15.91,-40.06),(-25.2,-45.56),(-19.41,-36.44),(-12.95,-39.7)]+[(rng.uniform(-84,92),rng.uniform(-89,36)) for _ in range(1450)]:
    y,tex=surface(x,z)
    if tex!='grassx.gif':continue
    if i>=8 and any(surface(x+u,z+v)[1]!='grassx.gif' for u,v in [(.57,0),(-.57,0),(0,.57),(0,-.57)]):continue
    if any((x-a)**2+(z-b)**2<1.9 for a,b in globals().get('placed',[])):continue
    if i==0:placed=[]
    placed.append((x,z));shrub(x,z,i);i+=1
    if i>=115:break
# A few sprouts at the edges of the park groves. Keep the bench approaches
# and walking loops clear and do not consume any of the scene RNG sequence.
for j,(x,z) in enumerate((
    (-31.094,-39.219),(-11.094,-30.156),(-2.344,-37.031),(-16.719,-24.844),
    (37.344,-35.156),(12.031,5.156),(53.281,-5.781),(76.406,25.781),
    (77.656,22.031),(-63.906,-20.156),(-54.531,-33.594),
)):
    shrub(x,z,2*j)
# Extend the original street furniture with practical little lanterns.
# Keep the posts and their pools paired with StreetLights.inl. The original
# terrain mesh also includes the underpass road beneath the elevated deck.
lamp_centers=[]
def lamp(x,z,idx):
    y,tex=surface(x,z)
    if abs(y)>15 or tex=='water':return
    lamp_centers.append((x,y+2.39,z))
    group('lamp'+str(idx//5),(x,y,z),rot(0))
    spindle(ink,V((0,0,0)),I,[(-.13,.197),(.076,.197),(.094,.151),(.37,.098),(.415,.113),(.452,.068),(2.158,.06),(2.212,.127),(2.25,.127)],14)
    for j in range(6):
        d=rot(j*pi/3)[0]
        cylinder(ink,d*.145+Y*.085,d*.093+Y*.39,.025,.019,N=6)
    for h in [.389,2.151,2.737]:cylinder(gold,Y*h,Y*(h+.036),.111,N=12)
    cylinder(ink,Y*2.21,Y*2.283,.218,N=12)
    cylinder('ffe15a',Y*2.28,Y*2.639,.079,.064,12,19)
    cylinder('ffd633',Y*2.279,Y*2.642,.158,.171,16,22)
    for j in range(4):
        d=rot(j*pi/2+.785)[0]
        cylinder(ink,d*.169+Y*2.276,d*.183+Y*2.663,.022,N=7)
    spindle(ink,V((0,0,0)),I,[(2.635,0),(2.635,.224),(2.69,.224),(2.762,.117),(2.789,.117),(2.789,0)],14)
    stud(ink,Y*2.785,.083)
    last=None
    for a in np.linspace(0,pi,10):
        p=V((.105*cos(a),2.785+.131*sin(a),0))
        if last is not None:cylinder(ink,last,p,.018,N=6)
        last=p
for i,(x,z) in enumerate([(-16.99,-42.5),(-25.46,-46.26),(-28.5,-42.56),(-11.1,-38.04),(-33.61,-47.6),(18.74,-19.54),(19.4,-12.67),(88.96,-6.0),(91.24,18.58),(91.15,32.22),(66.54,-85.12),(33.,-1.98),(32.9,-3.83),(-21.1,11.45),
    (-9.1,-42.23),(-2.6,-42.65),(5.46875,-42.34375),(12.55,-42.24),(20.3,-42.24),(30.04,-40.8),
    (21.67,-34.48),(30.24,-26.36),(21.73,-8.7),(30.55,3.72),(21.57,11.8),(30.31,21.64),
    (-1.78,-34.22),(-1.77,-24.55),
    (-14.22,-.61),(-6.26,-.53),(.05,-1.28),(-10.4,25.5),(4.41,26.27),(16.3,26.12),(38.4,26.23),
    # A single row of grass studs fits beside the uphill part of the coast road.
    (46.71875,34.21875),(61.71875,34.53125),(77.34375,34.53125),(70.19,-9.45),(73.96,-21.2),(66.5,-48),
    (-17.4,-51.17),(-5.53,-51.55),(10.22,-51.38),(19.46,-52.18),(-30.46875,-50.3125)]):
    # At slot 1 the native green street lamp already serves the bend.
    # Keep later indices stable for the other street furniture.
    if i!=1:lamp(x,z,i)


# Retaining walls. Find the horizontal half-unit coping strips shared by the
# two sides, then add an actual line of interlocking cap studs.
edges=set()
for t,c,vs,ix,_ in g['isle_hi']:
    if c!='636363ff' or t:continue
    for v in vs[ix.reshape(-1,3)]:
        if np.ptp(v[:,1])>.02 or v[0,1]<1.1:continue
        sides=[(a,b,np.linalg.norm(a-b)) for a,b in zip(v,np.roll(v,1,0))]
        a,b,width=min(sides,key=lambda q:q[2])
        if width<.34 or width>.73:continue
        cpt=v.sum(axis=0)-a-b
        start=(a+b)/2
        delta=V([cpt[0]-start[0],0,cpt[2]-start[2]])
        end=cpt+norm(b-a)*width*.5*(-1 if np.dot(b-a,delta)>0 else 1)
        # Match the opposite end to the other short side if the wall turns.
        axis=norm(b-a)
        idx=vs[(np.abs(vs[:,1]-v[0,1])<.025)&(np.linalg.norm(vs-cpt,axis=1)<.77)&(np.linalg.norm(vs-cpt,axis=1)>.34)]
        if not len(idx):continue
        stop=(cpt+idx[0])*.5
        delta=stop-start;length=np.linalg.norm(delta)
        key=tuple(np.round((start+stop)*.5,1))
        if length<1. or length>32 or key in edges:continue
        edges.add(key)
        group('wall'+str(round(key[0]/40))+str(round(key[2]/40)))
        d=norm(delta)
        box('75879c',(start+stop)/2+Y*.038,(length,.098,.47),np.array([d,Y,np.cross(d,Y)]))
        count=max(1,int(length/.444))
        for j in range(count):
            stud('93a5b5',start+d*(length/count)*(j+.5)+Y*.084,.133,N=9)
# Hospital canopy, roof beacon, the medical sign and a pair of planters.
group('medical',(92.11,3.99,22.46),rot(-pi*.5))
box('126998',(0,2.09,-.296),(3.44,.21,1.37))
box('49c1d9',(0,2.18,-.296),(3.52,.072,1.42))
box(white,(0,2.04,-.99),(3.59,.16,.12))
for u in [-1.53,1.53]:
    cylinder(white,(u,-.08,-.796),(u,2.04,-.796),.081)
    cylinder(teal,(u,0,-.796),(u,.23,-.796),.125)
for j in range(10):
    stud('61dcec',((j-4.5)*.313,2.22,-.86))
    box('ffeda1',((j-4.5)*.31,1.972,-.692),(.19,.041,.116),kind=19)
for z in [2.45,-7.9]:planter((z,.01,-.4),1.55)
# Hospital roof sign with raised white first aid emblem
box(navy,(2.18,3.40,-.038),(1.32,1.32,.17))
box('00888a',(2.18,3.4,-.145),(1.22,1.22,.106))
for xx,yy in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]:
    q=V([2.18+xx*.325,3.4+yy*.325,-.256])
    box(white,q,(.324,.324,.156))
    stud(white,q-.077*Z,.095,aim(-Z))
from stands import race_day
race_day(g,group,emit,box,stud,cylinder,bar,rot,spindle,aim,panel,V,I,Y)
# The pump island and garage carry their own molded studs in the game mesh.
# Retain the original exterior, picking mesh and door. The 17 blue panes
# are open to the same miniature lobby from both sides of the building.
def service_lobby():
    if not g.get('gas'):return
    group('octan-interior')
    cream,steel,tire,ivory='efdfbe','8396a4','171c26','fff9ef'
    cobalt,green,scarlet='1257bc','008943','e41c27'
    def part(c,x,y,z,dx,dy,dz):
        box(c,(x,y,z),(dx,dy,dz),kind=79)
    def post(c,x,z,bottom,top,r):
        cylinder(c,(x,bottom,z),(x,top,z),r,N=32,kind=79)
    def axle(c,x,z,y,r,length):
        cylinder(c,(x,y,z),(x-length,y,z),r,N=48,kind=79)
    # The shop steps out by two studs past the reception door. Keep the
    # floor and fixtures entirely inside both returns and below the roof.
    for x,dx,z,dz in [(31.40625,1.5,-1.25,4.375),(30.94,2.436,2.82,3.715)]:
        part('646f80',x,.034,z,dx,.06,dz)
        part(cream,x,2.346,z,dx,.066,dz)
    # Front apron and thresholds stop just short of the recessed door jambs.
    for z,span in [(-2.66,1.526),(-1.25,.997),(.15,1.53)]:
        part('646f80',30.53125,.034,z,.25,.06,span)
    part(cream,31.25,1.19,-3.526,1.79,2.25,.17)
    part(cream,30.94,1.19,4.538,2.41,2.25,.17)
    for z in (-2.8125,.3125,2.1875):
        part(steel,31.25,2.301,z,1.18,.04,.286)
        box('ffedc2',(31.25,2.269,z),(1.084,.026,.204),kind=19)
    # Solid backing and raised Octan roundel facing the front door.
    part(cream,32.053,1.18,-1.25,.146,2.23,1.80)
    part(green,31.93,.668,-1.25,.10,.164,1.80)
    part(scarlet,31.93,.812,-1.25,.10,.124,1.80)
    axle(ink,31.984,-1.25,1.52,.508,.074)
    axle(ivory,31.91,-1.25,1.52,.473,.048)
    # The red and green lobes meet on an S, leaving a narrow white print.
    def lobe(phi,sign):
        y=.404*sin(phi); r=.404*cos(phi)
        edge=r*.66*sin(2*phi)+sign*.013*cos(phi)
        return (31.856,y+1.52,edge-1.25),(31.856,y+1.52,r*sign-1.25)
    for sign,paint in ((-1,green),(1,scarlet)):
        for i in range(32):
            a,b=lobe((i-16)*pi/32,sign); c,d=lobe((i-15)*pi/32,sign)
            panel(paint,a,b,d,c,79,both=True)
    # White reception desk with a CRT and a blue swivel chair.
    z=-2.8125
    part(ivory,30.89,.733,z,.566,.12,1.182)
    for end in (-.456,.456):part(steel,30.89,.37,z+end,.458,.61,.125)
    post(tire,31.593,z,.064,.466,.088)
    part(cobalt,31.593,.522,z,.493,.115,.598)
    part(cobalt,31.852,.815,z,.108,.61,.598)
    part(steel,30.808,.841,z+.125,.308,.096,.457)
    part(ivory,30.866,1.069,z+.125,.378,.362,.504)
    part(ink,30.672,1.069,z+.125,.029,.292,.416)
    part(green,30.654,1.071,z+.125,.012,.233,.348)
    for j,span in enumerate((.128,.24,.18)):
        part('77ffab',30.644,1.129-.052*j,z-.005+span*.5,.01,.018,span)
    # The water dispenser and the staff-side storage cabinet leave the
    # central doorway unobstructed. The reservoir has two molded bands.
    z=.349
    part(ink,31.18,.124,z,.56,.12,.61)
    part(ivory,31.18,.625,z,.535,.887,.592)
    part(cobalt,30.91,.644,z,.038,.448,.393)
    part(scarlet,30.869,.872,z,.096,.105,.153)
    post('4daddc',31.18,z,1.069,1.668,.222)
    for y in (1.087,1.574):post(cobalt,31.18,z,y,y+.063,.247)
    post(ivory,31.18,z,1.668,1.761,.088)
    # Tool chest, stacked drawers and a wall-mounted replacement wheel.
    # Dropped below the rear window sill to preserve the sightline.
    z=2.1875
    part(steel,31.739,.732,z,.316,1.334,1.178)
    part(scarlet,30.899,.469,z,.601,.809,1.176)
    for row in range(3):
        y=.219+row*.242
        part('a60e1b',30.582,y,z,.049,.214,1.088)
        part(steel,30.534,y+.036,z,.056,.055,.545)
    part(steel,30.899,.926,z,.665,.105,1.209)
    part(ink,31.392,1.2,z,.132,2.14,1.166)
    axle(tire,31.352,z,1.581,.474,.315)
    axle(steel,31.037,z,1.581,.27,.031)
    axle(ink,31.006,z,1.581,.213,.026)
    axle(ivory,30.98,z,1.581,.126,.042)
    for j in range(5):
        a=2*pi*j/5
        axle(steel,30.98,z+.166*cos(a),1.581+.166*sin(a),.027,.014)
    # Service oils visible over the red worktop in the side window.
    part(steel,31.6,1.453,z,.433,.106,1.152)
    for j,c in enumerate((cobalt,scarlet,green)):
        u=z+.329*(j-1)
        post(c,31.636,u,1.506,1.869,.126)
        post(ivory,31.636,u,1.869,1.953,.065)
service_lobby()
# Island landscaping and rock strata. Place overhangs on the taller faces only.
group('cliff')
t,c,v,ix,m=g['isle_hi'][8]
for a in v[ix.reshape(-1,3)]:
    n=norm(np.cross(a[1]-a[0],a[2]-a[0]))
    if abs(n[1])>.35 or np.ptp(a[:,1])<3:continue
    p=a.mean(0)
    if p[1]<1.4 or np.linalg.norm(a[1]-a[0])<1.6:continue
    axis=norm(np.cross(Y,n));mat=np.array([axis,Y,np.cross(axis,Y)])
    if abs(p[0])<42 and p[2]<-25 and p[1]<2.1:continue
    count=min(8,max(2,round(np.ptp(a@axis)*.43/.3125)))
    group('ridge'+str(int(p[0]/48))+':'+str(int(p[2]/48)),p,mat)
    # Local +Z points out of the cliff. Give overhanging faces more
    # clearance and mount the socket on the exposed row of the shelf.
    offset=.06+.43*max(0.,-n[1]/np.linalg.norm(n[[0,2]]))
    box(rng.choice(['986445','a87350','83583c']),(0,0,offset),(count*.3125-.006,.375,.619),kind=17)
    box('c58c5a',(.15625,.25,offset),((count-1)*.3125-.006,.125,.619),kind=17)
    planted=rng.random()<.46 and not titleLawn(p[0],p[2])
    for j in range(count-1):
        base=((j+1.5-count*.5)*.3125,.3125,offset+.15625)
        if planted and j==(count-1)//2:grassPiece(base,wall=True)
        else:stud('bf8d61',base,.093,N=12)


from townpark import furnish
furnish()
