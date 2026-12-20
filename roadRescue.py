"""The hospital junction. Disc times 42.5 to 49.3 seconds, in world coordinates."""
from cast import *
from functools import lru_cache

def ambulanceCab(box,stud,cyl,bar):
    """Restore the missing windshield, grille and lights on the native ambulance."""
    from scenery import panel
    glass,white,rubber,grey='74d9ff','f9fbff','18202a','8499ae'
    panel(glass,(1.525,1.24,-.596),(1.003,1.848,-.596),
          (1.003,1.848,.614),(1.525,1.24,.614))
    box(white,(.54,1.913,.009),(1.08,.13,1.244))
    box(white,(.547,.638,.012),(.44,.094,.603))
    box(rubber,(.36,1.008,.012),(.089,.67,.619))
    for s in (-1,1):
        z=.009+s*.602
        bar(white,(1.525,1.24,z),(1.003,1.848,z),.042)
        box('163047',(.60,2.001,s*.29),(.31,.058,.602))
        box('0b61cb',(.60,2.074,s*.29),(.282,.128,.57))
        for x in (.426,.735):
            box('65eaff',(x,2.09,s*.29),(.019,.045,.478))
        stud('2c97ff',(.60,2.138,s*.435),.087,N=16)
        box(grey,(1.899,.921,s*.431),(.054,.25,.255))
        box('fff5b8',(1.929,.934,s*.431),(.018,.183,.204))
    box(white,(.6,2.065,0),(.32,.166,.164))
    box(rubber,(1.891,.902,.009),(.04,.304,.535))
    for y in (.81,.90,.99):box(grey,(1.916,y,.009),(.015,.027,.49))
    box(white,(1.891,.59,.009),(.12,.133,1.285))

def ambulanceDriver(t):
    p=rest.copy()
    sit(p)
    for i in (0,1):
        wave(p,i,1.13+(-1)**i*.043*sin(3.1*t))
        rotate(p,[4+i,6+i],4+i,rz=(-1)**i*.36)
    look(p,.16*sin(t*3),.058+.044*sin(t*4))
    return p@matrix(.651,.428,.012,pi/2,s=.905)

def towCab(box,stud,cyl,bar):
    """Fit the native four-stud cab between the hood studs and breakaway roof."""
    from scenery import panel
    # The windscreen is clipped to the cowl, so the loose roof can fly free.
    panel('74d9ff',(.154,1.104,.332),(.154,1.824,.432),
          (1.358,1.824,.432),(1.358,1.104,.332))
    for x in (.154,1.358):
        bar('fafafa',(x,1.104,.332),(x,1.815,.431),.046,.048)
    box('fafafa',(.756,1.809,.432),(1.248,.042,.057))
    box('18202a',(.756,1.116,.333),(1.172,.024,.038))
    # Seat the hips and feet on the two-stud centre strip inside the doors.
    box('233044',(.756,.552,1.),(.617,.150,.617))
    box('233044',(.756,.925,1.271),(.617,.596,.068))

def towDriver(t,E):
    p=rest.copy()
    sit(p)
    for j in (0,1):
        wave(p,j,1.52)
        rotate(p,[4+j,6+j],4+j,yaw=(-1)**j*.30)
    # Lean in from the hip so the hands meet the native steering wheel.
    # Only his head reacts during the collision. Keep his grip and seat.
    rotate(p,[0,1,3,4,5,6,7],0,rx=-.197)
    jolt=sin(pi*E(t,42.47,42.82))-.46*sin(pi*E(t,42.82,43.36))
    look(p,.35*E(t,42.16,42.55)+.045*sin(3*t),.103-.187*jolt)
    return p@matrix(.756,.342,1.097,s=.92)

