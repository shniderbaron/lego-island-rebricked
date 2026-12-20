"""Brick coping and spur buttresses for the raised banks in bg-tun01.

Read the authored shoulder edges from the same WDB as the course. Distances
along each polygon edge are expressed in studs but the tops are level. A
step is always an integral number of plates. All pieces are visual only.
"""
from math import atan2, cos, sin
import os
from pathlib import Path

import numpy as np

from raceMaterials import groups
from castleKit import Mold, PITCH, SHALE, ASH, INK, RED, STONE, AMBER, crest, arch, fire_tracks


# Snapping targets identify the top vertices, not artificial collision planes.
# Each chain is ordered so local -Z points toward the race. End insets are in
# studs. They leave the turn's takeoff, pyramids and guards' paths clear.
RIDGE = (
    (-252.20,-24.60,76.29), (-270.33,-18.91,85.85),
    (-292.83,-15.16,78.22), (-295.58,-10.54,96.91),
    (-266.39,-22.04,55.04), (-277.76,-20.10,54.04),
    (-294.95,-16.91,39.10), (-313.51,-13.72,38.41),
    (-324.70,-11.85,46.29), (-329.45,-10.97,61.54),
    (-333.01,-10.35,95.72),
)
# The first long ridge faces the vehicle through most of the climb.
RUNS = (
    (2,1,2,1,True),
    (1,0,2,31,False),
    (3,2,3,3,True),
    (4,5,3,1,False),
    (5,6,1,2,True),
    (6,7,2,1,True),
    (7,8,1,6,False),
    (9,10,13,29,True),
)


def banks(root=None):
    if root is None:
        root=Path(os.getenv('ISLAND_SOURCE','../GameData'))
    src=Path(root)/'LEGO'
    blob=(src/'data/WORLD.WDB').read_bytes()
    race=(src/'Scripts/Race/CARRACE.SI').read_bytes()
    earth=np.concatenate([t for color,_,_,t in groups(blob,blob.lower(),race,'bg-tun01')
                          if color=='4a231a'])
    points=earth.reshape(-1,3)
    def anchor(p):
        delta=np.linalg.norm(points-p,axis=1)
        if delta.min()>.03:
            raise ValueError(f'Bank corner missing at {p}')
        return points[delta.argmin()]
    return earth,np.array([anchor(p) for p in RIDGE])


def level_sampler(earth):
    """Barycentric height at a point on the sloping rock, in local stud units."""
    a,b,c=earth.transpose(1,0,2)
    e,f=b-a,c-a
    det=e[:,0]*f[:,2]-e[:,2]*f[:,0]
    ok=abs(det)>1e-6
    det[~ok]=1
    def height(x,z):
        dx,dz=x-a[:,0],z-a[:,2]
        u=(dx*f[:,2]-dz*f[:,0])/det
        v=(dz*e[:,0]-dx*e[:,2])/det
        inside=ok & (u>=-.0001) & (v>=-.0001) & (u+v<=1.0001)
        if not inside.any():
            return None
        return np.max((a[:,1]+u*e[:,1]+v*f[:,1])[inside])
    return height


def wedge(m,x,y,z,width,rise,color):
    """Slope courses. The rear ledge takes studs, the ramp stays smooth."""
    left,right=x-width/2+.012,x+width/2-.012
    strip=[(z-1.5,y-.73),(z-1.5,y+.18),(z+.5,y+rise),(z+1.5,y+rise),(z+1.5,y-.73)]
    a=[(left,j,i) for i,j in strip]
    b=[(right,j,i) for i,j in strip]
    m.face(color,a,(-1,0,0))
    m.face(color,b,(1,0,0))
    for j in range(len(strip)):
        m.face(color,[a[j-1],a[j],b[j],b[j-1]],
               [(0,-1,0),(0,0,-1),(0,1,-1),(0,1,0),(0,0,1)][j])
    for i in range(width):
        m.stud(color,x+i+.5-width/2,y+rise,z+1)


def spur(m,x,level,steps):
    # A short rib of overlapping slopes on the face of the embankment.
    # Terminate as soon as the bank levels out, well above the road.
    previous=level(x,0)
    if previous is None:
        return
    for j in range(steps):
        z=-2.45-2.4*j
        w=4 if j<2 else 2
        samples=[level(x+u,z+t) for u in (-w*.5,0,w*.5) for t in (-1.25,1.1)]
        if None in samples:
            break
        low=min(samples)
        if low<previous-4.8 or previous-low<.42:
            break
        rise=max(1.2,min(3.6,round((previous-low+.24)/.4)*.4))
        wedge(m,x,low+.48,z,w,rise,(SHALE,ASH,SHALE,ASH)[j%4])
        previous=low


