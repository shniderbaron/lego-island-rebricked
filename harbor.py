"""Boat berths, paths through the sheltered channel, wake particles and chimney."""
from math import pi,atan2,sin,cos
import numpy as np
from cast import matrix,track,rest,sit,wave,rotate
from inspectscene import g
# Inshore craft float between the beach and the action channel. The rest
# sit outside the entire marked jet circuit, beyond even the outer turns.
moorings=[
    ('white',-37.15,-66.8,.25,1.,0),
    ('canoe',-27.,-66.3,.19,1.,3),
    ('raft',-15.5,-65.0,-.33,1.,1),
    ('blue',-4.6,-68.0,-.235,1.,4),
    ('dinghy',8.2,-64.5,.09,1.,6),
    ('white',20.5,-67.0,-.26,1.,2),
    ('canoe',31.,-69.9,-.34,1.,7),
    ('blue',42.,-127.,-.23,1.,0),
    ('dinghy',-3.,-125.,.08,1.,5),
    ('raft',-90.,-99.,.23,1.,2),
    ('blue',-76.,-109.,.38,1.,6),
    ('white',-133.,-17.,1.51,1.,1),
    ('raft',-71.,74.,.38,1.,0),
    ('blue',2.,73.,.77,1.,2),
    ('canoe',66.,70.,-.42,1.,1),
    ('white',131.,-48.,1.19,1.,3),
    ('dinghy',131.,2.,1.24,1.,4),
]
def routes():
    from opening import path
    # The short approach used to reverse course directly in front of the lens.
    # Take a continuous turn away from the sandbar and the moored boards instead.
    yield path((2,-2,-1.71,-76),(4.6,-26,-1.67,-73.7),(5.53,-34.1,-1.66,-73.6),
               (6.12,-38,-1.66,-72.85),(6.62,-41.3,-1.69,-71.),(7.49,-44,-1.67,-67.4)),3.,7.35
    yield path((51,123,-1.66,-74),(53,117,-1.66,-68),(56,108,-1.68,-59.5),
               (58.9,92,-1.6,-66),(60,88,-1.63,-76)),53.,59.4
    yield path((62,91,-1.66,-113),(64,80,-1.67,-106),(66,71,-1.68,-104),
               (67.3,61,-1.71,-96.9),(68.3,52,-1.73,-87.3),(69.81,38,-1.66,-78.5),
               (70.8,29,-1.68,-76.5),(72.1,19,-1.64,-79.4),(74.1,1,-1.65,-76)),63.5,73.7
def pursuit():
    from opening import path
    for j in range(2):
        # Follow the shoreline rather than aiming through the headland.
        offset=j*2.76
        yield path((64.5,89,-1.91,-110-offset),(66,79,-1.91,-102-offset),
                  (67.4,66.9,-1.91,-99.22-offset),(68.44,56.6,-1.91,-90.8-offset),
                  (69.7,43.2,-1.91,-81.5-offset),(71.65,25,-1.91,-79.-offset)),65.03+.21*j,70.48+.21*j
def action():
    from opening import E,along,act,motion
    track('~froth',matrix(),0,1,180)
    def trail(path,a,b,small=False):
        # Each block has its own launch time and rests in world space as the
        # hull turns. No particle is interpolated from its far end to the bow.
        period=.0305 if small else .0198
        for j,born in enumerate(np.arange(a,b,period)):
            life=(.51 if small else .759)*(.95+.115*sin(7.4*j))
            side=1 if j%2==0 else -1
            stage=along(path,born)
            wake=min(E(born,a,a+.58),1-E(born,b-.85,b-.21)) if small else 1.
            if wake<.014:continue
            shape=(.64 if small else 1.06)*(.67+.42*abs(cos(j*1.91)))*wake
            def foam(t):
                q=(t-born)/life
                width=(.22+.64*q if small else .49+1.62*q)+.089*sin(j*1.9)
                h=-1.88+.031+shape*(.27+.16*sin(3.21*j))*sin(pi*q)
                return matrix(side*width,h-stage[3,1],(.83 if small else 1.25)+q*.45,
                              yaw=j+q*4.7,rx=q*4,rz=q*2.7+j,
                              s=max(.001,shape*(1.-q**3)*E(q,0,.1)))@stage
            motion('froth',born,born+life,foam,35)
    for ship,a,b in routes():
        def ski(t):
            bank=np.clip((along(ship,t+.15)[0]@along(ship,t-.15)[2])*.47,-.13,.13)
            return matrix(0,.082*sin(t*5.4),0,rz=bank+.075*sin(3*t),rx=-.12+.058*sin(6*t))@along(ship,t)
        def racingFan(t):
            # Back studs are at .466 and .779. Feet sit on the deck,
            # both hands wrap the bar at y=.987 and z=.300 in hull space.
            p=rest.copy()
            wave(p,0,2.024);wave(p,1,2.024)
            rotate(p,[0,1,3,4,5,6,7],0,rx=-.26)
            rotate(p,[1,3],3,rx=.19,yaw=.067*sin(t*3))
            return p@matrix(0,.065,.797,s=.951)@ski(t)
        # Sample rider and craft on the same clock through tight turns.
        from lips import person
        from opening import times
        person(7,[racingFan(t) for t in times(a,b,60)],a,b)
        motion('jsuser',a,b,ski,60)
        trail(ship,a,b)
    for j,(fn,a,b) in enumerate(pursuit()):
        def shark(t):
            up=E(t,a,a+.83);down=E(t,b-1.04,b-.07)
            h=-1.61*(1-up+down)+.065*sin(5*t+j)
            return matrix(0,h,0,.109*sin(7.1*t+j),rx=.19*sin(pi*up)-.266*sin(pi*down))@along(fn,t)
        motion('shkbody',a,b,shark,60)
        motion('shkhead',a,b,lambda t:matrix(0,.127,-.348,rx=.086+.092*sin(t*7))@shark(t),60)
        trail(fn,a,b,True)

