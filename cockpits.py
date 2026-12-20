"""Camera-space plastic kits. Original controls remain in the game's control manager."""
from cast import *
from collections import defaultdict


def _unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-12)


def _tread(x,r,angle):
    """Cut into the existing tire envelope. Two longitudinal channels remain."""
    # Five spaced groups instead of one narrow stripe per angular segment.
    # Each has a swept center groove and a shorter cut on each shoulder.
    spacing=2*pi/5
    # Sweep the rings along each groove so the cross section stays crisp
    # as it crosses the shoulders, instead of stepping across triangles.
    sweep=angle-1.45*(np.hypot(x,.018)-.08)
    def slot(offset,width):
        d=(angle-offset+spacing*.5)%spacing-spacing*.5
        return .5+.5*np.cos(pi*np.clip(d/width,-1.,1.))
    outer=np.clip((r-.434)/.04,0.,1.)
    shoulders=np.clip((abs(x)-.068)/.045,0.,1.)
    return r-outer*(.012*slot(.018,.071)+.009*shoulders*slot(.273,.063)),sweep


class _RoundParts:
    """Keep the normals on each turning instead of flattening it in parts3."""
    def __init__(self):
        self.groups=defaultdict(list)

    def turn(self,col,center,basis,profile,count,arc=None,tread=False):
        # Height and radius along the profile. Keep one shared normal at
        # each curved join, but split the planar ends and undercuts.
        h,r=np.array(profile,float).T[:,:,None]
        angle=np.linspace(*(arc or (0.,2*pi)),count+1)[None,:]
        if tread:r,angle=_tread(h,r,angle)
        ring=np.stack([np.cos(angle)*r,h+0*angle,np.sin(angle)*r],axis=2)
        tangent=np.stack([-np.sin(angle),0*angle,np.cos(angle)],axis=2)
        if tread:
            loop=ring[:,:-1]
            direction=np.roll(loop,-1,axis=1)-np.roll(loop,1,axis=1)
            tangent=np.concatenate([direction,direction[:,:1]],axis=1)
        if not arc:ring[:,-1]=ring[:,0]
        side=_unit(np.cross(np.diff(ring,axis=0),tangent[:-1] if tread else tangent))
        lo,hi=side.copy(),side.copy()
        closed=np.allclose(ring[0],ring[-1])
        for j in range(0 if closed else 1,len(side)):
            before,after=side[j-1],side[j]
            smooth=(before*after).sum(-1)>.32
            mid=_unit(before+after)
            hi[j-1,smooth]=mid[smooth]
            lo[j,smooth]=mid[smooth]
        # Keep caps dead flat. Do not blend the crown into the vertical
        # stud wall, or the inner floor into the recessed bore.
        for j in range(len(side)):
            if h[j,0]==h[j+1,0]:
                lo[j]=hi[j]=side[j]
        positions=np.stack([ring[:-1],ring[1:]],axis=1).reshape(-1,3)
        normals=np.stack([lo,hi],axis=1).reshape(-1,3)
        ids=np.arange(len(positions)).reshape(-1,2,count+1)
        a,b=ids[:,0,:-1],ids[:,1,:-1]
        faces=np.stack((a,b,b+1,a,b+1,a+1),axis=-1).reshape(-1,3)
        if arc:
            # Solid planar cuts at both ends of each C grip. The palm,
            # outside and inner bore all have their own outward normals.
            for end,sign in ((0,-1),(-1,1)):
                lip=ring[:-1,end]
                outward=sign*tangent[0,end]
                q=np.vstack([lip,lip.mean(axis=0)])
                ids=np.arange(len(lip))
                fan=np.stack([ids,np.roll(ids,-1),np.full_like(ids,len(lip))],axis=1)
                if np.cross(q[1]-q[0],q[-1]-q[0])@outward<0:fan=fan[:,::-1]
                faces=np.vstack([faces,len(positions)+fan])
                positions=np.vstack([positions,q])
                normals=np.vstack([normals,np.broadcast_to(outward,q.shape)])
        # Do not emit the collapsed triangle on the axis of a closed cap.
        a,b,c=positions[faces].transpose(1,0,2)
        keep=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-12
        data=np.column_stack([positions@basis+center,normals@basis,np.zeros((len(positions),2))])
        self.groups[col].append((data,faces[keep].ravel()))

    def cylinder(self,col,a,b,r,r2=None,N=32):
        from scenery import aim
        axis=np.subtract(b,a)
        length=np.linalg.norm(axis)
        if r2 is None:r2=r
        res=64 if r>=.08 else 40 if r>=.03 else 24
        self.turn(col,a,aim(axis),[(0,0),(0,r),(length,r2),(length,0)],max(N,res))

    def stud(self,col,p,r=.095,N=36):
        self.turn(col,p,np.eye(3),[(0,r),(.46*r,r),(.53*r,.965*r),
                                   (.56*r,.88*r),(.56*r,0)],max(N,48))

    def append(self,key):
        for col,pieces in self.groups.items():
            offsets=np.cumsum([0]+[len(v) for v,i in pieces])
            vertices=np.vstack([v for v,i in pieces]).astype('<f4')
            indices=np.concatenate([i+k for k,(v,i) in zip(offsets,pieces)])
            G[key].append(('',bytes.fromhex(col+'ff'),vertices,indices,matrix(),(0,0,b'')))
        self.groups.clear()