def parapet(m,x,y,w,shade):
    # The dark footing is sunk through the shoulder. Each upper face has a
    # discrete bottom course, a grey coping tile and 2x1 tooth bricks.
    m.brick(INK,x,y-3,0,w,3.8,2)
    m.brick(shade,x,y+.8,0,w,2.4,2)
    m.brick(ASH,x,y+3.2,0,w,.8,2.4)
    for i in range(w):
        q=x+i-(w-1)*.5
        if i%4==0:
            span=min(2,w-i)
            m.brick(SHALE,q+(span-1)*.5,y+4,0,span,1.2,2)
        m.stud(SHALE if i%4<2 else ASH,q,y+(5.2 if i%4<2 else 4),-.5)


def pier(m,x,y,blade):
    m.brick(INK,x,y-3.6,0,4,6,3)
    m.brick(SHALE,x,y+2.4,0,4,3.6,3)
    m.brick(RED,x,y+6,0,4,.8,3)
    m.brick(INK,x,y+6.8,0,4,.8,3)
    for side in (-1,1):
        q=x+side*1.5
        m.brick(RED if blade else STONE,q,y+7.6,0,1,1.2,2)
        m.stud(RED if blade else STONE,q,y+8.8,-.5)
    if not blade:
        # Two exposed studs between the stone teeth hold the brazier.
        m.brick(SHALE,x,y+7.6,0,2,.4,2)
        m.torch(x,y+8,0)
    crest(m,x,y+3.8,-1.57,.97)


def lintel(m,x,y):
    # Small raised arched gallery between matched gate piers.
    m.brick(INK,x,y-3.6,0,8,4.4,2)
    m.brick(SHALE,x,y+.8,0,8,1.2,2)
    for side in (-1,1):
        q=x+3*side
        m.brick(SHALE,q,y+2,0,2,4,2)
        m.brick(ASH,q,y+6,0,2,3,2)
    for j in (-1,0,1):
        m.brick(INK,x+j,y+2,0,.23,6,.24)
    m.brick(INK,x,y+4.7,-.18,4,.35,.24)
    arch(m,x,y+6,0,2,2,1,ASH)
    m.brick(RED,x,y+9,0,8,.8,2)
    m.brick(INK,x,y+9.8,0,8,.4,2)
    for i in range(8):
        if i%4==0:
            m.brick(SHALE,x+i-3,y+10.2,0,2,1.2,2)
        m.stud(SHALE if i%4<2 else INK,x+i-3.5,y+(11.4 if i%4<2 else 10.2),-.5)


def build(earth,points,run):
    a,b,start,stop,gate=run
    delta=points[b]-points[a]
    yaw=atan2(delta[2],delta[0])
    length=np.linalg.norm(delta[[0,2]])/PITCH
    span=int(length)-start-stop
    assert span>=12
    center=(start+(length-stop))/2
    anchor=points[a]+delta*(center/length)
    basis=np.array([[cos(yaw),0,sin(yaw)],[0,1,0],[-sin(yaw),0,cos(yaw)]])
    local=(earth-anchor)@basis.T/PITCH
    level=level_sampler(local)
    # Recessed joints conceal uneven stud counts at the ends.
    m=Mold()
    num=span//4
    block=0
    while block<num:
        at_gate=gate and block==num//2-1 and block+2<=num
        width=8 if at_gate else 4
        x=4*block-2*num+width/2
        y=round(level(x,0)/.4)*.4
        # One heraldic shield per pier, only one pier at each bend.
        end_pier=(block==0 and a!=1) or (block==num-1 and b in (0,1,8,10))
        is_pier=end_pier or (block%6==3 and block<num-2 and
                              (not gate or abs(block-num//2)>2))
        if at_gate:
            lintel(m,x,y)
        elif is_pier:
            pier(m,x,y,block%2==0)
        else:
            parapet(m,x,y,width,SHALE if block%3 else ASH)
        # Omit the projecting buttress where the two outside corners meet.
        if (is_pier or at_gate) and not (b==1 and block==num-1):
            spur(m,x,level,3 if (a,b) in ((2,1),(3,2),(9,10)) else 2)
        block+=width//4
    return m,anchor,yaw


def modules(root=None):
    earth,points=banks(root)
    for i,run in enumerate(RUNS):
        yield '~crown%02d'%i,*build(earth,points,run)


def register():
    from cast import G,track,matrix
    for name,shape,anchor,yaw in modules():
        world=matrix(*anchor,yaw)
        G[name]=list(shape.geometry())
        track(name,world,0,1,740)
        if shape.rows.get(AMBER):
            G[name+'_lit']=list(shape.geometry(True))
            track(name+'_lit',world,0,1,742)
        fire_tracks(shape.lights,world)

