"""Directed scene for the supplied disc's 82-second introduction, in game coordinates."""
from cast import *
from math import asin
from lips import person
from stunts import assembly,detail_stunts
import random
I=matrix()
rng=random.Random(1997)
def ease(u): u=min(1,max(0,u));return u*u*(3-2*u)
def E(t,l,h):return ease((t-l)/(h-l))
def path(*rows):
    a=np.asarray(rows,float);x=a[:,0];y=a[:,1:]
    slope=np.diff(y,axis=0)/np.diff(x)[:,None]
    m=np.zeros_like(y)
    for i in range(1,len(y)-1):
        l,r=slope[i-1],slope[i]
        m[i]=np.where(l*r>0,2*l*r/np.where(l*r>0,l+r,1),0.)
    def sample(t):
        if t<=x[0]:return y[0]
        if t>=x[-1]:return y[-1]
        i=np.searchsorted(x,t)-1;d=x[i+1]-x[i];q=(t-x[i])/d
        return y[i]+(y[i+1]-y[i])*ease(q)+q*(1-q)*d*((1-q)*m[i]-q*m[i+1])
    return sample
def times(l,h,rate=25):return np.linspace(l,h,round((h-l)*rate)+1)
def motion(key,l,h,fn,rate=25):
    track('~'+key,[fn(t) for t in times(l,h,rate)],l,h)
def act(i,l,h,fn):
    person(i,[fn(t) for t in times(l,h)],l,h)
def ground(x,z):return float(surface(x,z)[0])
def along(fn,t,yaw=0,scale=1):
    x,y,z=fn(t)[:3]
    d=fn(t+.02)-fn(t-.02)
    return matrix(x,y,z,atan2(d[0],-d[2])+yaw if abs(d[0])+abs(d[2])>.00001 else yaw,s=scale)
def parts3(name,create):
    from scenery import batches,group,box,stud,cylinder,bar
    group('prop'+name)
    create(box,stud,cylinder,bar)
    for (reg,kind,col),data in batches.items():
        if reg!='prop'+name:continue
        pts=np.concatenate(data).reshape(-1,3,3)
        n=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
        v=np.zeros((len(pts),3,8));v[:,:,:3]=pts;v[:,:,3:6]=n[:,None]
        G['~'+name].append(('',bytes.fromhex(col+'ff'),v.reshape(-1,8),np.arange(len(pts)*3),I,(0,0,b'')))
def props():
    black='1c2230';blue='024691';white='fffaf0';red='d81722';gold='ffca19'
    def redBrick(box,stud,cyl,bar):
        import scenery
        box(red,(0,.159,0),(.619,.063,1.246))
        for side in (-1,1):
            box(red,(side*.28,-.028,0),(.059,.323,1.246))
            box(red,(0,-.028,side*.594),(.523,.323,.058))
            for r in range(4):
                stud(red,(side*.15625,.189,(r-1.5)*.3125),.096,N=22)
        for z in [-.3125,0,.3125]:
            scenery.spindle(red,np.array([0.,0.,z]),np.eye(3),
                [(.133,.121),(-.175,.121),(-.184,.113),(-.184,.087),(-.175,.079),(.133,.079)],24)
    parts3('openingBlock',redBrick)
    from policecanopy import landingPad
    from roadRescue import ambulanceCab
    parts3('landingPad',landingPad)
    parts3('ambody',ambulanceCab)
    def flag(box,stud,cyl,bar):
        cyl(black,(0,-.21,0),(0,1.7,0),.04)
        for i in range(6):
            for j in range(4):box(white if (i+j)%2 else black,(.095+.18*i,1.57-.18*j,.062*sin(i)),(.184,.185,.065))
    parts3('checker',flag)
    def megaphone(box,stud,cyl,bar):
        # The starter's long red loudhailer has a cylindrical back, flared
        # bell and open throat. Its pivot is inside the hand grip.
        from scenery import spindle,aim
        axis=np.array([0.,0.,-1.])
        basis=aim(axis)
        at=np.array([0.,.177,.322])
        spindle('f61a21',at,basis,[(0,0),(0,.065),(.011,.079),(.052,.079),
            (.052,.114),(.07,.126),(.399,.126),(.426,.131),(.731,.208),
            (.736,.221),(.752,.228),(.778,.228),(.788,.217),(.788,.186),
            (.778,.18)],40)
        spindle('a80d15',at,basis,[(.778,.18),(.426,.091),(.426,0)],40)
        spindle(red,at,basis,[(.418,.054),(.603,.048),(.612,.038),(.612,0)],28)
        spindle('ff4633',at,basis,[(.396,.124),(.402,.136),(.415,.136),(.423,.128)],40)
        cyl(red,(0,-.128,0),(0,.081,0),.046,N=22)
        cyl('af1317',(0,-.138,0),(0,-.114,0),.054,N=22)
    parts3('starterHorn',megaphone)
    def booth(box,stud,cyl,bar):
        box(red,(0,-.1,0),(2.74,.2,1.39))
        for x in [-1.12,1.12]:
            box(white,(x,-1.32,0),(.28,2.52,.28))
            for z in [-.51,.51]:box(white,(x,.51,z),(.093,1.05,.093))
            box(red,(x,1,0),(.119,.132,1.24))
        for j in range(8):stud(red,((j-3.5)*.3125,0,-.52),.09)
    parts3('booth',booth)
    track('~booth',matrix(-4.42,2.64,9.19))
    def capTrim(box,stud,cyl,bar):
        # Tiny shield on the peaked cap, tucked hair behind both ears.
        cyl('ce9022',(0,-.069,-.202),(0,-.069,-.239),.045,N=6)
        cyl('184675',(0,-.069,-.238),(0,-.069,-.242),.035,N=6)
        cyl('ffda49',(0,-.069,-.241),(0,-.069,-.246),.019,N=5)
        for side in (-1,1):
            cyl('57251c',(.142*side,-.135,.104),(.151*side,-.306,.122),.058,.044,N=14)
    parts3('capTrim',capTrim)
    def ribs(box,stud,cyl,bar):
        for j in range(6):
            z=.238-j*.049
            cyl(red,(0,.177,z),(0,.177,z-.017),.137,N=32)
    parts3('horn',ribs)
    G['~horn'].extend(G['~starterHorn'])
    def spray(box,stud,cyl,bar):
        for j in range(16):
            x=(-1)**j*(.57+j*.048)
            stud('c1faff',(x,.1*sin(j),.095*j),.099+.04*sin(j))
    parts3('spray',spray)