def popcorn():
    """A single translucent shell so the lobes don't show through each other."""
    from cast import G
    lobes=np.array([(-.096,.092,.014,.116),(.087,.076,-.03,.126),
                    (.017,.14,.07,.108),(-.04,.172,-.056,.097),(0,.004,0,.121)])
    center=np.array([0.,.112,0.])
    # Every sphere contains the origin of these rays. Solve the outside of a
    # soft union and use its gradient for seamless normals across the valleys.
    spokes,rows=64,40
    phi=np.linspace(0,2*pi,spokes,endpoint=False)
    radial=np.stack([np.cos(phi),np.zeros(spokes),np.sin(phi)],axis=1)
    up=np.array([0.,1.,0.])
    elev=np.linspace(-1.098,pi/2,rows+1)[:-1,None,None]
    rays=(np.cos(elev)*radial+np.sin(elev)*up).reshape(-1,3)
    rays=np.vstack([rays,up])
    def field(distance):
        p=center+rays*distance[:,None]
        delta=p[:,None,:]-lobes[:,:3]
        length=np.linalg.norm(delta,axis=2)
        weight=np.exp(85.*(lobes[:,3]-length))
        return p,delta,length,weight
    lo=np.zeros(len(rays))
    hi=np.full_like(lo,.35)
    for _ in range(25):
        inside=field((lo+hi)*.5)[3].sum(axis=1)>1.
        mid=(lo+hi)*.5
        lo,hi=np.where(inside,mid,lo),np.where(inside,hi,mid)
    p,delta,length,weight=field((lo+hi)*.5)
    n=(delta*(weight/length)[:,:,None]).sum(axis=1)
    n/=np.linalg.norm(n,axis=1)[:,None]
    # Round over both lips of the molded socket and close the inner recess.
    # The final ring shares its edge with the bottom latitude of the plume.
    rings=[(-.075,.056,0.,-1.),(-.081,.063,-1.,0.),
           (-.119,.063,-1.,0.),(-.127,.069,-.6,-.8),
           (-.129,.08,0.,-1.),(-.125,.09,.7,-.714),
           (-.119,.093,1.,0.),(-.090,.093,1.,0.)]
    xyz=np.vstack([-.075*up,*[h*up+r*radial for h,r,_,_ in rings],p])
    normals=np.vstack([-up,*[x*radial+y*up for _,_,x,y in rings],n])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    v=np.column_stack([xyz,normals,np.zeros((len(xyz),2))])
    ix=[]
    for i in range(spokes):
        j=(i+1)%spokes
        ix.extend((0,1+i,1+j))
        for k in range(rows+len(rings)-1):
            a=1+k*spokes+i
            b=1+k*spokes+j
            ix.extend((a,a+spokes,b+spokes,a,b+spokes,b))
        ix.extend((a+spokes,len(v)-1,b+spokes))
    # parts3 derives one normal per triangle. Register the indexed mesh
    # directly so cast.geom retains the smooth per-vertex normals in Cast.bin.
    G['~ovenSteam']=[('',bytes.fromhex('fffef3ff'),v,np.asarray(ix,dtype='<u4'),matrix(),(0,0,b''))]

def shoreline(parts3):
    from flotilla import fleet
    fleet(parts3,moorings)
    popcorn()
    base=g['pizza'][0][4]
    for j in range(6):
        def puff(q):
            u=.14*q+1.16*q*q
            s=.05+1.15*min(1,q*7)*(1-.88*q**3)
            return matrix(3.502+u+.075*sin(q*8+j*2.17),4.25+2.75*q,
                          1.25+.114*sin(j*7.33+q*6)+.27*q,yaw=j+q*3,rz=.65*sin(3*q+j),rx=.28*q,s=s)@base
        track('~ovenSteam',[puff(q) for q in np.linspace(0,1,95)],j*.68,j*.68+4.08,1)