def towMoulds(parts3):
    """Rebuild in the supplied truck's own coordinates. Preserve its printed faces."""
    from cockpits import _RoundParts
    import scenery as sc
    rounded=_RoundParts()
    turn,cyl,stud=rounded.turn,rounded.cylinder,rounded.stud
    black,white,red,green,silver='20252e','fafafa','d51b26','008248','9aa7b6'
    cx=.756
    def build(name,fn):
        key='~'+name
        G[key]=[row for row in G[key] if row[0]=='octan01.gif']
        INDEX.pop(key,None)
        parts3(name,lambda box,_,__,bar:fn(box,bar))
        rounded.append(key)
    def body(box,bar):
        box(green,(cx,.4165,1.465),(.883,.125,2.812))
        box(red,(cx,.54,1.465),(.922,.122,2.812))
        box(red,(cx,.665,1.465),(1.25,.128,2.812))
        for z in (.684,2.246):
            cyl(black,(.29,.266,z),(1.22,.266,z),.10)
            box(black,(cx,.324,z),(.91,.129,.314))
        for s in (-1,1):
            x=cx+s*.562
            # Inset mudguards, door hinge and a visible handle.
            for z in (.684,2.246):
                box(red,(x,.593,z),(.342,.094,.808))
                for a in (-1,1):
                    box(red,(x,.478,z+a*.366),(.337,.182,.077),sc.pitch(a*.33))
            box(white,(x,.915,.996),(.119,.372,.612))
            cyl(white,(x,.73,.692),(x,1.103,.692),.061)
            box('d1deea',(x+s*.069,.958,1.187),(.031,.048,.139))
            box(white,(x,1.278,1.464),(.126,1.098,.312))
            # Side panels sit inside the two original decal planes.
            if s>0:box(white,(cx+.581,.916,2.246),(.082,.375,1.25))
            for j in range(4):
                stud(white,(cx+.46875*s,1.104,1.77725+.3125*j),.093)
            box(white,(cx+.430*s,.916,2.246),(.221,.375,1.25))
            box('8f0c18',(cx+.467*s,.608,2.891),(.306,.156,.045))
            box('ff6d0d',(cx+.467*s,.615,2.92),(.168,.102,.024))
        box(white,(cx,.977,1.465),(.996,.496,.312))
        box(white,(cx,.916,.371),(1.25,.375,.625))
        for j in range(4):
            stud(white,(.28725+j*.3125,1.104,.214),.093)
        box(green,(cx,.432,.029),(1.25,.119,.123))
        box(black,(cx,.918,.042),(.621,.318,.062))
        for y in (.806,.879,.952,1.025):box(silver,(cx,y,-.002),(.577,.029,.035))
        for s in (-1,1):
            x=cx+.469*s
            cyl('657489',(x,.917,.068),(x,.917,.009),.143)
            cyl('ffdc57',(x,.917,.01),(x,.917,-.038),.114)
            cyl('fff4ba',(x,.917,-.039),(x,.917,-.036),.087)
        # Dished wheel on the old steering post.
        hub=np.array([cx,1.15,.525])
        cyl(black,(cx,.702,.644),hub,.055)
        turn(black,hub,sc.aim([0,1,1.25]),
             [(.028*sin(a),.187+.028*cos(a)) for a in np.linspace(0,2*pi,15)],48)
        cyl(black,(.57,1.15,.525),(.942,1.15,.525),.024)
        # Fixed yoke takes the pin through the boom. Leave its centre free to pivot.
        box(red,(cx,.882,2.03),(.614,.302,.778))
        for s in (-1,1):
            x=cx+s*.227
            bar(red,(x,.997,2.18),(x,1.269,1.884),.144,.299)
            cyl(red,(x-.071,1.269,1.884),(x+.071,1.269,1.884),.151)
        cyl(silver,(.441,1.269,1.884),(1.071,1.269,1.884),.069)
    def roof(box,bar):
        box(white,(.621,.0625,.62),(1.25,.125,1.248))
        for j in (0,1,2,3):
            for i in (0,1,2,3):
                if j==1 and i in (1,2):continue
                stud(white,(.15225+i*.3125,.125,.15125+j*.3125),.093)
        stud(black,(.465,.125,.464),.118)
        cyl(black,(.465,.178,.464),(.465,.774,.711),.032,.023)
        cyl(black,(.465,.732,.694),(.465,.785,.716),.041)
        cyl('f38a0d',(.777,.125,.464),(.777,.293,.464),.134,.117)
        stud('ffbd20',(.777,.293,.464),.077)
    def tire(box,bar):
        # Axle is local X. The rim and its recessed details turn with the tread.
        profile=[(-.119,.133),(-.119,.234),(-.114,.252),(-.10,.263),(-.089,.266),
            (-.045,.266),(-.041,.257),(-.033,.257),(-.029,.266)]
        turn('171b22',(0,0,0),sc.aim(sc.X),profile+[(-x,r) for x,r in profile[::-1]]+[profile[0]],64)
        cyl(white,(-.107,0,0),(.107,0,0),.139)
        for s in (-1,1):
            turn(white,(0,0,0),sc.aim(sc.X*s),[(.104,.077),(.123,.077),(.128,.081),
                (.128,.129),(.124,.136),(.104,.136)],48)
            cyl(silver,(.11*s,0,0),(.104*s,0,0),.067)
            for j in range(5):
                y,z=.103*cos(2*pi*j/5),.103*sin(2*pi*j/5)
                cyl('8291a4',(.127*s,y,z),(.13*s,y,z),.012)
    def crane(box,bar):
        a=np.zeros(3)
        b=np.array([0,.60,1.134])
        bar(red,a,b,.27,.274)
        for p in (a,b):
            cyl(red,p-[.134,0,0],p+[.134,0,0],.141)
        cyl(silver,b-[.153,0,0],b+[.153,0,0],.071)
    def hook(box,bar):
        cyl(silver,(0,0,0),(0,-.641,0),.042)
        cyl(silver,(0,-.152,0),(0,-.483,0),.066)
        # Curved J-hook cast around a 1-stud opening.
        turn(silver,(0,-.64,.119),np.array([sc.Z,sc.X,sc.Y]),
             [(.041*sin(a),.119+.041*cos(a)) for a in np.linspace(0,2*pi,17)],40,
             arc=(pi,2*pi-.19))
        cyl(silver,(0,-.668,.235),(0,-.573,.215),.041,.014)
    for name,fn in [('twbody',body),('twroof',roof),('towTire',tire),('twcran',crane),('towHook',hook)]:
        build(name,fn)

