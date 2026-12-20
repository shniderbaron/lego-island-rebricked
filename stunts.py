"""Piecewise house assembly, foliage gag and rolling wheels for the intro."""
from cast import *
import random

def grounded(actor):
    # Sample the actual moulded feet, including toe projection as a leg
    # swings. Correct the root, leaving hands and their props registered.
    feet=[np.unique(np.vstack([v[:,:3] for _,_,v,_,_,_ in G[f'@{actor:02}_{i:02}']]),axis=0)
          for i in (8,9)]
    def plant(p,x,floor,z,yaw):
        y=min(np.min(v@a[:3,1])+a[3,1] for v,a in zip(feet,p[8:10]))
        return p@matrix(x,floor-y,z,yaw)
    return plant

def separate(item):
    # Subdivide the original triangles, preserving the local UVs and normals
    # at the cut lines. The surfaces join exactly at touchdown.
    paint,c,v,ix,m,img=item
    if not len(ix):return
    import collections
    bins=collections.defaultdict(list)
    def clip(poly,k,h,sign):
        u=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            A=sign*(a[k]-h);B=sign*(b[k]-h)
            if A>=0:u.append(a)
            if (A>0>B) or (A<0<B):u.append(a+(b-a)*A/(A-B))
        return u
    def tile(poly,k):
        if len(poly)<3:return
        if k==3:
            center=np.array(poly)[:,:3].mean(0)
            j=tuple(np.floor((center+[.12,.01,.25])/[1.64,.82,1.64]).astype(int))
            for i in range(1,len(poly)-1):bins[j].extend([poly[0],poly[i],poly[i+1]])
            return
        w=[1.64,.82,1.64][k];off=[.12,.01,.25][k]
        minimum=min(p[k] for p in poly)
        maximum=max(p[k] for p in poly)
        h=(np.floor((minimum+off)/w)+1)*w-off
        while h<maximum-.00001:
            if h>minimum+.00001:
                tile(clip(poly,k,h,-1),k+1)
                poly=clip(poly,k,h,1)
            h+=w
        tile(poly,k+1)
    for tri in v[ix.reshape(-1,3)].astype(float):tile(list(tri),0)
    for key,data in bins.items():
        yield key,(paint,c,np.array(data),np.arange(len(data)),m,img)

def assembly(n,l,h,tm,room=None):
    import collections
    from shopWindows import garden_leaf,garden_door
    rnd=random.Random(628+len(n))
    base=G[n][0][4];pieces=collections.defaultdict(list)
    for item in G[n]:
        if n=='haus1':item=garden_leaf(item)
        for k,group in separate(item):pieces[k].append(group)
    keys=sorted(pieces,key=lambda k:k[1]+rnd.uniform(-1,1))
    from shopWindows import attached,wall_returns
    fittings=attached(room,keys)
    for j,coord in enumerate(keys):
        section=pieces[coord]
        key='~drop'+n+str(j);G[key]=section
        center=np.vstack([p[2][:,:3] for p in section]).mean(0)
        # Add the furnishings *after* calculating the pivot. Leave the
        # original arrival order, landing times and random seed unchanged.
        if room is not None:section.extend(wall_returns(section))
        section.extend(fittings.get(coord,()))
        t1=l+.95+(h-l-1.26)*(j+.5)/len(keys)
        t0=t1-rnd.uniform(.79,1.27)
        dx,dz=rnd.uniform(-2.,2.),rnd.uniform(-2.,2.)
        dy=rnd.uniform(5.7,9.8);yaw,roll=rnd.uniform(-1,1),rnd.uniform(-.4,.4)
        def move(t):
            u=np.clip((t-t0)/(t1-t0),0,1); f=1-u*u
            bounce=max(0.,1-abs((t-t1-.071)/.071))
            return (matrix(*-center)@matrix(*center,yaw=yaw*f*f,rz=roll*f)@base@
                    matrix(dx*f*f,dy*f+.067*bounce*bounce,dz*f*f))
        # The part starts small at the edge of the flight path.
        ts=tm(t0,t1+.18,48)
        def ramp(t):
            pose=move(t)
            if t<t0+.138:
                s=max(.0001,(t-t0)/.138)
                pose=matrix(*-center)@matrix(*center,s=s)@pose
            return pose
        track(key,[ramp(t) for t in ts],t0,t1+.18)
        track(key,base,t1+.18,100)
        if n=='haus1' and coord==(-1,1,-1):
            # The door lands on its frame with the first floor. It has one
            # continuous track from landing through the gardener's exit.
            key='~gardenDoor'
            G[key]=garden_door()
            track(key,[ramp(t) for t in ts],t0,t1+.18)
            hinge=np.array([-2.126,0.,-1.87])
            def swing(t):
                def ease(a,b):
                    u=np.clip((t-a)/(b-a),0,1)
                    return u*u*(3-2*u)
                angle=-1.72*(ease(16.34,16.695)-ease(17.24,17.89))
                return matrix(*-hinge)@matrix(*hinge,yaw=angle)@base
            track(key,[swing(t) for t in tm(t1+.18,17.9,60)],t1+.18,17.9)
            track(key,base,17.9,100)
    print(n,len(keys),'sections')