def island():
    from shopWindows import register as furnish
    moving=furnish(G,track,matrix)
    # Split the buildings into their original material groups to stage the assembly.
    for n,z in list(G.items()):
        if n in parts or not n or n.startswith(('@','~')) or n in roaming_vehicles or n in ['skate','bike','motobk','haus1','store','post','plant23','juke']:continue
        track(n,z[0][4])
    for n,l,h in [('haus1',14.09,16.91),('store',22.8,26.69),('post',22.39,26.18)]:
        assembly(n,l,h,times,moving.get(n))
    detail_stunts(parts3,motion,act,E,ground,path)
    from rideModels import register as ride_models
    ride_models()
    import motorcycle, motorPanel
    motorcycle.register()
    motorPanel.register(parts3)
    import roadCockpits
    roadCockpits.register()
    for j in range(16):
        x=-65+8*rng.random();z=-42.9-rng.random()*1.82
        if hypot(x+64.19,z+43.44)<1.18:continue
        track('~flwrred',matrix(x,ground(x,z)+.025,z,j,s=.71))
    for j in range(9):
        x,z=-63.26+j*.49,-43.61+.13*sin(j*3.9)
        if j%3==0:track('~flwrred',matrix(x,7.045,z,j,s=.58))
        else:track('~goldBloom',matrix(x,7.05,z,j,s=1.09))
