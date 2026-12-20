"""Loose-armed classic skeleton. All dimensions in island world units, forward -Z."""
from math import sin,cos,pi
import numpy as np
from scenery import V,X,Y,Z,I,spindle,cylinder,emit,panel,box,aim
WHITE='fffdf4'
PRINT='0b0a11'
def loop(radius):
    a=np.arange(32)*pi/16
    return np.stack((radius*np.cos(a),radius*np.sin(a)),axis=1)
def join(c,a,b,reverse=False):
    a,b=np.array(a),np.array(b)
    v=np.stack([a,b,np.roll(b,-1,axis=0),np.roll(a,-1,axis=0)],1)
    emit(c,v[:,[0,1,2,0,2,3] if not reverse else [2,1,0,3,2,0]])
def cap(c,ring,normal):
    m=ring.mean(0)
    for p,q in zip(ring,np.roll(ring,-1,axis=0)):
        emit(c,[m,p,q] if np.dot(np.cross(p-m,q-m),normal)>0 else [m,q,p])
def sweep(c,line,w,d,b=.006):
    # Rectangular section with molded fillets. The broad faces are flat.
    arc=np.linspace(0,pi/2,4)
    sec=V([(sx*(w/2-b)+b*cos(a+j*pi/2),sy*(d/2-b)+b*sin(a+j*pi/2))
           for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for a in arc])
    t=np.gradient(V(line),axis=0)
    t/=np.linalg.norm(t,axis=1)[:,None]
    sides=np.cross(Z,t)
    sides/=np.linalg.norm(sides,axis=1)[:,None]
    rings=[V(p)+sec[:,0,None]*s+sec[:,1,None]*np.cross(f,s) for p,s,f in zip(line,sides,t)]
    for p,q in zip(rings,rings[1:]):join(c,p,q,True)
    cap(c,rings[0],-t[0]);cap(c,rings[-1],t[-1])
def collar(x,y,z,r,h,axis=Y):
    spindle(WHITE,V((x,y,z)),aim(axis),[(-h/2,0),(-h/2,r-.007),(.006-h/2,r),(h/2-.006,r),(h/2,r-.007),(h/2,0)],24)
def torso():
    collar(0,.787,0,.055,.598)
    for y in [.581,.639,.695,.769,.837,.914,.982,1.039]:
        collar(0,y,0,.067,.035)
    collar(0,1.068,0,.114,.052)
    # Four bridges along the sternum with three open arches, returned at the sides.
    for height,depth,width in [(1.038,.012,.389),(.979,.052,.398),(.906,.083,.424),(.808,.109,.442)]:
        inside=height==.808
        arc=np.linspace(-1,1,31)
        curve=1-np.sqrt(np.maximum(0,1-(arc*.995)**2)) if inside else arc**2
        line=[(u*width/2,height-depth+depth*h,-.024-.029*(1-u*u)) for u,h in zip(arc,curve)]
        sweep(WHITE,line,.048 if inside else .045,.158,.01)
    for s in (-1,1):
        sweep(WHITE,[(s*.217,.795,-.024),(s*.215,.866,-.024),(s*.19,1.018,-.024),(s*.184,1.042,-.022)],.054,.157,.009)
        collar(s*.244,.988,0,.043,.103,X)
        collar(s*.207,.444,0,.068,.026,X)
        sweep(WHITE,[(s*.064,.548,0),(s*.064,.444,0)],.039,.126)
    sweep(WHITE,[(-.233,.557,0),(.233,.557,0)],.066,.155,.013)
    collar(0,.446,0,.042,.43,X)

def skull():
    # Hollow stud and top bevel share the same lathed shell. Printed features
    # follow the radius around the forehead and the bevel under the cheekbones.
    profile=[(1.075,.107),(1.080,.139),(1.089,.158),(1.104,.172),(1.125,.183),(1.149,.187),
             (1.333,.187),(1.351,.184),(1.372,.174),(1.391,.152),(1.400,.132),
             (1.402,.094),(1.459,.094),(1.469,.086),(1.469,.066),(1.462,.060),(1.414,.060)]
    off=.013
    spindle(WHITE,V((0,off,0)),I,[(1.075,0)]+profile+[(1.414,0)],56)
    def pt(x,y):
        r=np.interp(y,*np.array(profile[:10]).T)+.00225
        return V((sin(x/.187)*r,y+off,-cos(x/.187)*r))
    def ink(path):
        # Winding toward viewer independent of the direction of each stroke.
        for p,q in zip(path,path[1:]):
            for a,b,d in ((p[0],p[1],q[1]),(p[0],q[1],q[0])):
                if (b[0]-a[0])*(d[1]-a[1])>(b[1]-a[1])*(d[0]-a[0]):b,d=d,b
                emit(PRINT,[pt(*a),pt(*b),pt(*d)])
    def oval(x,y,w,h):
        ink([((x+w*cos(a),y-h*sin(a)),(x+w*cos(a),y+h*sin(a))) for a in np.linspace(0,pi,21)])
    def stroke(start,end,w):
        x,y=start;dx,dy=V(end)-start
        v=V((-dy,dx))*w/np.hypot(dx,dy)
        ink([(p-v,p+v) for p in np.linspace(start,end,10)])
        for p in (start,end):oval(*p,w,w)
    for s in [-1,1]:
        oval(s*.078,1.260,.052,.054)
        for a,b in [((0,1.132),(.060*s,1.132)),((.060*s,1.132),(.097*s,1.147)),
                    ((.097*s,1.147),(.113*s,1.184)),((.113*s,1.184),(.153*s,1.196))]:
            stroke(a,b,.012)
        for x in (.017,.053):
            stroke((x*s,1.112),(x*s,1.154),.0095)
    # A single chord between the nostril edges tunnels through the round
    # head. Keep eight strips in contact along the width of the print.
    widths=[(1.176,.025),(1.178,.031),(1.187,.035),(1.193,.034),(1.234,.009),(1.238,.004),(1.239,0)]
    for i in range(-4,4):
        ink([((w*i/4,y),(w*(i+1)/4,y)) for y,w in widths])
def leg():
    # Each foot has four molded toe ridges, a round ankle and an axle socket.
    sweep(WHITE,[(-.098,.056,-.017),(.098,.056,-.017)],.112,.188,.017)
    for x in (-.075,-.025,.025,.075):
        sweep(WHITE,[(x,.016,-.105),(x,.084,-.105),(x,.103,-.094)],.042,.052,.013)
    collar(0,.248,0,.052,.316)
    collar(0,.202,0,.089,.089)
    collar(0,.445,0,.088,.119,X)
    collar(0,.385,0,.064,.094)
def arm():
    spindle(WHITE,V((0,0,0)),I,[(-.364,0),(-.364,.056),(-.333,.056),(-.330,.081),
           (-.323,.089),(-.26,.089),(-.255,.083),(-.254,.057),(-.148,.057),(-.147,.075),
           (-.135,.079),(-.023,.079),(.002,.076),(.029,.06),(.041,.04),(.049,0)],24)
    collar(0,-.373,0,.058,.111)
    t=np.linspace(-2.17,2.17,33)
    sweep(WHITE,[(.081*sin(a),-.487+.081*cos(a),0) for a in t],.043,.079,.009)