def patientHair():
    """Refine a private copy of the disc's classic short black hairpiece."""
    _,_,v,ix,bind,_=G['@15_01'][0]
    p=v[:,:3].astype(float)
    faces=ix.reshape(-1,3).astype(int)
    # Close the two tiny triangular gaps at the left sideburn before
    # subdivision. Find the open edges rather than assuming an index order.
    edges={(i,j) for tri in faces for i,j in zip(tri,np.roll(tri,-1))}
    rim={(i,j) for i,j in edges if (j,i) not in edges}
    caps=[(i,k,j) for i,j in rim for b,k in rim
          if b==j and (k,i) in rim and i<min(j,k)]
    if caps:faces=np.vstack([faces,caps])
    # Two Loop passes preserve the swept fringe and rounded ear recesses.
    for _ in range(2):
        # Some detail levels split vertices at seams and leave an open rim.
        # Apply the Loop boundary rule there, pinning non-manifold corners.
        links={}
        for a,b,c in faces:
            for i,j,k in ((a,b,c),(b,c,a),(c,a,b)):
                links.setdefault((min(i,j),max(i,j)),[]).append(k)
        edge={}
        neighbors=[[] for _ in p]
        boundary=[[] for _ in p]
        new=[]
        for (i,j),opposite in links.items():
            neighbors[i].append(j)
            neighbors[j].append(i)
            edge[i,j]=edge[j,i]=len(p)+len(new)
            if len(opposite)==2:
                new.append((3*(p[i]+p[j])+p[opposite[0]]+p[opposite[1]])/8)
            else:
                boundary[i].append(j)
                boundary[j].append(i)
                new.append((p[i]+p[j])*.5)
        even=[]
        for q,ring,border in zip(p,neighbors,boundary):
            if border or not ring:
                even.append(.75*q+.125*(p[border[0]]+p[border[1]]) if len(border)==2 else q)
                continue
            weight=.625-(.375+.25*cos(2*pi/len(ring)))**2
            even.append(q*(1-weight)+weight*p[ring].mean(axis=0))
        p=np.vstack([even,new])
        refined=[]
        for i,j,k in faces:
            a,b,c=edge[i,j],edge[j,k],edge[k,i]
            refined.extend(((i,a,c),(j,b,a),(k,c,b),(a,b,c)))
        faces=np.array(refined)
    # Restore fitting clearance over the cylindrical head after smoothing.
    p*=np.array([1.06,1.025,1.06])
    a,b,c=p[faces].transpose(1,0,2)
    n=np.zeros_like(p)
    faceNormals=np.cross(b-a,c-a)
    for ids in faces.T:np.add.at(n,ids,faceNormals)
    lengths=np.linalg.norm(n,axis=1,keepdims=True)
    n[lengths[:,0]<1e-12]=[0.,1.,0.]
    n/=np.linalg.norm(n,axis=1,keepdims=True)
    vertices=np.column_stack([p,n,np.zeros((len(p),2))])
    G['~patientHair']=[('',bytes.fromhex('000000ff'),vertices,faces.ravel(),bind,(0,0,b''))]