def cockpit_kits(parts3):
    import scenery
    navy='111c31';rubber='161b23';r='d91421';red='f31a22';blue='084ea3';light='459dde'
    white='f2f6fc';steel='a6b3c1';charcoal='384255';yellow='ffbe10';gold='ffca16';amber='ff7906'
    dark='081321';mint='57fcca';ice='6ceaff';glow='fff28b'
    rounded=_RoundParts()
    box,stud,cyl,bar=scenery.box,rounded.stud,rounded.cylinder,scenery.bar
    def item(i,fn):
        name='kit%d'%i
        parts3(name,lambda *a:fn())
        rounded.append('~'+name)
        if i==133:
            from classicPie import pizza
            G['~'+name].extend(pizza(0.,.381,-pi/2,(-.588,-.718,1.317)))
        track('~'+name,matrix(),0,1,i)
    def button(col,x,y,z,R=.055):
        cyl(col,(x,y,z+.032),(x,y,z-.016),R,R*.95,24)
    def rail(col,x,y,z,w,length,height=.09):
        box(col,(x,y,z),(w,height,length))
        for i in range(max(1,int(round(w/.16)))):
            sx=x+(i-(max(1,round(w/.16))-1)/2)*.16
            stud(col,(sx,y+height*.5,z),.048,N=18)
    def gauge(x,y,z,radius,col=ice):
        for color,d,scale in [(rubber,0,1.13),(steel,-.017,1.05),(navy,-.036,.966)]:
            button(color,x,y,z+d,radius*scale)
        for j in range(17):
            a=(-.74+1.48*j/16)*pi
            v=np.array([sin(a),cos(a),0])*radius
            p=np.array([x,y,z-.057])
            bar(red if j>=13 else (col if j%4==0 else white),p+v*(.64 if j%4==0 else .76),p+v*.906,.010 if j%4 else .016)
        button(steel,x,y,z-.077,.028)
    def dial():
        bar(red,(0,-.031,0),(0,.125,0),.015,.018)
        button(yellow,0,0,-.01,.025)
    item(101,dial)
    # Stud pitch, plate height and bar bore are shared across the two builds.
    # A four-stud hull takes a two-stud console and two one-stud shoulders.
    P=.48
    def slope(c,x,z0,z1,y0,y1,bottom,width):
        # A pitched top, vertical ends and a flat seating face. All dimensions in kit space.
        v=np.array([[x+side*width*.5,h,z] for side in (-1,1)
                    for z,y in [(z0,y0),(z1,y1)] for h in (bottom,y)])
        for ids in ([0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[1,5,7,3],[0,2,6,4]):
            face=v[list(ids)][scenery.triidx].reshape(-1,3,3)
            n=np.cross(face[0,1]-face[0,0],face[0,2]-face[0,0])
            if n@(face.mean((0,1))-v.mean(0))<0:face=face[:,::-1]
            scenery.emit(c,face.reshape(-1,3))
    def pin(col,x,y,z):
        rounded.turn(col,(x,y,z),np.eye(3),
            [(0,.139),(.077,.139),(.0834,.1364),(.086,.13),(.086,.094),
             (.084,.091),(.079,.0895),(.071,.089),(.014,.089),(.014,0)],80)
    # PilotView steers kit 111 about its cross-pin. The bearing axis follows
    # the combined yaw and lean, with a little clearance for the compound turn.
    ski_pivot=np.array([0.,-.484,1.523])
    ski_pin=np.array([0.,-.177,-.282])
    ski_axis=scenery.aim([0.,-.2,.106])
    def jetski():
        # Red molded hull, white rub rail, blue accent plate and two raked engine covers.
        box(r,(0,-1.146,2.45),(2.4,.45,1.96))
        box(white,(0,-.945,2.47),(2.42,.135,1.95))
        box(blue,(0,-.865,2.53),(2.39,.05,1.84))
        slope(red,0,1.78,3.26,-.578,-.811,-.88,1.914)
        slope(white,0,2.24,3.25,-.638,-.797,-.836,.946)
        for s in (-1,1):
            # Cut the starboard coaming back to the shelf. Its original tip
            # masked the start of the progress track behind the right forearm.
            slope(r,s*1.122,1.51 if s<0 else 1.944,2.96,-.666 if s<0 else -.724,-.852,-1.107,.326)
            for i in range(2):pin(red,s*.72,-.667-i*.075,2.20+i*P)
            gauge(s*.61,-.724,1.717,.152,ice if s<0 else yellow)
        # Instrument shroud and the central handlebar socket.
        box(r,(0,-.816,1.88),(1.918,.54,.176))
        box(rubber,(0,-.746,1.761),(1.71,.389,.101))
        box(blue,(0,-.883,1.676),(.864,.147,.22))
        box(red,(0,-.71,1.684),(.798,.298,.142))
        button(rubber,0,-.747,1.594,.111);button(yellow,0,-.747,1.569,.079)
        # Only the circular socket stays on the deck. Its recessed bore
        # accepts the stem below the moving hinge without masking the button.
        rounded.turn(rubber,ski_pivot,ski_axis,
            [(.133,0),(.133,.040),(.104,.040),(.104,.084),
             (.106,.089),(.111,.091),(.128,.091),(.151,.074),(.151,0)],64)
        # Side decks come off the same rub rail. The race map clips onto the starboard deck.
        for s in (-1,1):
            box(white,(1.467*s,-1.01,2.137),(.528,.166,.859))
            slope(r,s*1.472,1.82,2.569,-.854,-.899,-.942,.546)
            pin(red,s*1.443,-.882,2.292)
    item(110,jetski)
    def skiShelf():
        box('222f42',(1.465,-.833,1.934),(.557,.205,.157))
        box(blue,(1.457,-.934,1.887),(.574,.072,.265))
        box(r,(1.345,-.969,1.793),(.65,.116,.278))
    item(129,skiShelf)
    def controls():
        # 30031. The pin is held between rounded clevis ears with daylight through the slot.
        grey='636971'
        cyl(grey,(-.412,0,0),(.412,0,0),.099,N=40)
        for s in (-1,1):
            rounded.turn(grey,np.array([s*.387,0,0]),scenery.aim([s,0,-.207]),
                  [(0,0),(0,.098),(.626,.098),(.651,.095),(.676,.086),(.701,.064),(.718,.035),(.724,0)],64)
            a=np.array([s*.227,0.,0.]);b=ski_pin+a
            bar(grey,a,b,.153,.179)
            cyl(grey,b-[.077,0,0],b+[.077,0,0],.101,N=36)
        cyl(grey,ski_pin-[.196,0,0],ski_pin+[.196,0,0],.071,N=32)
        # The barrel, neck and pin belong to the fork, not the hull. The
        # narrow visible pin lands on either side stay equal at full lock.
        rounded.turn(charcoal,ski_pin,scenery.aim(scenery.X),
            [(-.128,.073),(-.128,.086),(-.126,.090),(-.122,.092),
             (.122,.092),(.126,.090),(.128,.086),(.128,.073),(-.128,.073)],64)
        rounded.turn(charcoal,ski_pin,ski_axis,
            [(.074,0),(.074,.052),(.089,.065),(.092,.065),(.096,.060),(.096,.034),
             (.116,.034),(.116,0)],64)
    item(111,controls)
    def car():
        # Open-wheel chassis. The yellow 2x3 sloped nose locks into the red axle carrier.
        box(rubber,(0,-1.104,2.454),(1.92,.232,1.992))
        box(r,(0,-.963,2.447),(1.92,.142,1.98))
        box(dark,(0,-.951,2.805),(2.79,.143,.332))
        cyl(charcoal,(-1.39,-.949,2.805),(1.39,-.949,2.805),.095,N=20)
        slope(yellow,0,1.997,3.42,-.538,-.837,-.899,.956)
        slope(red,0,2.022,3.409,-.535,-.827,-.86,.244)
        for s in (-1,1):
            # Each 1x2 shoulder runs straight into its sloping yellow side rail.
            slope(gold,s*.72,1.97,2.944,-.576,-.866,-.917,.474)
            box(yellow,(s*.72,-.624,2.016),(.474,.15,.302))
            pin(yellow,s*.72,-.55,2.006)
            box(r,(s*1.077,-.874,2.033),(.231,.258,.606))
            slope(yellow,s*1.077,1.657,2.335,-.592,-.647,-.753,.235)
            box(r,(s*1.25,-.985,1.749),(.579,.327,.96))
            box(yellow,(s*1.25,-.751,1.749 if s<0 else 1.939),(.575,.143,.955 if s<0 else .575))
            for z in ([1.512,1.99] if s<0 else [1.99]):pin(yellow,s*1.303,-.682,z)
            for y in [-.852,-.98]:
                bar(steel,(s*.831,y,2.17),(s*1.306,-.944,2.79),.074,.068)
        # Black binnacle, instrument tiles and the 1 x 2 steering stand.
        box('222831',(0,-.794,1.883),(1.903,.415,.223))
        box(rubber,(0,-.603,1.871),(1.896,.054,.172))
        box(rubber,(0,-1.01,1.851),(1.91,.141,.283))
        # Instrument bricks slide onto the front of this carrier.
        box(rubber,(0,-.818,1.832),(1.89,.365,.182))
        box(charcoal,(0,-1.009,1.688),(.955,.221,.443))
        box(rubber,(0,-.836,1.703),(.263,.35,.236))
        cyl(rubber,(0,-.814,1.815),(0,-.673,1.416),.121,N=36)
        box(rubber,(0,-.616,1.701),(.673,.126,.127))
        for i in range(9):
            box('344455',((i-4)*.064,-.614,1.633),(.047,.053,.016))
    item(120,car)
    def instrument(accent):
        # A single opaque one-stud square back for the bezel, dial, marks and needle.
        box('171e28',(0,-.019,.060),(.44,.431,.125))
        box('0c121a',(0,-.009,-.002),(.423,.407,.021))
        cyl('8593a1',(0,0,-.009),(0,0,-.018),.188,.183,N=52)
        gauge(0,0,-.021,.154,accent)
    item(126,lambda:instrument(ice))
    item(127,lambda:instrument(yellow))
    def sidepod():
        # The race computer replaces the forward stud on the right-side plate.
        box(rubber,(1.27,-.818,1.661),(.626,.267,.277))
        box(charcoal,(1.269,-.706,1.64),(.604,.164,.24))
    item(128,sidepod)
    def rim():
        # Continuous three-spoke wheel, dished spokes and a recessed center pin.
        rounded.turn(rubber,np.zeros(3),scenery.aim([0,0,1]),
              [(.057*sin(t),.39+.057*cos(t)) for t in np.linspace(0,2*pi,33)],112)
        for j in range(3):
            a=2*pi*j/3.
            u=np.array([sin(a),-cos(a),0])
            bar(rubber,u*.05+[0,0,.045],u*.395,.082,.059)
        cyl(rubber,(0,0,.099),(0,0,-.012),.126,.121,N=40)
        cyl('2c3034',(0,0,-.012),(0,0,-.025),.096,.091,N=40)
        button('080b10',0,0,-.011,.041)
    item(121,rim)
    def tire():
        # The local X axle stays at the origin. PilotView spins the entire
        # tire, tread and hub as one unit, including during steering.
        side=[(.237,.292),(.237,.427),(.23,.458),(.209,.48),(.165,.492),
              (.128,.492),(.106,.492),(.092,.492),(.084,.48),(.073,.48),
              (.068,.492),(.044,.492),(.022,.492)]
        profile=[(-x,r) for x,r in side]+[(0,.492)]+side[::-1]+[(-.237,.292)]
        rounded.turn('16181d',np.zeros(3),scenery.aim([1,0,0]),profile,240,tread=True)
        cyl('969da3',(-.228,0,0),(.228,0,0),.299,N=36)
        for side in (-1,1):
            cyl(charcoal,(side*.229,0,0),(side*.243,0,0),.242,N=32)
            cyl(red,(side*.242,0,0),(side*.264,0,0),.094,N=24)
            for j in range(6):
                t=j*pi/3;u=.176*cos(t);v=.176*sin(t)
                cyl(steel,(side*.242,u,v),(side*.251,u,v),.041,N=12)
    item(122,tire)
    item(123,lambda:box(mint,(0,0,0),(.046,.05,.017)))
    item(124,lambda:box(yellow,(0,0,0),(.046,.05,.017)))
    item(125,lambda:box(red,(0,0,0),(.046,.05,.017)))
    def heli():
        rail(blue,0,-1.08,2.13,2.88,.356,.661)
        rail(navy,0,-.738,2.04,2.56,.21,.167)
        rail(blue,0,-.63,2.1,1.44,.195,.091)
        for s in (-1,1):
            bar(blue,(s*1.26,-.721,1.77),(s*1.71,1.39,1.987),.128,.148)
            bar(steel,(s*1.196,-.705,1.69),(s*1.666,1.39,1.89),.035,.048)
            rail(white,s*1.12,-.725,1.75,.32,.185,.113)
            gauge(s*.572,-.775,1.84,.174)
            for k in range(4):
                button([glow,red,mint,ice][k],s*(.846+k*.091),-.699,1.624,.033)
            box(steel,(s*.64,-.974,1.678),(.41,.081,.126))
            for j in range(3):box((r,yellow,rubber)[j],(s*(.51+.124*j),-.929,1.582),(.081,.086,.074))
        box(rubber,(0,-.784,1.852),(.76,.488,.124))
        box('034649',(0,-.774,1.77),(.672,.384,.045))
        for k in range(9):box('0a7778',((k-4)*.072,-.77,1.744),(.006,.344,.007))
        for j in range(5):box('0a7778',(0,-.77+(j-2)*.072,1.743),(.614,.006,.008))
        button(mint,.139,-.673,1.72,.017)
        button(yellow,-.241,-.865,1.72,.022)
        for i in range(3):button(mint,(i-1)*.048,-.557,1.864,.013)
    item(130,heli)
    def joystick():
        cyl(steel,(0,-.45,0),(0,.15,0),.058,N=20)
        cyl(rubber,(0,-.231,0),(0,.143,0),.081,N=24)
        box(navy,(0,.18,0),(.178,.132,.19));stud(red,(0,.246,0),.066,N=16)
        button(yellow,0,.177,-.119,.044)
    item(131,joystick)
    item(132,lambda:bar(mint,(0,0,0),(0,.159,0),.012))
    # Act 3 dashboard. Position each molded symbol over its native input hotspot.
    def controls():
        for side in (-1,1):
            box(navy,(.612*side,-.698,1.456),(.296,.61,.106))
            box(white,(.612*side,-.701,1.394),(.261,.572,.058))
        for k in (-1,1):
            y=-.43-k*.062
            for side in (-1,1):
                bar(blue,(-.604,y-.022*k,1.348),(-.604+.064*side,y+.026*k,1.348),.025,.024)
        button(steel,-.588,-.718,1.34,.107)
        button(steel,.577,-.531,1.337,.079)
        button(white,.577,-.531,1.311,.067)
        box(r,(.577,-.549,1.284),(.022,.057,.022))
        button(r,.577,-.505,1.274,.013)
        button(steel,.59,-.713,1.34,.099)
        button('994116',.59,-.713,1.317,.085)
        button('e19234',.59,-.71,1.292,.074)
        button(navy,.59,-.71,1.276,.027)
        for i in range(14):button(rubber,.50+(i%7)*.034,-.395-.035*(i//7),1.337,.015)
    item(133,controls)
    item(134,lambda:button(red,0,0,0,.013))
    # One-piece open C grips. The dark cuff meets the closed back of each palm.
    # Their axes follow the control, independently of the angle of the sleeve.
    from race_console import module
    module(item,cyl)
    def hand(bore):
        profile=[(-.084,bore),(-.094,bore+.009),(-.094,.139),(-.09,.146),(-.083,.15),
                 (.083,.15),(.09,.146),(.094,.139),(.094,bore+.009),(.084,bore),(-.084,bore)]
        rounded.turn(gold,np.zeros(3),np.array([-scenery.Z,scenery.X,-scenery.Y]),
                     profile,88,arc=(-2.30,2.30))
    item(140,lambda:hand(.082))
    item(144,lambda:hand(.059))
    item(145,lambda:hand(.101))
    for i,col in enumerate((white,r,blue)):
        def arm():
            for a,b,rad,col2 in [(0,.064,.101,rubber),(.064,.108,.114,white),(.108,.64,.13,col),(.64,.9,.169,col)]:
                cyl(col2,(0,-.084-a*.61,-.111-a*.792),(0,-.084-b*.61,-.111-b*.792),rad,rad*1.06,N=22)
        item(141+i,arm)
    item(147,lambda:button(red,0,0,0,.052))
    # Keep the five first-person rigs above traffic (220-269), signals and
    # the route (299). Match PlayerRigFirst in Pilot.inl, including its leg.
    from walkingRig import register as walking_rig
    walking_rig()
    # An external bow light with two round lenses. Reused on moving cars.
    def lightpair():
        for s in [-1,1]:
            button(rubber,.477*s,0,0,.127);button('ffefac',.477*s,0,-.052,.107)
    item(151,lightpair)