def racing():
    # Pass the hanging signal on its right, dive past the end of the booth,
    # then curl outside the blue panes and disappear behind the far wall.
    first=path((0,40,92,-174),(1.85,42,93,-174),(3.7,33,62,-122),(5.9,12,11,-38),
               (7.27,-1.52,5.68,1.86),(7.57,-3.12,5.17,6.59),
               (7.77,-3.34,4.65,7.69),(7.98,-3.16,4.16,8.19),
               (8.20,-2.54,3.69,8.73),(8.46,-2.16,3.58,9.91),
               (8.71,-2.50,3.79,11.54),(8.96,-3.99,3.94,12.56),
               (9.34,-5.14,3.7,13.32))
    def tumbling(t):
        eye,target,lens,roll=camera(t)
        z=target-eye;z/=np.linalg.norm(z)
        right=np.cross([0,1,0],z);right/=np.linalg.norm(right)
        delta=eye+(2.4+E(t,1.3,2.7)*10)*z+right*.54*sin(t*3)
        q=E(t,1.55,2.8)
        pos=delta*(1-q)+first(t)*q
        return matrix(*pos,rx=t*4.3+1.,yaw=t*2.9,rz=t*1.4,s=1-.65*E(t,1.7,3.1))
    motion('openingBlock',0,9.34,tumbling,60)
    # Follow the turn from profile, the call to camera and the turn back to
    # the grid. Lift the loudhailer to the mouth for the starting signal.
    def call(t):return E(t,7.98,8.56)-E(t,9.51,9.98)
    def stance(t):
        turn=E(t,7.93,8.65)-E(t,9.23,9.91)
        return matrix(-4.52,2.65,9.22,-1.16+1.20*turn,s=.87)
    def start(t):
        p=rest.copy()
        u=call(t)
        wave(p,0,1.39+.96*E(t,8.26,8.99)-1.02*E(t,9.41,9.89)+.12*sin(6*t))
        wave(p,1,1.18+.59*u+.024*sin(13*t)*u)
        rotate(p,[5,7],5,yaw=-.36*u)
        look(p,.24*u,-.08+.025*sin(13*t))
        return p
    def announce(t):
        u=call(t)
        grip=np.array([0.,-.152,-.01,1.])@start(t)[7]
        return matrix(*grip[:3],yaw=.095+.51*u,rx=-.79+.69*u+.025*sin(13*t))@stance(t)
    def signal(t):
        grip=np.array([0.,-.152,-.01,1.])@start(t)[6]@stance(t)
        sweep=.74-.51*E(t,8.29,8.88)+.83*E(t,8.98,9.45)-.59*E(t,9.54,10.03)
        return matrix(*grip[:3],yaw=pi+.12*sin(t*5),rz=-sweep-.11*sin(t*6),s=.69)
    act(13,0,16,lambda t:start(t)@stance(t))
    motion('starterHorn',0,16,announce)
    motion('checker',0,16,signal)
    for j,col in enumerate(['yell','black','blue','green','red']):
        z=3.75+(j%2)*2.13
        def drive(t):
            dt=max(0,t-10.43-.04*j)
            x=-9.3+4.18*(j//2)-dt*dt*3.43
            return matrix(x,ground(x,z),z,-pi/2)
        # A two stud seat slipped between the stock side pods, ahead of
        # the vertical engine cover at +.225. Support the backs of the legs.
        if j==0:
            parts3('bucket',lambda box,*_:box('202432',(0,.188,-.086),(.603,.124,.609)))
        motion('bucket',0,14.03,drive)
        motion('rc'+col,0,14.03,drive)
        def driver(t):
            p=rest.copy();sit(p,pi/2)
            for side in range(2):
                wave(p,side,1.54)
                rotate(p,[4+side,6+side],4+side,yaw=(1-2*side)*.373)
            rotate(p,[0,1,3,4,5,6,7],0,rx=-.194)
            look(p,.114*sin(t*6+j),.146)
            return p@matrix(0,-.026,-.055,s=.895)@drive(t)
        act([7,8,21,22,23][j],0,14.03,driver)
    # The native cab faces local +X. Nose-first along the raised roadway.
    from roadRescue import ambulanceDriver
    def crossing(t):return matrix(-23.4,4.015,-20.74+(t-14.32)*4.38,pi/2)
    motion('ambody',11.63,17.12,crossing)
    act(18,11.63,17.12,lambda t:ambulanceDriver(t)@crossing(t))

def delivery():
    # Pepper loops out onto the crosswalk. The board keeps rolling in front
    # of Papa while its rider somersaults through the top of the cascade.
    # Carry speed into the shot along the straight plate. Follow the outer
    # arc of the pizzeria S to clear plant48 and meet the original ollie.
    trace=path((20,-39.75,-55.2),(24,-34.,-55.),(26.4,-29.35,-54.67),
        (27.65,-24.68,-54.15),(28.1,-23.45,-53.2),(28.84,-22.53,-51.05),(29.6,-21.2,-49.6),
        (30.04,-18.71,-47.49),(30.48,-18.24,-46.07),(31.22,-16.82,-45.97),(31.83,-16.08,-47.86),
        (32.31,-17.28,-48.59),(33.01,-19.97,-48.02),(33.72,-21.83,-47.24),
        (34.13,-21.09,-46.01),(34.63,-18.75,-46.31),(35.28,-15.98,-48.77),
        (36.68,-11.3,-48.76),(38,-6,-48.2),(39.1,-1.27,-46.1),(40.1,1.3,-40),(42,2,-27))
    def deck(t):
        x,z=trace(t);dx,dz=trace(t+.025)-trace(t-.025)
        q=np.clip((t-28.97)/.94,0,1)
        hop=4*q*(1-q)
        return matrix(x,ground(x,z)+.012+1.42*hop,z,atan2(dx,-dz),rx=.55*sin(q*2*pi)*hop,rz=.11*hop)
    def pepper(t):
        p=rest.copy();u=E(t,32.4,32.87);throw=E(t,37.64,38.62)
        glance=E(t,35.43,35.91)-E(t,36.71,37.19)
        wave(p,0,.45+.4*sin(t*4)*(1-u)+u*1.56+throw*1.14-.31*glance)
        wave(p,1,.45+.47*cos(t*4)+u*.19-throw*.27)
        look(p,.38*sin(t*2.5)*(1-u)+.19*cos(t*2),.32*E(t,37,38))
        look(p,-(.59+.73*E(t,35.92,36.81))*glance,.065*glance)
        rotate(p,[0,1,3,4,5,6,7],0,rx=.10*sin(t*4),rz=.08*cos(t*2.75))
        jump=sin(pi*E(t,28.92,29.99))
        rotate(p,[8],8,rx=.32+.34*jump);rotate(p,[9],9,rx=-.32-.27*jump)
        rotate(p,[0,1,3,4,5,6,7],0,rx=.25*jump)
        q=np.clip((t-32.36)/1.35,0,1)
        lift=4*q*(1-q)
        flip=2*pi*ease(q)
        return p@matrix(0,-.79,0)@matrix(0,1.046+1.69*lift,0,rx=flip,rz=.07*sin(5*t))@deck(t)
    from skateMold import register as skate
    skate()
    motion('skate',21,43,deck,60)
    person(0,[pepper(t) for t in times(21,43,50)],21,43)

    from stunts import grounded
    mother,father=grounded(1),grounded(2)
    def mama(t):
        p=rest.copy();wave(p,0,.91+.71*sin(t*4));look(p,.25*sin(2*t))
        return mother(p,-20.21,ground(-20.21,-43.93),-43.93,.44)
    act(1,20,45,mama)
    def papa(t):
        walk=E(t,26.21,29.87);toss=E(t,30.59,30.96)-E(t,34.89,35.51)
        p=rest.copy()
        for j in (0,1):
            rotate(p,[8+j],8+j,rx=(-1)**j*.42*sin(10*t)*sin(pi*walk))
            wave(p,j,1.41+.47*toss*sin(2*pi*(t-30.74)/.85+j*pi))
        look(p,.39*sin((t-31)*2.2)*toss,.33*toss)
        x,z=-19.14-.94*walk,-43.21-3.67*walk
        return father(p,x,ground(x,z),z,-.28+.36*walk-.25*E(t,32.47,33.54))
    act(2,20,45,papa)
    def hand(p,j):
        return (np.array([0,-.152,-.01,1])@p[6+j])[:3]
    def palm(t,j):
        return hand(papa(t),j)+[0,.121,-.072]
    def tray(t):
        board=deck(t)
        reach=1.43*(1-E(t,33.18,33.54))
        rim=sin(reach)*board[0,:3]+cos(reach)*board[2,:3]
        return hand(pepper(t),0)-.246*rim+[0,.026,0]
    def toss(a,b,u,height,turns=1):
        return matrix(*((1-u)*a+u*b+[0,height*4*u*(1-u),0]),rx=turns*2*pi*u-.19,s=1.19)
    # The chef starts with a pair in one hand, one in the other. Keep the
    # other pizzas in motion behind Pepper as he steals the third one.
    def juggling(t,j):
        start=30.98+j*.15
        if t<start:return matrix(*palm(t,j),rx=-.19,s=1.19)
        if t>=start+3.4:return matrix(*palm(t,j),rx=-.19,s=1.19)
        l=start+.85*int((t-start)/.85)
        u=(t-l)/.85
        arc=toss(palm(l,j),palm(l+.85,j),u,1.23+.27*j)
        arc[3,:3]+=4*u*(1-u)*np.array([.49*(2*j-1),-.65*E(t,32.69,32.92)*(1-E(t,33.2,33.49)),.31])
        return arc
    for j in (0,1):motion('pizpie',25,45,lambda t,j=j:juggling(t,j),60)
    def pie(t):
        if t<30.82:return matrix(*(palm(t,0)+[0,.165,0]),rx=-.19,s=1.19)
        if t<31.54:return toss(palm(30.82,0)+[0,.165,0],palm(31.54,1),(t-30.82)/.72,1.47)
        if t<32.39:return toss(palm(31.54,1),palm(32.39,0),(t-31.54)/.85,1.84)
        if t<33.03:return toss(palm(32.39,0),tray(33.03),(t-32.39)/.64,.94)
        if t<37.85:return matrix(*tray(t),rx=-.19,s=1.19)
        q=(t-37.85)/3.12
        dest=np.array([-14.95,2.35,10.87])
        xyz=(1-q)*tray(37.85)+q*dest+[0,4.5*sin(pi*q),0]
        return matrix(*xyz,5*(t-37.85),rx=q*2*pi-.19,s=1.19)
    motion('pizpie',25,40.97,pie,60)
def junction():
    from roadRescue import rescue
    rescue(parts3,motion,act,E,ground,path,times)
    # Use the real raised landing on the right of the police station. The
    # railing, aircraft, jump and ocean all share the island's coordinates.
    station=G['ps-main'][0][4].astype(float)
    # The original launches from a crest. Build an eight-stud road ramp
    # with five courses of rise. Only the directed opening uses this prop.
    def jumpRamp(box,stud,cyl,bar):
        from scenery import pitch,panel
        slope=pitch(atan2(3,4))
        gray='474e59'; edge='232a36'; ivory='fffbec'; red='da1a25'
        def tile(c,x,d,h,w,span,depth):
            box(c,(x,.75*d+.8*h,-d+.6*h),(w,depth,span),slope)
        # Six studs of riding surface with a red and white curb on either side.
        for k in range(5):
            d=(k+.5)*.5
            for j in range(3):
                tile(gray,(j-1)*.625,d,-.054,.618,.619,.11)
            for sign in [-1,1]:
                tile(red if k%2==0 else ivory,sign*1.094,d,.015,.311,.619,.154)
                tile(edge,sign*.878,d,.002,.053,.619,.008)
        for sign in (-1,1):
            # Solid webs below the tiled incline, with alternating plate faces.
            x=sign*1.242
            panel(edge,(x,0,0),(x,0,-2.5),(x,1.82,-2.5),(x,.02,-.05),both=True)
            for i in range(4):
                left=-(i+1)*.5
                box('747f8c',(sign*1.246,(i+.5)*.375,(left-2.5)*.5),
                    (.033,.36,2.5+left-.008))
            # Two warning beacons bolted to the last pair of curb bricks.
            x=sign*1.094
            box(edge,(x,1.82,-2.51),(.31,.39,.31))
            cyl('f59807',(x,2.,-2.51),(x,2.19,-2.51),.123,.115,N=24)
            stud('ffcc24',(x,2.19,-2.51),.085,N=20)
        box(edge,(0,.895,-2.4375),(2.48,1.79,.125))
    parts3('roadRamp',jumpRamp)
    head=-.31
    ramp=matrix(70.17,1.002,-77.86,head)
    track('~roadRamp',ramp,54.53,70.7)
    # Contact follows each wheel independently. At the transition the
    # wheelbase remains rigid while the rear tire is still on the road.
    slope=atan2(3,4); radius=.269; rear=.642; wheelbase=1.448
    speed=9.45
    first=61.37
    foot=-radius/3.
    off=first+(2.5-radius*.6-foot+wheelbase)/speed
    def onRamp(t):
        q=foot-wheelbase+speed*(t-first)
        tilt=0. if q<=foot-wheelbase else (slope if q>=foot else
             slope+asin(.6*(q-foot)/wheelbase))
        height=max(radius,.75*q+radius/.8)
        s=q+rear*cos(tilt)+radius*sin(tilt)
        h=height+rear*sin(tilt)-radius*cos(tilt)
        return s,h+.004,tilt
    s0,y0,_=onRamp(off)
    takeoff=(np.r_[0.,y0,-s0,1.]@ramp)[:3]
    # Leave the station tower to the right, then clear its balcony and
    # land between the jet ski and the shark lanes on the first splash.
    splash=65.813
    air=path((off-.40,takeoff[0]+1.16,takeoff[2]+3.62),
             (off,takeoff[0],takeoff[2]),(62.53,67.31,-86.67),
             (63.19,68.45,-91.76),(64.36,73.56,-100.78),
             (splash,81.05,-111.12),(66.51,84.76,-115.83))
    lift=speed*.75
    gravity=2*(takeoff[1]+1.86+lift*(splash-off))/(splash-off)**2
    def bike(t):
        if t>=off:
            a=t-off
            x,z=air(t)
            u=E(t,off,63.74)
            # Pitch about the frame centre, keeping the rear wheel tangent
            # to the ramp at release. The tumble accelerates into the splash.
            pitch=slope+.19*sin(pi*u)-.79*u-6.12*E(t,63.96,65.96)
            return matrix(x,takeoff[1]+a*(lift-.5*gravity*a),z,
                          head+.78*E(t,off,63.51),rx=pitch,
                          rz=-.23*sin(pi*u)+.43*E(t,63.84,65.33))
        if t>=57.6:
            s,h,tilt=onRamp(t)
            m=matrix(0,h,-s,rx=tilt,rz=.06*sin(10*t)*(1-E(t,61.05,first)))@ramp
            if s<-1.6:
                x,_,z=m[3,:3]
                m[3,1]+=ground(x,z)-1.
            return m
        x=24.6+.89*E(t,49,51)
        z=1.45-27*E(t,49.73,54.4)
        return matrix(x,ground(x,z)+.02,z,.06,rx=-.22*sin(6*t)*E(t,51,53),rz=.18*sin(t*3.3))
    def rider(t):
        p=rest.copy();sit(p,1.06)
        wave(p,0,1.15);wave(p,1,1.15);look(p,.18*sin(t*3))
        rotate(p,[0,1,3,4,5,6,7],0,rx=.22)
        duck=E(t,61.36,61.49)-E(t,61.54,62.04)
        if duck:rotate(p,[0,1,3,4,5,6,7],0,rx=-.21*duck)
        spill=E(t,64.95,65.87)
        stage=matrix(0,.45-.046*duck,.10,rx=-2.4*spill)@bike(t)
        stage[3,:3]+=np.array([-1.75*spill,.74*spill+1.28*sin(pi*spill),-.47*spill])
        return p@stage
    for l,h in [(44,55.26),(60.31,66.48)]:
        motion('moto',l,h,bike,60)
        person(20,[rider(t) for t in times(l,h,60)],l,h)
    for j in range(43):
        # Two small crowns of white, studded spray follow the separate impacts.
        second=j>=26
        start=splash+(.124 if second else 0)+.072*((j*7)%11)/10
        life=.51+.33*(.5+.5*cos(j*4.1))
        def drop(t):
            q=(t-start)/life
            angle=j*2.39996
            r=(.13+q*1.59)*(.81+.19*cos(6.7*j))
            h=(1.23+.64*sin(j*3.44))*(1.28 if j%5==0 else 1.)
            return matrix(81.05-1.51*second+r*cos(angle),-1.90+4.6*h*q*(1-q),
                          -111.12-.83*second+r*sin(angle),yaw=angle+q*5,
                          rx=angle+q*6,rz=-q*3,s=(1.11+.44*cos(2.6*j))*(1-q**4))
        motion('froth',start,start+life,drop,40)

    # Original frames 630–664. The female officer waves, loses her
    # loudhailer, reaches for her hat, doubles forward and falls back.
    reaction=path(
        # time, right arm, left arm, torso pitch, bank, gaze, head pitch
        (60.,.43,1.73,.00,.01,-.64,.23),
        (62.55,.58,1.78,.02,.01,-.30,.43),
        (63.10,2.64,1.52,.12,.04,.07,.44),
        (63.44,2.50,1.28,.25,-.08,.12,.35),
        (63.72,1.38,1.20,.31,-.04,.08,.24),
        (64.02,.39,1.56,.30,-.09,.14,.13),
        (64.44,.42,2.18,.32,-.18,.22,.15),
        (64.63,1.68,.77,.37,-.19,.29,.11),
        (64.86,2.83,-.53,.32,-.16,.13,.16),
        (65.10,2.95,2.78,.06,-.06,-.10,.14),
        (65.32,2.67,2.77,-.39,.04,-.25,-.18),
        (65.53,1.31,2.38,-.50,.10,-.33,-.23),
        (65.72,.48,1.47,.03,-.04,-.16,.04),
        (65.97,1.74,.57,1.22,-.09,-.08,.04),
        (66.17,1.28,.42,1.12,-.04,.02,.04),
        (66.42,1.43,.56,1.18,-.06,.12,-.09))
    def guard(t):
        right,left,pitch,lean,gaze,tilt=reaction(t)
        p=rest.copy();wave(p,0,right);wave(p,1,left)
        # Close both hands on the sides of the cap as she regains balance.
        catch=E(t,64.86,65.14)-E(t,65.43,65.75)
        for j,s in enumerate([-1,1]):
            rotate(p,[4+j,6+j],4+j,rz=s*.22*catch)
        look(p,gaze,tilt)
        rotate(p,[0,1,3,4,5,6,7],0,rx=pitch,rz=lean)
        fall=E(t,65.74,65.98)
        sit(p,1.47*fall)
        return p@matrix(2.95-.21*fall,2.38-.285*fall,.11-.28*fall,-.14)@station
    act(4,56,69,guard)
    motion('capTrim',56,69,lambda t:guard(t)[1])
    release=64.48
    def horn(t):
        h=min(t,release)
        grip=np.array([0,-.152,-.01,1])@guard(h)[7]
        angle=.38-.89*E(h,62.44,63.62)+1.12*E(h,63.81,release)
        u=t-h
        if u>0:grip[:3]+=np.array([2.12*u,3.61*u-3.11*u*u,2.36*u])@station[:3,:3]
        return matrix(*grip[:3],-2.54+u*2.13,rx=angle+u*7.2,rz=-u*1.6,s=.95)
    motion('horn',56,66.96,horn,50)
def water():
    from harbor import action
    action()
    # Jail break. One rig walks from the bars, steps onto the near skid,
    # slides onto the seat and flies away in helicopter-local coordinates.
    from policecanopy import PAD_TOP,register_aircraft
    hinge,mast,tail=register_aircraft(G)
    base=.006
    scale=.868
    # The original white runners sit at Y=0 in CHPTR space.
    parked=base+PAD_TOP
    track('~landingPad',matrix(94.53,base,-48.35,1.38))
    # Free play and Act 3 use EDG02_51, edge 2 at .63. The real spawn
    # is on the narrow end of the apron. Recess the same plate there to
    # keep the original ground-level walking and vehicle physics intact.
    apron=matrix(94.08625,-.094,-43.655,.027,s=.825)
    track('~landingPad',apron,mode=0)
    shoes=[np.unique(np.vstack([v[:,:3] for _,_,v,_,_,_ in G[f'@06_{i:02}']]),axis=0) for i in (8,9)]
    # The disc movie has yellow hands. The extracted play rig has mismatched
    # blue and white gloves, each blending into one side of the hatch.
    for j in (6,7):
        key=f'@06_{j:02}'
        G[key]=[(paint,bytes.fromhex('ffb900ff'),v,i,m,img) for paint,c,v,i,m,img in G[key]]
    def heli(t):
        if t<63:
            u=E(t,59.79,60.81)
            return matrix(94.53+.74*u,parked+7.13*u,-48.35-2.86*u,
                          1.38-1.45*E(t,59.79,60.72),rx=.092*u,rz=-.16*sin(pi*u),s=scale)
        return matrix(75-16.5*E(t,74,77.83),11.05+4.5*E(t,75.85,78.7),-28+.5*(t-74),-pi/2,rx=.16,rz=.25*sin(t*3))
    # x, y, z and yaw relative to the helicopter. The loop rounds the
    # front of the aircraft and stays clear of the spinning tail rotor.
    sneak=path((50,2.78,-.064,-2.21,-1.23),(55.12,2.78,-.064,-2.21,-1.23),
        (55.69,1.61,-.064,-3.16,-1.02),(56.15,.22,-.064,-3.44,-1.91),
        (56.53,-.95,-.053,-2.89,-1.57),(56.81,-1.35,-.04,-2.42,-2.27),
        (57.17,-1.39,-.024,-1.44,-2.87),(57.45,-1.28,0,-.94,-1.19),
        (57.72,-1.30,0,-.82,-.12),(58.13,-1.30,0,-.75,-.41),
        (58.40,-1.245,.135,-.66,.28),(58.69,-.995,.515,-.586,.18),
        (58.93,-.625,.781,-.578,0),(59.16,-.219,.756,-.578,0),
        (59.34,0,.565,-.578,0))
    def door(t):
        # CHTRSHLD is hinged at the roof. Lift it under the main rotor.
        lift=E(t,57.51,58.07)-E(t,59.33,59.73)
        return matrix(*hinge,rx=.676*lift)@heli(t)
    def thief(t):
        x,y,z,turn=sneak(t)
        # Two offbeat chuckles in the original recording, the second
        # timed to a furtive look back just before he swings inside.
        chuckle=sin(pi*E(t,56.39,56.72))+sin(pi*E(t,57.86,58.23))
        peek=E(t,57.63,57.95)-E(t,58.15,58.54)
        walking=E(t,55.07,55.26)-E(t,57.23,57.55)
        step=sin(13.4*(t-55.1))*walking
        reach=E(t,57.24,57.48)-E(t,57.91,58.19)
        mount=E(t,58.19,58.86)
        seated=E(t,58.62,59.33)
        shift=sin(pi*E(t,58.19,59.21))
        p=rest.copy()
        for side in (0,1):
            stride=(-1)**side*.59*step
            rotate(p,[8+side],8+side,rx=stride+1.56*E(t,58.19+.145*(1-side),58.78+.065*(1-side)))
            lift=.26-.77*stride+.4*chuckle+.78*shift
            if side:lift=lift*(1-reach)-.15*reach
            # Clear both sticks before settling the hands on the grips.
            clear=.61*(E(t,58.78,59.02)-E(t,59.16,59.43))
            wave(p,side,lift*(1-seated)+1.852*seated+clear)
            rotate(p,[4+side,6+side],4+side,yaw=(-1)**side*.410*seated)
        rotate(p,[5,7],5,rz=(.87+1.09*E(t,57.48,58.07))*reach)
        look(p,-1.01*peek+.36*walking*sin(t*4)-.52*seated*(1-E(t,59.69,60.29)),
             .15*chuckle-.1*shift+.09*seated*sin(5*t))
        rotate(p,[0,1,3,4,5,6,7],0,rx=-.18*walking+.14*chuckle-.23*shift,
               rz=.049*step-.106*chuckle)
        # Swing the boot clear of the sill before sliding across the seat.
        body=p@matrix(x-.085*shift,y+.008*shift+.046*abs(step)+.041*chuckle,z,turn,s=.92-.12*mount)
        if t<58.38:
            # Follow the leading boot up the molded lip and settle onto
            # the tiles before the step onto the skid. No jump at the rim.
            feet=np.vstack([v@joint[:3,:3]+joint[3,:3] for v,joint in zip(shoes,body[8:])])*scale
            r=np.hypot(feet[:,0],feet[:,2])
            u=np.clip((2.68-r)/.20,0.,1.)
            floor=(base+PAD_TOP+.039*np.clip((r-2.047)/.10,0.,1.))*u*u*(3.-2.*u)
            shiftY=(np.max(floor-feet[:,1])-parked)/scale
            body[:,3,1]+=shiftY*(1-E(t,58.18,58.38))
        return body@heli(t)
    def spool(t):
        # Smooth acceleration from idle to flight speed, integrated angle.
        dt=max(0.,t-58.6);u=min(1.,dt/1.23)
        return 3.1*t+15.*(1.23*(u**3-.5*u**4)+max(0.,dt-1.23))
    for l,h in [(50,62.5),(71.4,81.3)]:
        motion('helicopter',l,h,heli,60)
        motion('heliDoor',l,h,door,60)
        motion('blades',l,h,lambda t:matrix(*mast,yaw=spool(t))@heli(t),60)
        motion('tailFan',l,h,lambda t:matrix(*tail,rx=spool(t)*1.27)@heli(t),60)
        person(6,[thief(t) for t in times(l,h,60)],l,h)
    # Frames 740–753 show civilians on the bridge. Build their outfits
    # from the native wardrobe without changing either playable officer.
    G['~blackCycle']=[]
    colors={'f31922':'20242c','98101a':'0c1118','ff3630':'48515b',
            'cb7404':'98a9b5','ffca0e':'d2e0e5','fff99d':'ffffff'}
    for paint,c,v,ix,m,img in G['~bike']:
        G['~blackCycle'].append((paint,bytes.fromhex(colors[c.hex()[:6]]+'ff'),v,ix,m,img))
    # Horizontal red boating stripes on a white top, using the chest's UVs.
    jersey=Image.new('RGBA',(128,128),'#faf9ec')
    printwork=ImageDraw.Draw(jersey)
    for y in range(22,128,23):printwork.rectangle((0,y,128,y+10),fill='#df1724')
    printwork.ellipse((43,-21,85,16),fill='#ffbb06',outline='#2c3741',width=3)
    for paint,c,v,ix,m,img in G['@13_00']:
        if img[0]:
            img=(128,128,jersey.tobytes())
            paint='sailor'
        G['~sailor'].append((paint,c,v,ix,m,img))
    for part in (6,7):
        G['~glove'+str(part)]=[(paint,bytes.fromhex('21242bff'),v,ix,m,img)
            for paint,c,v,ix,m,img in G[f'@11_{part:02}']]
    # The helicopter shot looks back at this stretch after the first pass.
    # Follow the actual inf-brdg deck until both riders are behind the lens.
    begin,end=70.4,79.4
    offsets=(-.665,.783)
    grade=8./37.875
    incline=np.arctan(grade)
    def wheel_height(s):
        # Height of a tire centre rolling over the sharp ramp/deck joint.
        if s<-.35*sin(incline):return 9.+grade*s+.35/cos(incline)
        return 9.+sqrt(.35**2-min(0.,s)**2)
    for j in range(2):
        def pedal(t):
            s=5.92*(t-72.53)-19.25
            radius=80.625-(60.45+j*1.42)
            angle=max(0.,s)/radius
            x=80.625-radius*cos(angle)
            z=-36.75+min(s,0.)+radius*sin(angle)
            # The front wheel reaches the deck a quarter second before
            # the rear. Fit pitch to the two contact heights at the crest.
            pitch=incline if s<0 else 0.
            for _ in range(3):
                front,back=(wheel_height(s-.35*sin(pitch)-o*cos(pitch)) for o in offsets)
                pitch=np.arcsin((front-back)/(offsets[1]-offsets[0]))
            h=.5*(front+back+sum(offsets)*sin(pitch))-.35*cos(pitch)
            return matrix(x,h+.004,z,pi-angle,rx=pitch,rz=.045*sin(t*9+j)+.072*E(s,0,2))
        def cyclist(t):
            p=rest.copy();sit(p,.83);wave(p,0,1.22);wave(p,1,1.21)
            rotate(p,[8],8,rx=.45*sin(t*10+j));rotate(p,[9],9,rx=-.45*sin(t*10+j))
            return p@matrix(0,.349,.147,rx=-.085)@pedal(t)
        motion('bike' if j else 'blackCycle',begin,end,pedal,60)
        frames=np.array([cyclist(t) for t in times(begin,end,60)])
        outfit=[11,11,11,12,11,11,'~glove6','~glove7',44,44] if j else ['~sailor',13,11,13,13,13,13,13,44,44]
        for k,donor in enumerate(outfit):
            part=f'@{donor:02}_{k:02}' if isinstance(donor,int) else donor
            track(part,frames[:,k],begin,end)
        for offset in offsets:
            def wheel(t):
                s=5.92*(t-72.53)-19.25
                distance=min(0.,s)/cos(incline)+max(0.,s)
                return matrix(0,.35,offset,rx=-distance/.35)@pedal(t)
            motion('rubber',begin,end,wheel,60)


# Timed camera beats in world units. Cuts at the original action transitions.
shots=[]
def shot(*rows):
    # Keep the original clock. Filter eye and aim separately: a short
    # focus pull should never make a nearby character whip across frame.
    guide=path(*rows)
    markers=np.array([row[0] for row in rows])
    def normalize(v):
        return v/np.linalg.norm(v,axis=-1,keepdims=True)
    def pose(v):
        return np.r_[v[:3],normalize(v[3:6]-v[:3]),v[6:]]
    sample=np.arange(np.floor(markers[0]*120),np.ceil(markers[-1]*120)+1)/120
    original=np.array([pose(guide(t)) for t in sample])
    soft=original.copy()
    # Symmetric kernels have zero timing offset. Compensate the residual
    # at each subject mark with a smooth, localized adjustment.
    for channels,width in [(slice(0,3),.145),(slice(3,6),.168),(slice(6,8),.20)]:
        r=int(4*width*120)
        k=np.exp(-.5*(np.arange(-r,r+1)/(width*120))**2)
        padded=np.pad(original[:,channels],((r,r),(0,0)),mode='edge')
        smooth=np.array([np.convolve(c,k/k.sum(),mode='valid') for c in padded.T]).T
        def basis(t):
            return np.exp(-.5*((t[:,None]-markers[None,:])/.335)**2)
        delta=np.array([pose(guide(t))[channels] for t in markers])-np.array([np.interp(markers,sample,c) for c in smooth.T]).T
        soft[:,channels]=smooth+basis(sample)@np.linalg.solve(basis(markers),delta)
    def sample_camera(t):
        x=np.clip((t-sample[0])*120,0,len(sample)-1)
        i=min(int(x),len(sample)-2)
        v=soft[i]+(x-i)*(soft[i+1]-soft[i])
        # Keep this low dolly level through boarding. Filtering the eye
        # together with the steep crane-out otherwise drags it to sea level.
        dolly=E(t,57.24,57.91)-E(t,60.02,60.31)
        if dolly>0:v=(1.-dolly)*v+dolly*pose(guide(t))
        return np.r_[v[:3],v[:3]+normalize(v[3:6]),v[6:]]
    shots.append((rows[0][0],sample_camera))
def station_view(t,eye,aim,lens,roll):
    stage=G['ps-main'][0][4]
    return (t,*(np.r_[eye,1]@stage)[:3],*(np.r_[aim,1]@stage)[:3],lens,roll)
shot((0,48,76,-157,35,108,-97,1.66,-.14),
     (1.52,44,77,-159,32,82,-88,1.47,.08),
     (2.24,54,124,-186,9,6,-22,1.51,.125),
     (2.79,48,133,-180,4,-4,-19,1.53,.24),
     (3.64,13,106,-156,-4,0,-20,1.55,.23),
     (4.72,-39,46,-121,-9,2,-20,1.5,.135),
     (5.52,-51,7.4,-94,-32,-.13,-60,1.48,-.16),
     (6.05,-43.3,1.24,-79,-36.65,-.83,-72.56,1.68,-.135),
     (6.34,-37.4,2.47,-72.11,-25.4,.96,-55,1.525,-.095),
     (6.71,-17,10.71,-39,-8,2,-12,1.51,-.085),
     (7.16,-7,7,-17,-4,2,10,1.66,-.07),
     (7.75,-4.9,4.08,1.2,-4.42,3.5,9.6,1.7,.01),
     (8.96,-5.1,3.47,6.12,-4.5,3.49,9.41,1.89,0),
     (9.76,-5.61,3.92,5.83,-4.26,3.38,9.8,1.61,-.045),
     (10.09,-4.43,4.28,5.19,-4.29,3.31,9.25,1.55,-.026),
     (10.60,1.61,5.29,2.28,-5.22,1.32,5.3,1.42,.045),
     (11.61,-.25,5.72,4.8,-11,.96,4.43,1.39,0),
     (12.59,-11.7,8.09,6.67,-25,.94,4.72,1.54,-.095),
     (13.52,-26.14,9.74,9.1,-23.3,3.9,-12.2,1.47,-.08),
     (14.5,-20.67,7.8,-6.5,-23,4.27,-17,1.67,-.12),
     (15.86,-41.17,12.3,-39.43,-60.87,8.57,-39.17,1.66,-.055),
     (16.62,-51.85,12.62,-42.17,-62.64,8.98,-39.95,1.75,.025),
     (17.21,-55.87,12.94,-43.06,-63.91,8.28,-40.21,1.81,.068),
     (17.98,-58.21,12.35,-42.14,-64.61,7.76,-41.43,1.92,.103),
     (18.54,-58.93,13.4,-41.75,-64.63,7.64,-41.38,2.13,.105),
     (19.17,-59.39,14.35,-42.57,-64.67,7.83,-41.62,2.15,.095),
     (19.55,-59.85,15.28,-44.91,-64.56,7.97,-41.94,2.18,.084),
     (19.94,-62.94,16.24,-47.13,-64.43,8.24,-42.98,2.19,.095),
     (20.37,-66.66,16.58,-46.85,-64.86,8.68,-43.51,2.20,.119),
     (20.76,-68.84,16.98,-44.65,-64.62,9.37,-43.43,2.11,.112),
     (21.24,-70.92,17.85,-42.1,-63.21,9.55,-43.21,1.83,.10),
     (21.88,-71.29,19.62,-38.28,-56.26,8.37,-42.92,1.64,.11),
     (22.56,-64.21,23.66,-32.69,-44.16,4.21,-43.2,1.62,.135),
     (23.62,-49.22,26.2,-41.05,-34.05,.86,-46.2,1.61,.11),
     (25.55,-40,17.2,-61.5,-29.66,.57,-49.4,1.46,.02),
     (27.47,-33.62,10.55,-60,-25.46,1.22,-48.25,1.59,-.048),
     (29.46,-25.21,5.01,-54.49,-20.92,1.67,-47.36,1.64,.04),
     (30.83,-21.72,4.08,-52.37,-19.1,1.46,-46.3,1.56,.01),
     (31.92,-19.78,3.45,-51.14,-18.87,1.48,-47.25,1.49,-.055),
     (32.76,-18.82,3.15,-51.03,-19.65,1.71,-47.48,1.52,-.072),
     (33.56,-17.95,2.99,-50.98,-20.52,1.47,-47.18,1.63,-.04),
     (34.38,-15.48,2.64,-50.27,-19.56,1.25,-46.33,1.95,.057),
     (35.63,-13.46,1.62,-49.52,-14.46,1.33,-48.86,1.57,.015),
     (36.48,-11.67,1.55,-50.87,-11.84,1.33,-48.76,1.71,-.014),
     (37.58,-10.29,1.64,-50.82,-7.96,1.18,-48.51,1.75,-.08),
     (38.11,-7.68,1.85,-50.45,-5.85,1.8,-46.84,1.67,-.09),
     (38.52,-4.97,3.34,-46.71,-8.46,4.42,-34.8,1.61,.09),
     (39.4,-7.44,8.4,-26,-10.68,5.78,-17,1.56,.21),
     (40.57,-12.81,6.47,-4.4,-15,3.73,7.16,1.62,.06),
     (41.02,-14.76,3.52,5.1,-15.0,1.8,10.82,1.46,.017),
     (41.56,-6.72,9.4,12.4,19.94,2.76,28.87,1.48,-.17),
     (42.06,12.23,8.37,26.21,23.6,2.81,28.9,1.84,-.07),
     (42.49,16.23,7.52,27.41,25.04,3.21,29.26,1.71,-.022),
     (42.92,17.18,7.13,28.01,26.27,3.85,29.58,1.68,-.014),
     (43.74,18.78,6.61,28.78,27.53,2.91,29.27,1.64,.015),
     (44.58,21.79,5.94,28.85,28.87,2.98,28.85,1.58,.023),
     (45.62,23.29,4.98,29.33,28.15,2.94,28.81,1.62,.01),
     (46.74,24.02,4.06,27.45,27.48,2.82,27.82,1.84,-.027),
     (47.29,23.93,3.85,26.45,27.37,2.94,27.91,1.76,-.036),
     (47.73,23.78,3.88,26.15,28.63,3.24,29.09,1.77,-.03),
     (48.25,24.92,3.95,26.91,29.08,3.05,29.47,1.71,.02),
     (48.95,26.29,3.92,27.96,29.94,3.14,29.39,1.69,.025),
     (49.21,26.29,4.01,27.81,30.15,3.1,29.4,1.63,.03),
     (49.58,24.65,5.51,20.7,28.41,3.07,13.06,1.43,.187),
     (49.94,25.5,4.18,10.86,25.52,2.05,0.27,1.48,.027),
     (50.47,24.87,2.19,4.72,24.33,1.07,-.24,1.74,-.085),
     (51.57,25.19,2.17,-4.33,24,1.07,-8.09,1.68,.069),
     (52.42,22.5,1.11,-10.94,24,1,-15.06,1.72,-.115),
     (53.45,24.18,2.13,-20,25.23,1.3,-24.59,1.55,.09),
     (53.91,25.25,2.59,-20.65,25.42,1.43,-25.05,1.57,.02),
     (54.32,41.15,10.13,-35.4,65.4,4,-55.13,1.38,-.15),
     (54.7,62.16,7.3,-57.2,91.44,3.1,-50.4,1.52,.14),
     (55.45,87.25,3.88,-59.26,96.58,1.47,-47.56,1.98,0),
     (56.40,93.27,2.06,-55.42,96.07,1.20,-48.57,2.12,-.023),
     (57.52,95.21,1.60,-53.98,95.25,.99,-48.91,2.26,-.012),
     (58.28,95.72,1.34,-53.41,95.05,.93,-48.97,2.34,.012),
     (59.28,96.67,1.34,-53.22,94.91,1.00,-48.61,2.12,.025),
     (59.81,96.99,1.47,-53.58,94.86,1.12,-48.44,1.98,.033),
     (60.02,96.01,1.88,-55.06,94.91,2.20,-48.80,1.67,.075),
     (60.27,92.7,6.8,-60.14,83.54,4.,-47.61,1.41,-.12),
     (60.58,76.45,5.85,-68.63,62.22,3.75,-73.05,1.4,-.18),
     (60.86,65.87,3.14,-70.97,68.13,2.25,-77.8,1.65,.03),
     (61.23,66.13,3.27,-72.51,70.69,2.32,-77.04,1.54,.068),
     (61.48,66.85,3.,-74.33,69.93,2.52,-78.99,1.63,.075),
     (61.76,66.95,2.87,-76.08,69.26,3.77,-81.14,1.62,.09),
     (62.35,65.15,3.64,-79.79,67.69,6.58,-85.95,1.52,.123),
     (62.84,65.11,4.17,-82.17,67.93,7.34,-89.3,1.52,.14),
     station_view(63.28,(2.1,3.49,-7.76),(2.69,5.66,.79),1.79,.125),
     station_view(63.94,(2.52,4.21,-5.31),(2.84,5.08,1.31),1.75,.074),
     station_view(64.32,(2.71,4.5,-3.47),(2.97,4.39,.59),1.71,.03),
     station_view(64.72,(2.76,4.56,-2.36),(2.9,3.81,.21),1.72,.017),
     station_view(65.25,(2.8,4.78,-1.99),(2.86,3.66,.16),1.69,.01),
     station_view(65.78,(2.87,4.92,-1.93),(2.85,3.62,.17),1.67,.015),
     station_view(66.16,(3.09,5.17,-1.89),(2.93,3.43,.34),1.68,.05),
     station_view(66.67,(4.33,6.51,.53),(5.97,1.35,9.1),1.42,.072),
     (67.38,61.48,7.66,-91.47,59.73,-1.44,-95.26,1.64,-.08),
     (68.47,47.19,6.4,-81.91,50.43,-1.43,-86.15,1.67,.2),
     (69.75,33.12,7.33,-63.56,37.86,-.13,-77.74,1.44,.08),
     (70.91,47.3,9.47,-58.04,29,1,-61.34,1.5,.07),
     (72.51,65.5,12.91,-45.03,50,5,-51,1.46,.13),
     (73.55,61.37,10.74,-42.3,61.02,7.27,-50.2,1.47,.09),
     (74.46,60.8,10.51,-38.03,61.17,8.63,-43.61,1.6,.02),
     (74.97,57.15,12.35,-37.1,62.89,8.98,-40.62,1.43,.084),
     (75.49,54.55,13.28,-37.80,64.1,9.49,-35.2,1.40,.107),
     (75.94,53.14,13.73,-37.59,64.18,9.93,-31.73,1.43,.128),
     (76.47,52.91,14.19,-35.87,63.28,10.97,-29.13,1.52,.13),
     (76.93,54.01,14.62,-32.98,62.04,11.74,-26.84,1.56,.12),
     (78.37,67,14.5,-23.67,90.82,13.11,-10.98,1.73,.067),
     (80.17,77.4,12.82,-17.92,92.07,12.94,-11.1,1.66,.01),
     (82.1,84.42,10.93,-15.4,92.01,11.39,-11.62,1.61,0))
def camera(t):
    v=next(fn for a,fn in reversed(shots) if a<=t)(t)
    return v[:3],v[3:6],v[6],v[7]
def cams():
    values=[]
    for n in range(4950):
        eye,to,lens,roll=camera(n/60)
        z=to-eye;z/=np.linalg.norm(z)
        x=np.cross([0,1,0],z);x/=np.linalg.norm(x)
        y=np.cross(z,x)
        cut=any(n==int(np.ceil(a*60)) for a,_ in shots[1:])
        values.append(np.r_[x*cos(roll)+y*sin(roll),y*cos(roll)-x*sin(roll),z,eye,-lens if cut else lens])
    np.array(values,'<f4').tofile('playtest/Engine/Fly.cam')
def assemble():
    from cockpits import cockpit_kits
    from throws import throw_kits
    from grove import register as trees
    trees(G,track,geom,matrix,INDEX)
    cams();props();island();crowd();beach();pedestrians();cockpit_kits(parts3);throw_kits(parts3)
    from dinerJuke import register
    register()
    # Native play attaches the replacement to the original interactive ROI.
    # The directed opening has its own copy at the disc's pivot.
    track('~dinerJuke',matrix(),0,1,156)
    track('~dinerJuke',G['juke'][0][4])
    from harbor import shoreline
    racing();delivery();junction();water()
    shoreline(parts3)
    from town import signals
    signals(parts3)
    from roundBrick import register as starter_drums
    starter_drums(G,track)
    from roomKit import interiors
    interiors()
    import raceShell, castleKit, castleEdges, crownKit, hauntedCast, shoreSlopes
    for kit in (raceShell, castleKit, castleEdges, crownKit, hauntedCast, shoreSlopes):
        kit.register()
    save()
if __name__=='__main__':assemble()

