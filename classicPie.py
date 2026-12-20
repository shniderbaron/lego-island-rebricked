"""The same printed two-stud round tile in hands, on the storefront and in flight."""
from functools import lru_cache
from math import pi, cos, sin
import numpy as np
from cast import G, matrix, track

@lru_cache(None)
def print_face():
    # Sample a polar print directly into RGBA. Rounded scallops, small pieces
    # of herb and negative yellow lines are ink on a single flat tile face.
    n=512
    a=(np.arange(2*n,dtype='f')+.5)/n-1
    x,z=np.meshgrid(a,a)
    r=np.hypot(x,z)
    angle=np.arctan2(z,x)+.064
    u=(angle+pi/8)%(pi/4)-pi/8
    ink=(r < .909-.014*np.cos(24*u)-.009*np.cos(48*u)-.032*np.exp(-((abs(u)-.355)/.054)**2))
    ink &= (r*np.sin(pi/8-abs(u))>.0115)
    pixels=np.empty((2*n,2*n,4),dtype='u1')
    pixels[:]=[255,211,23,255]
    pixels[ink,:3]=[237,60,32]
    # The repeated pad print is slightly asymmetric in each of the eight wedges.
    flecks=[(.292,.013,.026,.012,-.4),(.428,.086,.046,.018,.46),
            (.541,.061,.023,.016,.7),(.754,.057,.025,.015,-.72),
            (.729,-.115,.046,.019,.24),(.609,-.157,.034,.013,-.35),
            (.495,-.088,.023,.012,.16),(.827,.184,.024,.015,-.3)]
    def spot(h,v,w,beta,tint,squash=1.):
        i,j=int(h*n+n),int(v*n+n)
        pad=int(1.6*w*n)+3
        area=np.s_[j-pad:j+pad+1,i-pad:i+pad+1]
        dx=x[area]-h; dy=z[area]-v
        p=(dx*cos(beta)+dy*sin(beta))/w
        q=(-dx*sin(beta)+dy*cos(beta))/(w*squash)
        mask=(p**2+q**2+.13*p*q-.09*np.sin(6*p+q)<1.)&ink[area]
        pixels[area][mask,:3]=tint
    for j in range(8):
        alpha=j*pi/4-.064
        def mark(h,v,w,beta,col,aspect):
            spot(h*cos(alpha)-v*sin(alpha),h*sin(alpha)+v*cos(alpha),w,beta+alpha,col,aspect)
        for h,v,w,d,t in flecks:
            mark(h,v,w,t,[255,182,46],d/w)
        for h,v,w,t in [(.652,.139,.058,-.28),(.63,.098,.038,.42),(.535,-.098,.033,.58),(.741,-.181,.029,.1)]:
            mark(h,v,w,t,[36,105,52],.73)
        for h,v in [(.32,-.053),(.589,.132),(.683,-.051),(.808,-.114),(.509,.144)]:
            mark(h,v,.019,.32,[255,218,81],.69)
    return n,n,pixels.reshape(n,2,n,2,4).mean((1,3)).round().astype('u1').tobytes()

