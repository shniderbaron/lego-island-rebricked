"""Molded coastal craft and their riders. +X points toward each bow."""
from math import cos,sin,pi
import numpy as np
from PIL import Image, ImageDraw
from cast import G, matrix, rest, wave, sit, look, track

RED='db1521'
DEEP='bb101b'
YELLOW='ffce13'
BLUE='1475c8'
WHITE='fffdf4'
UNIT=.3125

def _decal(name,panels,img,paint='fleetprint'):
    """UVs live on the shell itself so that prints stay fixed at oblique angles."""
    vertices=[];indices=[]
    for pts,uv,normal in panels:
        p=np.array(pts)
        n=np.cross(p[1]-p[0],p[2]-p[0])
        if np.dot(normal,n)<0:
            p=p[::-1];uv=uv[::-1];n=-n
        n=n/np.linalg.norm(n)
        idx=len(vertices)
        indices.extend(idx+i for i in [0,1,2,0,2,3])
        vertices.extend(tuple(a)+tuple(n)+tuple(b) for a,b in zip(p,uv))
    tex=(*img.size,img.tobytes())
    G['~'+name].append((paint,bytes([255]*4),np.array(vertices),np.array(indices),matrix(),tex))

def _face(c,points,normal):
    from scenery import emit
    q=np.asarray(points)
    if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),normal)<0:q=q[::-1]
    emit(c,q[[0,1,2,0,2,3]] if len(q)==4 else q)