def rescue(parts3,motion,act,E,ground,path,times):
    start,end=39.0,52.5
    def hatch(box,stud,cyl,bar):
        white='fffaf3'
        for s in (-1,1):
            box(white,(0,-.53,s*.521),(.083,1.055,.103))
            box(white,(0,-.36,s*.26),(.065,.6,.03))
            for j in range(2):cyl(white,(-.042,-.84-.128*j,.354*s),(-.085,-.84-.128*j,.354*s),.045,N=14)
        box(white,(0,-.056,0),(.09,.112,1.064))
        box(white,(0,-.87,0),(.078,.398,1.064))
        box(white,(0,-.36,0),(.066,.66,.075))
        box('293043',(-.05,-.939,0),(.074,.072,.36))
        cyl('637696',(0,0,-.6),(0,0,.6),.047,N=18)
    parts3('rescueHatch',hatch)
    def stretcher(box,stud,cyl,bar):
        box('d8e9f3',(0,.013,0),(2.18,.083,.927))
        box('4aa1c6',(0,.082,0),(2.13,.069,.77))
        box('fffaf1',(-.734,.135,0),(.509,.057,.624))
        for s in (-1,1):
            cyl('c9d1dd',(-1.15,.13,s*.447),(1.15,.13,s*.447),.041,N=14)
            box('304561',(-1.117,.13,s*.447),(.173,.103,.094))
    parts3('rescueBed',stretcher)
    # The tow truck crosses from the right and clips the ambulance's right rear.
    towMoulds(parts3)
    @lru_cache(None)
    def tow(t):
        u=E(t,42.47,43.38)
        z=28.12-6.85*max(0,42.47-t)+2.99*u
        x=24.47-.59*u
        # Fit both axles to the road, including the transition where only
        # one wheel pair is on the hill. The supporting point on a round
        # tire moves towards the uphill side as the chassis pitches up.
        grade=atan2(ground(x,z+.706)-ground(x,z-.856),1.562)
        def axle(dz):
            center=z+dz*cos(grade)-.266*sin(grade)
            return max(ground(x,center+k)+sqrt(.266**2-k*k) for k in (-.067,0,.067))
        front,rear=axle(.706),axle(-.856)
        grade=atan2(front-rear,sqrt(1.562**2-(front-rear)**2))
        floor=(front+rear)*.5+.075*sin(grade)-.266*cos(grade)
        return matrix(-.758,0,-1.39)@matrix(x,floor+.46*sin(pi*u),z,pi+.38*u,rx=grade+.34*sin(pi*u))
    # Throw the roof clear of the occupied cab before it starts tumbling.
    # Its native pivot is a corner, so spin about the plate's centre and
    # land on the open asphalt behind the truck, clear of the tow arm.
    pivot=np.array([.621,.0625,.620])
    roof=matrix(*pivot)@matrix(.13,1.83,.19)@tow(42.54)
    release=E(42.54,42.47,43.38)
    def loose(t):
        if t<=42.54:return matrix(.13,1.83,.19)@tow(t)
        u=E(t,42.54,43.78)
        v=min(1.,(t-42.54)/1.24)
        p=roof[3,:3]*(1-u)+np.array([23.60,2.063,28.11])*u
        p[1]+=10.*v*(1.-v)+.186*abs(sin(pi*E(t,43.78,44.1)))
        return matrix(*-pivot)@matrix(*p,pi+.38*release*(1-u)+1.81*u,rx=2*pi*u+.34*sin(pi*release)*(1-u),rz=2*pi*u)
    motion('twroof',start,end,loose,50)
    def boom(t):
        return matrix(.756,1.269,1.884,rx=-.77*sin(pi*E(t,42.47,43.89))+.14*sin(16*t)*sin(pi*E(t,43,44.6)))
    motion('twcran',start,end,lambda t:boom(t)@tow(t),50)
    def hook(t):
        p=(matrix(0,.60,1.134)@boom(t)@tow(t))[3,:3]
        return matrix(*p,pi+.38*E(t,42.47,43.38),rx=.31*sin(10*t)*sin(pi*E(t,42.47,44.86)))
    motion('towHook',start,end,hook,50)
    for x in (.131,1.381):
        for z in (.684,2.246):
            def wheel(t):
                travel=6.85*min(t-39,3.47)+2.99*E(t,42.47,43.38)
                return matrix(x,.266,z,rx=-travel/.266)@tow(t)
            motion('towTire',start,end,wheel,50)
    # The real Octan panel pops off the tow bed, taking its decal and UVs with it.
    labels=G['~twbody']
    decal=[row for row in labels if row[0]=='octan01.gif']
    if decal:
        G['~twbody']=[row for row in labels if row[0]!='octan01.gif']
        # Clear the mesh cache in case the body was already queued in another scene.
        INDEX.pop('~twbody',None)
        # The far-side print stays on the truck. Set the other one into a white loose tile.
        paint,col,v,indices,m,img=decal[0]
        f=indices.reshape(-1,3)
        selected=v[f,0].mean(1)<.75
        G['~twbody'].append((paint,col,v,f[~selected].reshape(-1),m,img))
        G['~looseOctan']=[(paint,col,v,f[selected].reshape(-1),m,img)]
        def tile(box,stud,cyl,bar):
            box('fffaf2',(.176,.916,2.245),(.08,.408,1.292))
        parts3('looseOctan',tile)
        track('~looseOctan',[tow(t) for t in times(start,42.64,50)],start,42.64)
        def peel(t):
            u=E(t,42.64,43.68)
            center=np.array([.176,.916,2.245,1.])@tow(42.64)
            pt=center[:3]*(1-u)+np.array([25.0,ground(25,29.14)+.05,29.14])*u
            pt[1]+=1.16*sin(pi*u)
            return matrix(-.176,-.916,-2.245)@matrix(*pt,pi+.77*u,rx=2*pi*u,rz=-pi*.5*u)
        motion('looseOctan',42.64,end,peel,50)
    motion('twbody',start,end,tow,50)
    parts3('towCab',towCab)
    motion('towCab',start,end,tow,50)
    # The default actor helper locks hips to the shirt. Keep the mechanic's
    # seated hips level as the torso leans towards the rim.
    driver=np.stack([towDriver(t,E)@tow(t) for t in times(start,end,50)])
    for j in range(10):
        track(f'@15_{j:02}',driver[:,j],start,end)
    def amb(t):
        u=E(t,42.48,43.34);jump=sin(pi*u)
        x=26.12-6.67*max(0,42.48-t)+5.99*u
        z=29.73+.25*E(t,42.46,43.27)
        land=sin(pi*E(t,43.34,43.79))
        front,rear=ground(x+.99,z),ground(x-1.56,z)
        grade=atan2(front-rear,2.55)
        floor=.5*(front+rear)+.285*sin(grade)
        return matrix(x,floor+1.89*jump+.22*land,z,.08*jump,rx=-.24*jump,rz=grade-.73*jump+.142*land)
    # Split just the passenger-side door and inner sill from the native shell.
    # Keep the complete original for the earlier road crossing.
    for paint,col,v,ix,m,img in G['~ambody']:
        f=ix.reshape(-1,3)
        if not paint and col.hex()=='fafafaff':
            q=v[f,:3]
            cut=((q[:,:,2].min(1)>.30)&(q[:,:,0].min(1)<1.22)&
                 (q[:,:,0].max(1)>1.21)&(q[:,:,1].max(1)>.80))
            f=f[~cut]
        G['~ambodyRescue'].append((paint,col,v,f.ravel(),m,img))
    def sill(box,stud,cyl,bar):
        box('fafafa',(1.563,.948,.603),(.624,.499,.054))
        box('fafafa',(.621,.694,.456),(1.248,.024,.327))
        cyl('c2cbd1',(1.232,.708,.612),(1.232,1.178,.612),.038,N=28)
    def cabDoor(box,stud,cyl,bar):
        box('fafafa',(-.622,0,0),(1.207,.484,.066))
        box('b0bacc',(-.972,.094,.047),(.219,.049,.036))
    parts3('ambodyRescue',sill)
    parts3('medicDoor',cabDoor)
    motion('ambodyRescue',start,end,amb)
    def exitDoor(t):
        angle=E(t,43.33,43.59)-E(t,44.65,45.01)
        return matrix(1.232,.953,.61,yaw=-1.71*angle)@amb(t)
    motion('medicDoor',start,end,exitDoor)
    def door(t):
        angle=E(t,42.5,42.87)*1.655+.19*sin(pi*E(t,42.87,43.32))-1.655*E(t,48.87,49.33)
        return matrix(-2.533,1.852,0,rz=-angle)@amb(t)
    motion('rescueHatch',start,end,door,42)
    def bed(t):
        return matrix(-1.28-.39*(E(t,42.65,43.28)-E(t,47.83,48.31)),.841,0)@amb(t)
    motion('rescueBed',start,end,bed)
    # Black-haired patient, lying face up. The head and hair travel as one piece.
    def patient(t):
        p=rest.copy()
        wave(p,0,.04);wave(p,1,.05)
        return p@matrix(.661,.299,0,pi/2,rx=pi/2)@bed(t)
    frames=np.array([patient(t) for t in times(start,end,30)])
    for j in [0,2,4,5,6,7,8,9]:
        track(f'@27_{j:02}',frames[:,j],start,end)
    run=path((44.39,32.36,31.12),(44.47,32.36,31.12),(44.97,30.51,31.01),(45.45,29.1,30.54),
             (46.33,27.15,28.01),(47.48,27.15,28.01),(47.94,27.35,28.29),(48.76,28.49,29.96),(49.33,28.96,29.96))
    def medic(t):
        # One continuous actor track. Turn sideways on the seat, drop out of
        # the open door feet first, then run around the back of the ambulance.
        if t<44.39:
            p=rest.copy()
            swivel=E(t,43.41,43.83)
            step=E(t,43.61,44.06)
            land=E(t,44.03,44.39)
            for j in (0,1):
                rotate(p,[8+j],8+j,rx=1.56*(1-E(t,43.95+.046*j,44.29+.046*j)))
                wave(p,j,(1.13+(-1)**j*.043*sin(3.1*t))*(1-land))
                rotate(p,[4+j,6+j],4+j,rz=(-1)**j*.36*(1-land))
            look(p,.21*E(t,43.3,43.57)*(1-step),.095*(1-land))
            yaw=pi/2*(1+swivel+land)
            x=.651+.147*swivel
            y=.443+.023*sin(pi*step)
            z=.012+1.128*step
            mount=matrix(x,y,z)@amb(t)
            target=np.array([32.36,ground(32.36,31.12),31.12])
            mount[3,:3]=mount[3,:3]*(1-land)+target*land
            return p@matrix(yaw=yaw,s=.865+.135*land)@mount
        x,z=run(t)
        walk=E(t,44.44,44.88)-E(t,46.06,46.36)+E(t,47.82,48.04)-E(t,48.61,48.76)
        pick=E(t,46.34,46.92)-E(t,47.04,47.44)
        lift=E(t,47.01,47.46)-E(t,47.61,47.98)
        turn=-pi/2+1.57*E(t,44.89,46.11)+2.29*E(t,47.01,47.48)-.72*E(t,48.07,48.66)
        hop=sin(pi*E(t,48.47,49.28))
        p=rest.copy()
        for s in (-1,1):
            j=0 if s<0 else 1
            stride=s*.62*sin(11.24*t)*walk
            rotate(p,[8+j],8+j,rx=stride)
            rotate(p,[4+j,6+j],4+j,rz=-s*.38*(E(t,46.47,46.75)-E(t,47.55,47.79)))
            wave(p,j,-.84*stride+1.52*pick+1.93*lift+.53*(E(t,47.37,47.55)-E(t,47.61,47.81))
                 +2.95*E(t,48.36,48.79)-2.21*E(t,48.89,49.36))
        rotate(p,[0,1,3,4,5,6,7],0,rx=-1.04*pick+.18*lift)
        look(p,.21*sin(4*t)*walk,-.18*pick)
        return p@matrix(x,ground(x,z)+.061*abs(sin(11.24*t))*walk+.515*hop,z,turn)
    act(17,start,end,medic)
    def hands(t):
        p=medic(t)
        a,b=(matrix(0,-.145,-.061)@p[k] for k in (6,7))
        return .5*(a[3,:3]+b[3,:3])
    hit=42.75
    p0=patient(hit)[3,3,:3]
    curb=np.array([27.15,ground(27.15,27.25)+.225,27.25])
    def head(t):
        if t<hit:return patient(t)[3]
        if t<46.95:
            u=E(t,hit,43.94)
            xyz=p0*(1-u)+curb*u
            xyz[1]+=1.06*sin(pi*E(t,hit,43.29))+.62*sin(pi*E(t,43.29,43.72))
            q=E(t,46.78,46.95)
            xyz=xyz*(1-q)+hands(t)*q
            return matrix(*xyz,pi/2+3.6*u,rx=(.5+3.5*u)*pi,rz=.26*sin(4*pi*u))
        if t<47.47:return matrix(*hands(t),5.17+2.17*E(t,46.88,47.47))
        if t<47.86:
            u=(t-47.47)/.39
            xyz=(1-u)*hands(47.47)+u*patient(t)[3,3,:3]
            xyz[1]+=.49*sin(pi*u)
            return matrix(*xyz,7.34+.514*u,rx=pi*2.5*u)
        return patient(t)[3]
    patientHair()
    headFrames=np.stack([head(t) for t in times(start,end,50)])
    mount=rest[1]@np.linalg.inv(rest[3])
    track('@27_03',headFrames,start,end)
    track('~patientHair',mount@headFrames,start,end)