@lru_cache(None)
def mold():
    count=96
    vs=[]; ids=[]
    def vertex(p,n,uv=(0.,0.)):
        vs.append((*p,*n,*uv))
        return len(vs)-1
    def row(radius,y,rad,up,start=0.,span=2*pi,segments=count):
        return [vertex((radius*cos(a),y,radius*sin(a)),(rad*cos(a),up,rad*sin(a)))
                for a in np.linspace(start,start+span,segments+1)]
    def join(bottom,top):
        for i in range(len(top)-1):
            ids.extend([bottom[i],top[i],top[i+1],bottom[i],top[i+1],bottom[i+1]])
    def revolve(profile,*args):
        last=None; previous=None
        for v in profile:
            ring=row(*v,*args)
            if previous!=v[:2] and last is not None:join(last,ring)
            last=ring;previous=v[:2]
    # The bottom has four broad skirts separated by slots. The floor
    # inside the tube is recessed so the top stays solid on a close pass.
    def disk(y,r,top):
        k=vertex((0,y,0),(0,1 if top else -1,0),(.5,.5))
        ring=[]
        for a in np.linspace(0.,2*pi,count+1):
            ring.append(vertex((r*cos(a),y,r*sin(a)),(0,1 if top else -1,0),
                      (.5+.499*cos(a),.5+.499*sin(a))))
        for i in range(count):
            ids.extend((k,ring[i+1],ring[i]) if top else (k,ring[i],ring[i+1]))
    def group(col,paint='',img=(0,0,b'')):
        v=np.array(vs,'<f4'); ix=np.array(ids,'<u4')
        assert len(v)<65536 and np.isfinite(v).all()
        tri=v[ix.reshape(-1,3)]
        face=np.cross(tri[:,1,:3]-tri[:,0,:3],tri[:,2,:3]-tri[:,0,:3])
        assert (np.sum(face*tri[:,:,3:6].mean(axis=1),axis=1)>0).all()
        vs.clear();ids.clear()
        return paint,bytes.fromhex(col+'ff'),v,ix,matrix(),img
    disk(.083,.201,False)
    revolve([(.201,.083,-1,0),(.201,.036,-1,0),(.201,.036,0,-1),(.246,.036,0,-1),
             (.249,.038,.8,-.6),(.25,.041,1,0),(.25,.095,1,0),(.2494,.098,.8,.6),
             (.2476,.1002,.6,.8),(.245,.101,0,1)])
    for j in range(4):
        lo=j*pi/2+.127
        span=pi/2-.254
        revolve([(.239,0,0,-1),(.243,.002,.8,-.6),(.244,.004,1,0),(.244,.036,1,0)],lo,span,22)
        revolve([(.206,.036,-1,0),(.206,0,-1,0),(.206,0,0,-1),(.239,0,0,-1)],lo,span,22)
        for a,sign in [(lo,-1),(lo+span,1)]:
            normal=(-sign*sin(a),0,sign*cos(a))
            ring=[vertex((r*cos(a),y,r*sin(a)),normal)
                  for r,y in [(.206,0),(.239,0),(.243,.002),(.244,.004),(.244,.036),(.206,.036)]]
            if sign<0:ring.reverse()
            for i in range(1,len(ring)-1):ids.extend([ring[0],ring[i],ring[i+1]])
    body=group('ffd317')
    revolve([(.077,.083,-1,0),(.077,.002,-1,0),(.079,0,-.6,-.8),(.082,0,0,-1),
             (.095,0,0,-1),(.099,.002,.8,-.6),(.099,.083,1,0)])
    tube=group('efac0c')
    disk(.101,.245,True)
    top=group('ffffff','pizzaPrint',print_face())
    return body,tube,top

def pizza(offset=0.,scale=1.,pitch=0.,xyz=(0.,0.,0.)):
    out=[]
    m=matrix(*xyz,rx=pitch)
    for paint,col,v,i,_,tex in mold():
        w=v.copy()
        w[:,1]+=offset
        w[:,:3]=(w[:,:3]*scale)@m[:3,:3]+m[3,:3]
        w[:,3:6]=w[:,3:6]@m[:3,:3]
        out.append((paint,col,w,i,matrix(),tex))
    return out

def install():
    G['~deliveryPie']=pizza()
    G['~pizpie']=pizza(-.0505)
    G['~verticalPie']=pizza(-.0505,1.36,-pi/2)
    # Rolling race obstacle: align the printed face with the native -Z.
    G['~racePizza']=pizza(-.0505,24.01315,-pi/2)
    for key,mode in [('~deliveryPie',152),('~pizpie',154),('~verticalPie',155),('~racePizza',157)]:
        track(key,matrix(),0,1,mode)
    # Keep the two white wordmarks at their original relief depth. Their
    # backing plates conceal the skirt. The roof carries the full-size disk.
    base=G['pizza'][0][4]
    for x,y,z,radius in [(0,4.21,.796,.696),(-1.335,2.34,-.425,.382),(1.196,2.34,-.425,.382)]:
        track('~pizpie',matrix(x,y,z,rx=-pi/2,s=radius/.25)@base,0,1,1)