def detail_stunts(parts3,motion,act,E,ground,path):
    def flagtree(box,stud,cyl,bar):
        for j in range(8):
            cyl('6f3d22',(0,j*.31,0),(0,(j+1)*.31,0),.203,.179,12)
            cyl('4b291b',(0,j*.31,0),(0,j*.31+.05,0),.212,N=12)
        from scenery import palmCrown
        palmCrown(np.array([0.,2.48,0.]),.877)
    parts3('canopy',flagtree)
    def can(box,stud,cyl,bar):
        cyl('228850',(0,-.16,0),(0,.19,0),.201,N=16)
        bar('197947',(0,-.06,0),(.44,.07,-.12),.106)
        cyl('ffd347',(.415,.066,-.12),(.52,.085,-.12),.053,.099,N=12)
        bar('197947',(-.15,.15,0),(-.25,.29,0),.055);bar('197947',(-.25,.29,0),(.14,.23,0),.055)
    parts3('can',can)
    parts3('droplet',lambda b,s,c,r:b('64d2ff',(0,0,0),(.067,.074,.072)))
    # The four transients in the opening track mark the spring-loaded changes.
    x,z=-64.19,-43.44
    cues=[18.403,19.047,19.830,20.593]
    # Enter from the blind wall beside the bookcase. Follow the four-stud
    # doorway straight out, then turn around the open leaf on the lawn.
    enter=16.0 # The side wall has settled, hiding this mark from both cameras.
    approach=path((enter,-64.66,-39.10),(16.19,-63.82,-39.14),
                  (16.36,-63.369,-39.295),(16.56,-63.38,-39.458),
                  (16.80,-63.402,-39.968),(17.05,-63.44,-40.974),
                  (17.31,-64.05,-41.835),(17.77,-65.43,-42.785),
                  (18.02,-65.56,-42.96))
    clock=np.linspace(enter,18.02,203)
    stride=np.linalg.norm(np.diff([approach(t) for t in clock],axis=0),axis=1)
    distance=np.r_[0.,np.cumsum(stride)]
    plant=grounded(12)
    def facing(t):
        return (1.52*(1-E(t,16.03,16.39))-.946*E(t,16.92,17.44)
                +2.276*E(t,17.64,18.09))
    def gardener(t):
        # Step cadence follows distance travelled, including the slowdown
        # at the handle. Rotate only at the actual minifigure hip axles.
        phase=np.interp(t,clock,distance)*pi/.536
        walking=E(t,enter,16.09)*(1-E(t,17.74,18.02))
        swing=sin(phase)*walking
        p=rest.copy()
        for leg in (8,9):rotate(p,[leg],leg,rx=(-1)**leg*.65*swing)
        pour=E(t,17.78,18.28)-E(t,20.64,21.01)
        salute=E(t,20.81,21.16)-E(t,21.48,21.95)
        carry=E(t,16.56,16.82)-E(t,17.62,18.01)
        wave(p,0,.76-.99*(1-E(t,16,16.24))+.43*carry+1.03*pour+.10*pour*sin(8*t))
        rotate(p,[4,6],4,yaw=.18*(E(t,16.45,16.68)-E(t,17,17.48)))
        reach=E(t,16.12,16.36)-E(t,16.47,16.79)
        wave(p,1,.14+.21*pour+2.24*salute+1.24*reach+.48*swing*(1-reach))
        look(p,.18*sin(5*t),-.17*pour+.73*E(t,19.5,20.94))
        gx,gz=approach(t)
        floor=ground(gx,gz)+.0845*(1-E(t,16.81,17.005))+.056*(1-E(t,16.67,16.82))
        return plant(p,gx,floor,gz,facing(t)-.33*salute)
    # White blouse, blue legs and black hair like the gardener in the disc film.
    lady=np.array([gardener(t) for t in np.linspace(enter,28,721)])
    # Blue bib and two yellow buttons on the gardener's white shirt.
    bib=Image.new('RGBA',(256,256),'#f9fbff')
    pen=ImageDraw.Draw(bib)
    for u in [35,189]:
        pen.rectangle((u,0,u+31,128),'#02569f')
        pen.ellipse((u+4,79,u+27,102),'#ffcb1a','#103269',3)
    pen.rectangle((35,104,220,256),'#02569f')
    pen.rectangle((0,192,255,256),'#034989')
    pen.rounded_rectangle((89,135,165,193),9,'#0e6cb3','#133969',3)
    G['~bib']=[(p,c,v,i,m,(256,256,bib.tobytes()) if p else img) for p,c,v,i,m,img in G['@12_00']]
    for j in range(10):
        key='@12_%02d'%j
        if j==0:key='~bib'
        if j==1:
            G['~gardenHair']=[(p,bytes.fromhex('211b1cff'),v,i,m,img) for p,c,v,i,m,img in G[key]]
            key='~gardenHair'
        track(key,lady[:,j],enter,28)
    def flowerpot(t):
        anchor=(np.array([0.,-.152,-.01,1.])@gardener(t)[6])[:3]
        tilt=E(t,17.86,18.26)-E(t,20.58,20.89)
        stroll=1-E(t,17.64,18.09)
        return matrix(.145,-.274,0)@matrix(
            *anchor,yaw=-.11+(facing(t)+.11)*stroll,rz=-.13-.48*tilt+.057*sin(10*t))
    motion('can',enter,28,flowerpot,60)
    for j in range(13):
        # A separate track per drop avoids streaks as the stream loops.
        for k in range(6):
            begin=18.03+.445*(k+j/13)
            if begin>20.63:continue
            tip=(np.array([.52,.085,-.12,1.])@flowerpot(begin))[:3]
            def drop(t):
                f=(t-begin)/.37
                return matrix(*(tip+np.array([.53*f,.14*f-(tip[1]-7.13)*f*f,.11*f*sin(4*j)])),
                              rz=2*f,s=.9-.6*E(f,.85,1))
            motion('droplet',begin,begin+.37,drop,42)
    def wildflowers(box,stud,cyl,bar):
        for j in range(3):
            a=j*2*pi/3
            bar('078437',(0,.035,0),(.15*cos(a),.136,.15*sin(a)),.078,.045)
        cyl('14832d',(0,0,0),(0,.263,0),.039,N=12)
        for j in range(5):
            a=2*pi*j/5
            u=.094*cos(a);v=.094*sin(a)
            cyl('ffda00',(u,.231,v),(u,.288,v),.076,N=13)
        cyl('ff9900',(0,.26,0),(0,.314,0),.063,N=16)
    parts3('goldBloom',wildflowers)
    def bush(box,stud,cyl,bar):
        cyl('096127',(0,0,0),(0,.21,0),.24,.22,N=20)
        for j in range(21):
            a=j*2.4;r=.16+.42*(j/20)**.65
            direction=np.array([cos(a),0,sin(a)])
            h=1.48-1.22*r+.16*sin(j*4)
            col=['0b712b','13933c','188332'][j%3]
            mid=direction*r*.52+[0,h*.58,0];tip=direction*r+[0,h,0]
            cyl(col,direction*r*.25+[0,.06,0],mid,.069,.058,N=10)
            cyl(col,mid,tip,.058,.023,N=10)
    parts3('needleBush',bush)
    # Preserve two individual flowers until the first beat. Four more snap up around them.
    def growth(t,j):
        a=cues[j-1] if j else 0.
        b=cues[j] if j<4 else 101.
        return max(.002,(E(t,a-.012,a+.102)+.17*(E(t,a+.033,a+.108)-E(t,a+.11,a+.245)))*(1-E(t,b-.059,b+.037)))
    for j,(dx,dz) in enumerate([(-.14,.115),(.12,-.13),(-.36,-.15),(.39,.10),(-.06,-.395),(.07,.392)]):
        def flower(t):
            s=(growth(t,1) if j>=2 else 1+.2*E(t,18.4,18.49))*(1-E(t,19.008,19.092))
            return matrix(x+dx,7.035,z+dz,j,s=max(.002,s))
        motion('goldBloom',18.374 if j>=2 else 0,19.1,flower,50)
    motion('needleBush',19.03,19.89,lambda t:matrix(x,7.024,z,s=growth(t,2)),60)
    track('plant23',[matrix(x,7.02,z,s=.90*growth(t,3)) for t in np.linspace(19.81,20.66,52)],19.81,20.66)
    def bloom(t):
        scale=growth(t,4)
        return matrix(x,7.015,z,yaw=.13*sin(t*4.7)*scale,s=1.11*scale)
    motion('canopy',20.573,23.3,bloom,60)
    track('~canopy',bloom(23.3),23.3,100)
    def parrot(t):
        perch=[.33,.43,1.30,2.31,2.95]
        top=perch[0];hop=0.
        for j,cue in enumerate(cues):
            u=np.clip((t-cue+.082)/.398,0,1)
            top+=(perch[j+1]-perch[j])*E(u,.01,.57)
            hop+=4*u*(1-u)
        return matrix(x-.02+.129*hop,7+top+.263+.58*hop+.021*sin(9*t),z+.06+.076*hop,
                      .49+.55*sin(t*3),rx=-.21*hop,rz=.1*sin(t*5)+.32*hop,s=.72)
    motion('parot',0,29,parrot,60)
    bicycle()
    parts3('froth',lambda b,s,c,r:(b('f1fcff',(0,0,0),(.205,.131,.294)),s('ffffff',(0,.065,0),.055,N=9)))


