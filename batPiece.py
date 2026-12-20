"""Black molded castle bat. Local -Z faces the track and Y=0 seats its foot."""
from math import cos,pi,sin,sqrt
import numpy as np

BLACK='0d0e12'


def _wing():
    # Hand-traced half outline in the frontal reference's local coordinates.
    # Two downward scallops and a hooked tip with an unbroken rolled edge.
    p=[(211,153)]
    for control,end,n in [
        ((275,150),(292,78),10),((295,66),(307,66),4),
        ((332,65),(369,66),3),((380,66),(375,79),5),
        ((350,119),(362,143),9),((366,153),(355,153),4),
        ((310,158),(305,206),9),((305,217),(295,211),4),
        ((266,189),(211,220),9)]:
        a,b=p[-1]
        c,d=control
        e,f=end
        for i in range(1,n+1):
            t=i/n
            v=1-t
            p.append((a*v*v+2*c*t*v+e*t*t,b*v*v+2*d*t*v+f*t*t))
    return np.array(p)


def _panels(q):
    # Ear clipping keeps every cap inside the concave silhouette.
    ids=list(range(len(q)))
    def side(a,b,p):
        return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
    while len(ids)>3:
        for i in range(len(ids)):
            tri=(ids[i-2],ids[i-1],ids[i])
            a,b,c=(q[j] for j in tri)
            if side(a,b,c)<=1e-7:
                continue
            if any(min(side(a,b,q[k]),side(b,c,q[k]),side(c,a,q[k]))>=-1e-8
                   for k in ids if k not in tri):
                continue
            yield tri
            ids.pop(i-1)
            break
        else:
            raise ValueError('crossing wing outline')
    yield tuple(ids)


def ornament(m,x,y,z,scale):
    s=scale/150.
    def post(cx,cz,profile,n=20):
        m.turn(BLACK,x+cx*s,z+cz*s,[(y+h*s,r*s) for h,r in profile],n)
    # One-piece flared foot, taper, round belly and swept chin.
    post(0,0,[(0,42),(2,46),(6,47.5),(31,47.5),(43,46),(53,41),
              (62,40),(79,45),(98,48),(111,47),(125,43),(142,34),
              (149,32),(158,31),(167,36),(182,40),(190,40),(196,38),
              (199,35),(216,35),(223,32),(226,25),(228,11),(229,1)],28)
    for sign in (-1,1):
        post(sign*22,-38,[(0,7),(2,10),(26,10),(31,8),(33,4),(34,1)],12)
        post(sign*28,0,[(210,8),(220,9),(243,7.7),(250,7),
                        (252,5),(253,1.5)],14)
    post(0,-31,[(151,2),(156,7),(170,12),(176,10),(182,5),(183,1)],14)
    outline=_wing()
    edges=np.roll(outline,-1,0)-outline
    edges/=np.linalg.norm(edges,axis=1,keepdims=True)
    tangent=edges+np.roll(edges,1,0)
    normal=np.stack([tangent[:,1],-tangent[:,0]],1)
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    for sign in (-1,1):
        def pos(a,b,c):
            return (x+sign*(a-196)*s,y+(269-b)*s,z+c*s)
        def norm(u,v,w):
            return (sign*u,-v,w)
        # Smooth the outer edge into both faces. The front and back panels
        # are planar so the two raised ribs can catch moving torch highlights.
        prev=None
        arc=sqrt(.5)
        for inset,depth,dx,dz in ((2.5,-11,0,-1),(.7,-10,arc,-arc),
                                  (0,-8.5,1,0),(0,8.5,1,0),
                                  (.7,10,arc,arc),(2.5,11,0,1)):
            ring=outline-inset*normal
            verts=[pos(a,b,depth) for a,b in ring]
            normals=[norm(dx*u,dx*v,dz) for u,v in normal]
            for i in range(len(ring)):
                if prev:
                    v,n=prev
                    ns=[n[i-1],n[i],normals[i],normals[i-1]]
                    m.face(BLACK,[v[i-1],v[i],verts[i],verts[i-1]],
                           tuple(np.mean(ns,axis=0)),ns)
            if dx==0:
                for tri in _panels(ring):
                    m.face(BLACK,[verts[j] for j in tri],(0,0,dz))
            prev=verts,normals
        for a,b,c,d in ((265,157,298,206),(296,114,357,147)):
            l=sqrt((c-a)**2+(d-b)**2)
            u,v=(d-b)/l,(a-c)/l
            previous=None
            for t,r in ((0,.6),(.1,4),(.82,4),(1,.7)):
                section=[]
                for i in range(7):
                    g=pi*i/6.
                    h,j=cos(g),sin(g)
                    section.append((pos(a+(c-a)*t+u*r*h,b+(d-b)*t+v*r*h,-10.-r*j),
                                    norm(u*h,v*h,-j)))
                if previous:
                    for i in range(1,len(section)):
                        p,n=zip(previous[i-1],previous[i],section[i],section[i-1])
                        m.face(BLACK,p,n[0],n)
                previous=section