def _mask():
    # Draft the print in a side elevation of the hull. The motif is mirrored
    # at the keel midpoint, with the same upright mask on both sides.
    scale=1536
    img=Image.new('RGBA',(scale*9//4,scale),'#'+RED)
    d=ImageDraw.Draw(img)
    navy='#15396b';blue='#265692';gold='#ffcb3f';white='#fffef7'
    def xy(x,y):return (round(scale*x),round(scale*(.97-y)))
    def disk(center,rx,ry,ink):
        x,y=center
        d.ellipse((x-rx,y-ry,x+rx,y+ry),ink)
    # Zigzag tapers to a point at the center. Gold dots alternate above and
    # below the blue stripe. Both strokes run under the mask.
    stripe=[(.525,.039),(.909,.203),(1.13,.111),(1.356,.206),(1.548,.137),(1.776,.402)]
    for ink,size in ((gold,.054),(navy,.025)):
        upper=[xy(x,y+size) for x,y in stripe[1:]]
        lower=[xy(x,y-size) for x,y in stripe[1:]]
        d.polygon([xy(*stripe[0]),*upper,*lower[::-1]],ink)
    for x,y in ((.91,.070),(1.13,.249),(1.35,.074),(1.55,.267),(1.686,.115)):
        disk(xy(x,y),.032*scale,.032*scale,gold)

    # The original stamp is about 42 x 65 design units. Draw the two
    # halves from the same paths so the fine curls stay symmetric.
    unit=.0082
    def mark(x,y):return xy(1.866+unit*x,.034+unit*(65-y))
    def oval(x,y,w,h,ink):
        disk(mark(x,y),round(w*unit*scale),round(h*unit*scale),ink)
    def curve(a,b,c,e):
        return [(1-t)**3*np.array(a)+3*t*(1-t)**2*np.array(b)
                +3*t*t*(1-t)*np.array(c)+t**3*np.array(e)
                for t in np.linspace(0.,1.,19)]
    def poly(points,ink):
        d.polygon([mark(side*x,y) for x,y in points],ink)
    def stroke(points,ink,width):
        d.line([mark(side*x,y) for x,y in points],ink,width=round(scale*unit*width),joint='curve')
    oval(0,21,20.8,20.8,blue)
    oval(0,21,19.9,19.9,navy)
    oval(0,45,16.3,19.9,navy)
    for side in (-1,1):
        # White ear with a hooked lower return.
        poly(curve((13.7,10),(20,14),(20,22),(18,26))
             +curve((18,26),(16,20),(12.6,25),(15,29))
             +curve((15,29),(14.8,31),(13,32),(12,33))
             +curve((12,33),(12,27),(9.5,26),(7,24))
             +curve((7,24),(14,22),(11,12),(13.7,10)),white)
        # Gold spear, swept crest, and inward temple scrolls.
        poly(curve((1,12),(3,8),(5,5.5),(10,6.5))
             +curve((10,6.5),(7,8),(7,11),(11,14))
             +curve((11,14),(7,12),(5,12),(2,14)),gold)
        stroke(curve((2,13),(4,10),(5,9),(9,7.2)),navy,1.)
        stroke(curve((2,18),(5,10),(15,16),(8,20))
               +curve((8,20),(4,22),(2.8,16),(7,17))
               +curve((7,17),(9,17),(9,19.5),(6.7,19)),gold,1.4)
        poly([(0,2.6),(2.5,6.5),(1,12.5),(.6,18),(0,18)],gold)
        poly([(0,5),(.45,8),(0,14)],navy)
        # White forehead and two fine, concentric eye curls.
        poly([(0,19),(3.6,20.8),(2,23),(3.1,26),(0,28)],white)
        stroke(curve((1.7,36),(-1.7,23),(12.8,22),(10.2,34.6))
               +curve((10.2,34.6),(9.7,37),(9,38),(8,38.8)),white,1.3)
        stroke(curve((2,34.8),(1,27.8),(8.8,27.5),(8.2,34.3))
               +curve((8.2,34.3),(7.2,38.4),(2,37.1),(4,33.2))
               +curve((4,33.2),(5,31.3),(7.3,33),(6,34.6)),white,1.35)
        # Three gold pendants at the foot of the mask.
        poly(curve((6.2,54),(9.1,55),(9.9,59),(7.6,60.8))
             +curve((7.6,60.8),(4,59),(3.9,56),(6.2,54)),gold)
    oval(0,39.8,4.15,2.6,white)
    oval(0,44,10.4,5.4,white)
    oval(0,46,8.3,5.3,white)
    oval(0,46.7,2,2.25,navy)
    oval(0,58.6,2.1,3.8,gold)
    return img.resize((1152,512),Image.Resampling.LANCZOS)

def _hull(name,canoe):
    from scenery import stud,spindle,I,box,cylinder
    # Each section wraps from keel through the rounded gunwale to the open
    # footwell. Canoe stems rise in a continuous sweep at both ends.
    if canoe:
        end=[(.74,.62,.004),(1.06,.602,.017),(1.30,.565,.044),(1.53,.504,.096),
             (1.73,.427,.18),(1.89,.345,.30),(2.04,.243,.446),(2.13,.157,.515),
             (2.195,.093,.503),(2.23,.059,.453)]
        sections=[(-x,w,h) for x,w,h in end[::-1]]+[(0,.625,0)]+end
    else:
        sections=[(-1.54,.52,0),(-1.532,.553,0),(-1.51,.59,0),(-1.473,.612,0),
                  (-1.431,.625,0),(.734,.625,0),(.86,.611,.004),(1.03,.561,.013),
                  (1.20,.483,.028),(1.366,.375,.052),(1.482,.245,.078),
                  (1.542,.16,.091),(1.56,.085,.094)]
    prints=[]
    for sign in [-1,1]:
        prev=None
        for x,w,h in sections:
            top=(.428 if canoe else .369)+h
            floor=.052+(max(0.,abs(x)-1.21)*.155 if canoe else 0)
            def point(y,z):return (x,y,sign*z)
            row=[point(-.143,0),point(-.143,w*.708),point(-.109,w*.85),
                 point(-.021,w*.929),point(top-.035,w),point(top-.010,w-.006),
                 point(top,w-.021),point(top,w-.048),point(top-.015,w-.061),
                 point(floor+.031,max(0,w*.86-.043)),point(floor,max(0,w*.86-.077)),
                 point(floor,0)]
            if prev is not None:
                for j in range(len(row)-1):
                    a,b,e,f=prev[j],row[j],row[j+1],prev[j+1]
                    if (a==f and b==e):continue
                    if j==3 and canoe:
                        # Anchor the ink to actual hull height. Stretching
                        # the same V range from keel to rising gunwale used
                        # to shear the mask into a diagonal at both stems.
                        quad=[a,b,e,f]
                        uv=[(abs(p[0])/2.25, .97-p[1]) for p in quad]
                        prints.append((quad,uv,(0,0,sign)))
                    else:
                        # Cross-section order follows the outside then the inner wall.
                        from scenery import emit
                        poly=np.array([a,b,e,f])
                        if sign<0:poly=poly[::-1]
                        emit(DEEP if j in [0,1,8,9] else RED,poly[[0,1,2,0,2,3]])
            prev=row
        # Solid stem caps close the ends. The inner return slopes to the deck.
        for k in [0,-1]:
            x,w,h=sections[k];top=(.428 if canoe else .369)+h
            front=1 if k==-1 else -1
            t=[(x,-.143,0),(x,-.143,sign*w*.708),(x,-.109,sign*w*.85),(x,-.021,sign*w*.929),
               (x,top-.035,sign*w),(x,top,sign*(w-.021)),(x,top,0)]
            for j in range(1,len(t)-1):_face(RED,[t[0],t[j],t[j+1]],(front,0,0))
            if not canoe and k==0:
                box(RED,(x+.036,.19,sign*.25),(.073,.354,.504))
            elif canoe:
                u=x-front*.09
                _face(RED,[(u,.188,0),(u,.188,.090*sign),(x,top,.037*sign),(x,top,0)],(-front,0,0))
            else:box(RED,(x-.049,.236,sign*.038),(.093,.438,.076))
    if canoe:
        # Optional private reference. Map original photo texels on the GPU,
        # keeping them independent of the procedural stripe and hull mesh.
        import os
        from pathlib import Path
        source=Path(os.environ.get('ISLAND_CANOE','reference/Canoe decal.png'))
        if source.is_file():
            with Image.open(source) as sheet:
                assert sheet.size==(960,449)
                _decal(name,prints,sheet.convert('RGBA'),'canoeInk')
        else:_decal(name,prints,_mask())
    for i in (range(-4,4) if canoe else range(-4,3)):
        for s in [-1,1]:
            x=(i+.5)*UNIT
            stud(RED,(x,.052,.15625*s),.094,N=16)
    if not canoe:
        # Towing eye, plus the two small oar clips cast into the molding.
        spindle(RED,np.array([1.605,.27,0]),I,[(0,.048),(0,.108),(.063,.108),(.075,.094),(.075,.048),(0,.048)],20)
        for s in (-1,1):
            box(RED,(-.21,.415,.586*s),(.091,.143,.069))
            cylinder(RED,(-.263,.487,.586*s),(-.147,.487,.586*s),.041,N=12)

def _raft():
    from scenery import box, spindle, I, stud, cylinder
    # A single continuous chamfered pontoon follows an eight-sided outline.
    loop=np.array([[-1.35,-.455],[-1.245,-.593],[.702,-.593],[1.332,-.205],
                   [1.332,.205],[.702,.593],[-1.245,.593],[-1.35,.455]])
    delta=np.roll(loop,-1,axis=0)-loop
    nv=delta[:,[1,0]]*[1,-1];nv/=np.linalg.norm(nv,axis=1)[:,None]
    offsets=nv+np.roll(nv,1,axis=0)
    offsets/=np.sum(offsets*nv,axis=1)[:,None]
    rings=[]
    for v,a in enumerate(np.arange(20)*2*pi/20):
        p=loop+offsets*(.19*cos(a))
        rings.append(np.column_stack((p[:,0],np.full(8,.124+.196*sin(a)),p[:,1])))
    for ring,prev in zip(rings,rings[-1:]+rings[:-1]):
        for j in range(8):
            v=ring[j]-prev[j];u=ring[j]-ring[j-1]
            _face(YELLOW,[prev[j-1],ring[j-1],ring[j],prev[j]],np.cross(v,u))
    # Studded inset floor with a narrow raised rib along the tubes.
    box(YELLOW,(-.219,-.023,0),(2.118,.163,1.11))
    for s in [-1,1]:
        _face(YELLOW,[(.764,.059,0),(.764,.059,s*.511),(1.32,.059,s*.163),(1.32,.059,0)],(0,1,0))
        for x in [-.73,.37]:
            box(YELLOW,(x,.118,.789*s),(.151,.175,.058))
            cylinder(YELLOW,(x-.102,.147,.838*s),(x+.102,.147,.838*s),.047,N=14)
        box(YELLOW,(-.158,.304,.601*s),(.625,.093,.344))
        for x in [-.315,-.001]:stud(YELLOW,(x,.350,s*.601),N=16)
    for j in range(-3,3):
        for s in (-1,1):stud(YELLOW,((j+.5)*UNIT-.156,.057,s*.15625),N=16)
    for x,z in [(1.32,0),(-1.333,-.313),(-1.333,.313)]:
        box(YELLOW,(x,.275,z),(.296,.138,.30))
        spindle(YELLOW,np.array([x,.338,z]),I,[(0,.095),(.058,.095),(.067,.087),(.067,.057),(-.006,.057)],20)
    for s in [-1,1]:
        cylinder(YELLOW,(-1.44,.143,.506*s),(-1.647,.144,.506*s),.132,.055,N=16)

def _film(blue):
    # Color printing follows the physical film. The clear window below the boom
    # is independent mesh geometry in the engine's transparent pass.
    im=Image.new('RGBA',(768,1152),'#fffdf5')
    d=ImageDraw.Draw(im)
    blueink='#0960b7'
    if blue:
        # Two swept sails rise from a single broad blue chevron.
        d.polygon([(14,749),(223,448),(746,690),(728,805),(240,550)],blueink)
        d.polygon([(311,497),(362,431),(389,339),(394,243),(377,171),
                   (408,221),(437,295),(463,405),(472,550)],blueink)
        d.polygon([(207,398),(257,356),(290,289),(293,211),(268,125),
                   (326,202),(351,281),(347,364),(319,434),(298,458)],'#df1523')
    else:
        x,y=301,389
        for r,col in [(90,blueink),(77,'#fffdf8'),(69,blueink)]:
            d.ellipse((x-r,y-r,x+r,y+r),col)
        d.polygon([(x-44,y+5),(x+2,y-53),(x-6,y+5)],'white')
        d.polygon([(x+9,y-44),(x+35,y+5),(x+7,y+5)],'white')
        for k in [19,35]:
            d.line([(x+i,y+k+int(5*sin(i*.103))) for i in range(-46,47)],'white',width=8)
        for a,b in [(616,634),(645,650)]:d.rectangle((0,a,768,b),'#9aabb6')
    return im.resize((384,576),Image.Resampling.LANCZOS)

def _sailboard(name,blue):
    from scenery import cylinder,spindle,I,stud
    c=BLUE if blue else WHITE
    # Rounded planform with a slight rocker at the bow.
    rings=[]
    t=np.arange(48)*pi/24
    for scale,h in [(.02,-.119),(.735,-.112),(.946,-.069),(.991,-.032),
                    (1.,.015),(.993,.062),(.968,.089),(.89,.107),(.024,.107)]:
        x=1.61*scale*np.sign(np.cos(t))*np.abs(np.cos(t))**.79
        z=.463*scale*np.sign(np.sin(t))*np.abs(np.sin(t))**.83
        y=h+.115*np.maximum(0,x-1.025)**2
        rings.append(np.stack([x,y,z],axis=1))
    from scenery import emit
    for i,(ring,prev) in enumerate(zip(rings[1:],rings)):
        for j in range(len(t)):
            emit(c,[prev[j-1],ring[j-1],ring[j],prev[j-1],ring[j],prev[j]])
    for k in (0,-1):
        for j in range(len(t)):
            _face(c,[(0,rings[k][0,1],0),rings[k][j-1],rings[k][j]],(0,-1 if k==0 else 1,0))
    for x in (-.456,-.143):
        stud(c,(x,.107,.233),N=16)
    # Mast, heel, reinforced bolt rope and three-quarter oval hand rail.
    ink='0c59a6' if blue else 'e5e4d4'
    def mast(y):return .855-.375*(y-.18)
    plane=-.246
    spindle('384458',np.array([mast(.203),.105,plane]),I,[(0,.123),(.062,.122),(.092,.086),(.193,.065),(.199,0)],20)
    cylinder(ink,(mast(.21),.21,plane),(mast(3.759),3.759,plane),.050,.038,N=20)
    cylinder(c,(mast(3.759),3.759,plane),(mast(3.784),3.784,plane),.039,.032,N=20)
    # Both surfaces share the same outline, with a narrow binding at the edge.
    levels=[(.401,-1.248),(.421,-1.311),(.461,-1.352),(.549,-1.36),(.735,-1.341),
            (1.29,-1.298),(1.54,-1.27),(1.86,-1.23),(2.16,-1.18),(2.53,-1.085),
            (2.84,-.986),(3.221,-.85),(3.55,-.715),(3.719,-.61),(3.754,-.549)]
    panels=[]
    def filmPoint(x,y):return (x,y,plane)
    def uv(a):return ((a[0]+1.42)/2.35,(3.824-a[1])/3.53)
    def patch(poly):
        for s in [-1,1]:
            panels.append(([(x,y,z+s*.006) for x,y,z in poly],[uv(p) for p in poly],(0,0,s)))
    def strip(a,b,w=.02,col=ink):
        cylinder(col,a,b,w,N=10)
    previous=None
    for y,left in levels:
        right=mast(y)
        a,b,c1,d=[filmPoint(x,y) for x in [left,left+.176,right-.179,right]]
        if previous is not None:
            prev=previous
            # Split every row on the window's two rails, keeping the clear
            # plastic coplanar with the printed skin without double drawing.
            patch([prev[0],prev[1],b,a])
            patch([prev[2],prev[3],d,c1])
            strip(prev[0],a,.024)
            if .549<y<=1.54:
                from scenery import panel
                panel('74d9ff',prev[1],prev[2],c1,b,both=True)
                strip(prev[1],b,.015,'b6bfc5');strip(prev[2],c1,.015,'b6bfc5')
            else:patch([prev[1],prev[2],c1,b])
        if y in (.549,1.54):strip(b,c1,.014,'b6bfc5')
        if y in (.401,3.754):strip(a,d,.023)
        previous=a,b,c1,d
    _decal(name,panels,_film(blue))
    y=1.124
    for side in [-1,1]:
        for a,b in zip([(mast(y),plane),(.23,plane+side*.113),(-.82,plane+side*.113)],
                       [(.23,plane+side*.113),(-.82,plane+side*.113),(-1.305,plane)]):
            cylinder('d9d8c7',(a[0],y,a[1]),(b[0],y,b[1]),.033,N=12)

def _clubshirt(col):
    # A small sun, palms and waves printed on the backs of the beach shirts.
    img=Image.new('RGBA',(256,256),'#'+col.hex()[:6])
    d=ImageDraw.Draw(img)
    ink='#153a63';sky='#25b4dc';cream='#fffce4';sun='#ffce17'
    for r,c in [(82,ink),(77,cream),(69,sky)]:
        d.ellipse((128-r,126-r,128+r,126+r),c)
    d.ellipse((113,81,174,142),sun)
    d.polygon([(67,153),(112,142),(147,148),(164,157),(123,178),(82,176)],cream)
    d.line([(120,152),(118,131),(111,111),(102,97)],ink,9)
    for x,y in [(64,98),(71,128),(94,130),(151,109),(137,77),(94,64)]:
        d.polygon([(102,99),((102+x)//2-3,(99+y)//2-12),(x,y),
                   ((102+x)//2+4,(99+y)//2),(102,104)],ink)
    for y,w in [(159,57),(171,46),(183,31)]:
        d.line([(128+i,y+round(4*sin(i*.13))) for i in range(-w,w)],ink,6)
    return (128,128,img.resize((128,128),Image.Resampling.LANCZOS).tobytes())

def _crew(variant):
    # Preserve each original swimmer's shirt UVs. The hip piece provides the
    # contrast band of a swimsuit while arms and legs use minifigure yellow.
    torso,hair,face,belt,tint=[
        (9,9,9,'cb1021','812f1e'),(10,43,10,'125ac0','171c26'),
        (42,12,12,'0a539e','492516'),(43,44,43,'008878','8a3d1f'),
        (45,45,45,'d31d2a','efaa1e'),(44,10,10,'00958d','c81a22'),
        (42,45,42,'e73335','2a2022'),(10,15,13,'114499','633219')
    ][variant%8]
    keys=[]
    for part in range(10):
        key=f'~fleetCrew{variant%8}_{part}'
        keys.append(key)
        if key in G:continue
        original={1:hair,3:face}.get(part,torso)
        for layer,(paint,col,v,ix,m,img) in enumerate(G[f'@{original:02}_{part:02}']):
            if not paint:
                color=({1:tint,2:belt}.get(part) or ('ffb900' if part>=4 else None))
                if color:col=bytes.fromhex(('a87a00' if part>=8 and layer else color)+'ff')
            if part==0 and not paint:
                # Reuse the actual back triangles as a separate print surface.
                # Their shoulder vertices originally share side-wall normals.
                triangles=ix.reshape(-1,3)
                back=(v[triangles,2]>.14).all(axis=1)
                if back.any():
                    ids,rebuild=np.unique(triangles[back],return_inverse=True)
                    vv=v[ids].copy()
                    vv[:,3:6]=(0,0,1)
                    vv[:,6]=.5+vv[:,0]/.58
                    vv[:,7]=(.651-vv[:,1])/.50
                    G[key].append(('coastclub',bytes([255]*4),vv,rebuild.ravel(),m,_clubshirt(col)))
                    ix=triangles[~back].ravel()
                    if not len(ix):continue
            G[key].append((paint,col,v,ix,m,img))
    return keys

def _passengers(kind,k):
    # Pose origins are the soles, with a .31-unit offset for seated figures.
    # Swimmers rest on the crowns of the deck studs, not inside the molding.
    if kind in ('blue','white'):
        return [(-.30,.135,.253,0,'sail')]
    if kind=='canoe':
        return [(-.78,-.201,0,pi*.5,'sit'),(.63,-.201,0,pi*.5,'wave')]
    if kind=='dinghy':
        return [(-.78,-.201,0,pi*.5,'sit'),(.47,.084,0,pi*.85,'stand')] if k%2==0 else [(-.47,-.201,0,pi*.50,'wave')]
    return [(-.62,-.195,0,pi*.51,'wave'),(.36,-.195,0,pi*1.13,'sit')]

def _figure(pose,t):
    p=rest.copy()
    if pose=='sail':
        wave(p,0,1.76);wave(p,1,1.75)
        look(p,1.51+.206*sin(t),.031*sin(2*t))
    else:
        if pose!='stand':sit(p)
        look(p,.61+.38*sin(t),-.029+.075*sin(2*t+.13))
        wave(p,0,.612+.147*sin(2*t-.22))
        if pose in ('wave','stand'):
            excited=(.5+.5*sin(t+.44))**2
            wave(p,1,.9+excited*(1.70+.32*sin(t*6.)))
        else:wave(p,1,.68+.16*sin(t+.22))
    return p

def drift(k,x,z,yaw,size):
    # One smooth tidal circuit, mostly along the keel. The bob,
    # heel and crew use whole cycles over the same period, so neither
    # position nor angular velocity jumps at the wrap.
    coastal=abs(x)<40. and -75.<z<-60.
    phase=k*1.793
    duration=(17.75 if coastal else 23.75)+(k*3.67)%5.85
    reach=(.52 if coastal else 1.54)*(.93+.13*cos(phase))
    u=np.linspace(0.,2*pi,193)
    a=u+phase
    fore=reach*np.cos(a)
    beam=reach*(.41+.065*sin(phase))*np.sin(a)*(-1 if k%2 else 1)
    swell=(6 if coastal else 8)*u+phase
    motion=np.stack([matrix(x+f*cos(yaw)-b*sin(yaw),-1.875+size*(.024+.025*sin(w)),
                            z+f*sin(yaw)+b*cos(yaw),
                            yaw+.097*sin(v+.35)+.024*sin(w*.5+phase),
                            rx=.036*sin(w-.7),rz=.017*sin(1.5*w+phase),s=size)
                     for f,b,v,w in zip(fore,beam,a,swell)])
    return duration,u,motion

def fleet(parts3,placements):
    """Each tuple holds type, x, z, yaw in radians, optional scale and costume."""
    created=set()
    for k,(kind,x,z,yaw,*options) in enumerate(placements):
        if kind not in ('blue','white','canoe','dinghy','raft'):raise ValueError(kind)
        size=options[0] if options else 1.
        variant=options[1] if len(options)>1 else k
        name='fleet'+kind
        if kind not in created:
            def create(*unused):
                if kind=='raft':_raft()
                elif kind in ('blue','white'):_sailboard(name,kind=='blue')
                else:_hull(name,kind=='canoe')
            parts3(name,create)
            # The general spindle helper emits a pair of triangles for every
            # quad including the zero-radius caps. Drop their collapsed halves.
            for i,(paint,col,v,ix,m,img) in enumerate(G['~'+name]):
                if paint:continue
                v=v[np.sum(v[:,3:6]**2,axis=1)>.9]
                assert len(v)%3==0
                G['~'+name][i]=(paint,col,v,np.arange(len(v)),m,img)
            created.add(kind)
        # Hull and pose samples share a clock and transform, so no independent
        # floating feet can appear when the boat rolls or its bow lifts.
        duration,t,root=drift(k,x,z,yaw,size)
        phase=k*1.793
        track('~'+name,root,0,duration,8)
        for j,(bx,by,bz,face,action) in enumerate(_passengers(kind,variant)):
            keys=_crew(variant+j*3)
            local=matrix(bx,by,bz,face)
            cycles=round(duration/6.95)
            poses=np.stack([_figure(action,cycles*u+phase+j*2.72) for u in t])@local@root[:,None,:,:]
            for i,key in enumerate(keys):track(key,poses[:,i],0,duration,8)