def bicycle(controls=None):
    """One molded red bicycle for the collectible and both animated riders.

    X follows the axles, -Z points forward. Keep the native wheelbase, ground
    level and grip spacing. Wheels have independent pivots at their hubs.
    """
    from collections import defaultdict
    from scenery import aim, norm, X, Y, Z
    # The world copy remains one draw group. Only the rider needs the
    # front end in its own buffer, rotated about the inclined steering stem.
    frame=groups=defaultdict(list)
    steering=defaultdict(list) if controls else frame
    red,redShade,redLip='f31922','98101a','ff3630'
    black,silver,chrome='171820','b6c3ca','ecf3f4'

    # Each surface has a UV seam at the back of the part and indexed rings.
    # Use profile tangents for continuous normals through each rounded bevel.
    def surface(c,centers,radii,frames,N,closed=False):
        t=np.arange(N+1)*2*pi/N
        side=frames[:,0,:][:,None]*np.cos(t)[:,None]
        up=frames[:,2,:][:,None]*np.sin(t)[:,None]
        pts=centers[:,None]+side*radii[:,0,None,None]+up*radii[:,1,None,None]
        circle=-frames[:,0,:][:,None]*np.sin(t)[:,None]*radii[:,0,None,None]
        circle+=frames[:,2,:][:,None]*np.cos(t)[:,None]*radii[:,1,None,None]
        tangent=np.gradient(pts,axis=0)
        if closed:tangent[0]=tangent[-1]=pts[1]-pts[-2]
        n=np.cross(tangent,circle)
        n/=np.maximum(1.e-12,np.linalg.norm(n,axis=2,keepdims=True))
        uv=np.stack(np.meshgrid(t/(2*pi),np.linspace(0,1,len(pts))),axis=2)
        v=np.concatenate((pts,n,uv),axis=2).reshape(-1,8)
        j=np.arange(len(v)).reshape(-1,N+1)[:-1,:-1].reshape(-1,1)
        ix=(j+[0,N+1,N+2,0,N+2,1]).ravel()
        groups[c].append((v,ix))

    def lathe(c,p,axis,profile,N=26,stretch=1):
        z,r=np.asarray(profile).T
        frame=aim(axis)
        centers=np.asarray(p)+z[:,None]*frame[1]
        radii=np.maximum(.00002,np.stack((r*stretch,r),axis=1))
        if stretch!=1 and abs(frame[2,0])>abs(frame[0,0]):
            radii=radii[:,::-1]
        surface(c,centers,radii,np.repeat(frame[None],len(z),axis=0),N,profile[0]==profile[-1])

    def tube(c,a,b,r,rounding=.54,N=24,stretch=1):
        d=np.subtract(b,a)
        h=np.linalg.norm(d)
        e=min(rounding*r,h*.485)
        side=[(0,.0001),(0,r-e-.001)]
        side.extend((e-e*cos(t),r-e+e*sin(t)) for t in np.linspace(0,pi/2,5))
        side.append((min(h*.497,e+.001),r))
        lathe(c,a,d,side+[(h-u,v) for u,v in reversed(side)],N,stretch)

    def bend(c,guide,r,stretch=1):
        # A swept constant-section tube with parallel side walls. The saddle
        # needs a round inside curve, rather than straight segments at the hip.
        p=np.asarray(guide)
        direction=np.gradient(p,axis=0)
        frames=np.array([np.stack((X,norm(d),norm(np.cross(X,d)))) for d in direction])
        surface(c,p,np.tile([stretch*r,r],(len(p),1)),frames,24)

    def point(z,y,x=0):return np.array([x,y,z])
    def finish(name):
        G[name]=[]
        for color,subsets in groups.items():
            # Subtle mold grain on red ABS. Separate, wrapped rubber tread,
            # fluted lamp and brushed rim maps stay registered as wheels turn.
            w,h=(512,128) if color==black else (128,64)
            y,x=np.mgrid[:h,:w];u=x/w;v=y/h
            rng=np.random.default_rng(4234)
            value=.985+.006*rng.standard_normal((h,w))
            if color==black:
                cut=np.cos(2*pi*(56*u+1.65*np.abs(v-.5)))
                value=.88+.056*rng.standard_normal((h,w))
                value-=.29*(cut>.56)*(np.abs(v-.5)<.20)
                value+=.22*np.cos(v*pi*24)*(np.abs(v-.5)>.21)
            if color in (silver,chrome):
                value=.94+.046*np.cos(v*pi*15)+.021*np.sin(u*pi*12)
            if color=='ffca0e':value=.90+.096*np.cos(u*pi*32)
            img=np.full((h,w,4),255,dtype='uint8')
            img[:,:,:3]=np.clip(255*value[:,:,None],0,255)
            pts=[];indices=[];base=0
            for subset,ix in subsets:
                pts.append(subset);indices.append(ix+base);base+=len(subset)
            assert base<65536
            G[name].append(('cycle',bytes.fromhex(color+'ff'),np.vstack(pts),
                            np.concatenate(indices),matrix(),(w,h,img.tobytes())))
        groups.clear()

    # A sculpted U recess between the saddle deck and top tube. Breeches
    # sit just in front of the single hollow stud on the rear carrier.
    front,rear=-.665,.783
    crank=point(.012,.245)
    head=point(-.428,.902)
    back=point(.435,.799)
    tube(red,crank,head,.064)
    tube(red,crank,point(.155,.646),.055)
    tube(red,point(-.458,.921),point(-.067,.845),.065,.82)
    def cubic(a,b,c,d):
        t=np.linspace(0,1,17)[:,None]
        return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
    bend(red,np.vstack((cubic(point(-.121,.85),point(-.094,.694),point(-.018,.618),point(.123,.618)),
                        cubic(point(.123,.618),point(.326,.618),point(.353,.798),back)[1:])),.055,1.18)
    tube(red,point(.34,.796),point(.981,.796),.055,.82,26,2.19)
    lathe(red,point(.823,.841),Y,[(0,.097),(.059,.097),(.066,.093),(.068,.085),
          (.068,.065),(.065,.059),(.06,.057),(0,.057)],40)
    tube(redShade,point(.823,.849),point(.823,.852),.058,.05)
    # Handlebar curves back towards the grips. Add the socket and grooved
    # transparent-yellow headlight fitted to the reference's steering tube.
    groups=steering
    tube(red,point(-.504,.758),point(-.357,1.158),.068)
    tube(red,point(-.405,1.136),point(-.277,1.136),.067)
    for s in [-1,1]:
        tube(red,point(-.377,1.136,-.022*s),point(-.277,1.136,.518*s),.061,.88)
    lamp=point(-.439,.925)
    tube(red,point(-.422,.925),point(-.595,.925),.096,.23,36)
    tube('cb7404',lamp-.148*Z,lamp-.165*Z,.089,.09,32)
    lathe('ffca0e',lamp,-Z,[(.159,.006),(.159,.096),(.165,.102),
          (.207,.102),(.212,.098),(.214,.079),(.216,.071),(.265,.071),
          (.273,.065),(.274,.054),(.272,.045),(.267,.042),(.267,.001)],40)
    tube('fff99d',lamp-.266*Z,lamp-.270*Z,.046,.05)

    # Paired forks, raised axle sockets, chain stays and low one-piece stand.
    groups=frame
    tube(red,point(.012,.245,-.116),point(.012,.245,.116),.094,.21)
    tube(red,point(.012,.236),point(.081,.044),.048)
    tube(red,point(-.042,.033),point(.244,.033),.032,.91,24,1.85)
    groups=steering
    tube(red,point(-.487,.82,-.089),point(-.487,.82,.089),.062)
    for s in [-1,1]:
        x=.087*s
        hubF=point(front,.35,x);hubR=point(rear,.35,x)
        groups=steering
        tube(red,hubF,point(-.487,.82,x),.052)
        groups=frame
        tube(red,hubR,point(.426,.795,x),.052)
        tube(red,hubR,point(.012,.245,x),.052)
        for hub,groups in ((hubF,steering),(hubR,frame)):
            lathe(red,hub,s*X,[(-.033,.002),(-.033,.066),(-.025,.076),(.035,.076),
                  (.049,.07),(.052,.059),(.052,.037),(.049,.032),(.045,.03),(.036,.03)],32)
            tube(redShade,hub+s*.032*X,hub+s*.038*X,.033,.06)
            tube(redLip,hub+s*.035*X,hub+s*.045*X,.018,.27)
    if controls:
        groups=frame
        finish('~rideFrame')
        groups=steering
        controls(tube,lathe)
        finish('~rideFork')
        return
    finish('~bike')

    # A continuous 80-sector tire with a narrow raised center tread, two
    # rounded shoulders and a secondary sidewall bead around each rim.
    shoulder=[(0,.350),(.012,.350),(.014,.348),(.023,.346),(.032,.341),
              (.039,.334),(.044,.326),(.046,.313),(.046,.298),(.044,.292),
              (.045,.289),(.044,.285),(.038,.282),(.028,.281),(0,.281)]
    lathe(black,(0,0,0),X,[(-x,r) for x,r in reversed(shoulder)]+shoulder[1:],80)
    rim=[(-.026,.257),(-.036,.261),(-.039,.267),(-.039,.281),
         (-.033,.287),(.033,.287),(.039,.281),(.039,.267),(.036,.261),(.026,.257),(-.026,.257)]
    lathe(silver,(0,0,0),X,rim,80)
    for s in (-1,1):
        lathe(chrome,(0,0,0),s*X,[(.037,.264),(.041,.266),(.042,.270),(.038,.273),(.037,.264)],80)
    tube(silver,(-.073,0,0),(.073,0,0),.063,.21)
    # Open space between the clear / silver spokes lets the true scene show
    # through. Stagger the spoke roots on the barrel as on the real casting.
    for j in range(16):
        a=j*pi/8;side=(-1)**j
        start=(side*.031,.043*sin(a),.043*cos(a))
        end=(0,.266*sin(a),.266*cos(a))
        lathe(chrome,start,np.subtract(end,start),[(0,.006),(.226,.0046)],10)
    finish('~rubber')
    # Reuse the same buffers for the runtime actor and opening. The 17x
    # tracks store local attachment points and are excluded from the cast.
    track('~bike',matrix(),0,1,170)
    for offset in (front,rear):track('~rubber',matrix(0,.35,offset),0,1,171)

