"""Shared molded tree parts. Branches have rounded lips and smooth normal fields.
Positions are in island units. The last pair carries local skylight access and height.
"""
from math import pi, sin, cos, sqrt
import numpy as np

def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-9)

class Mold:
    def __init__(self):
        self.vertices=[]
        self.triangles=[]

    def sheet(self,points,normals,access):
        # Closed in the second direction. Coincident poles become triangle fans.
        h,n,_=points.shape
        idx=np.arange(h*n).reshape(h,n)+sum(len(g) for g in self.vertices)
        q=np.stack((idx[:-1],idx[1:],np.roll(idx[1:],-1,1),np.roll(idx[:-1],-1,1)),2)
        self.triangles.append(q[:,:,[0,1,2,0,2,3]].reshape(-1,3))
        self.vertices.append(np.concatenate([points,unit(normals),access[:,:,None],points[:,:,1:2]],2).reshape(-1,8))

    def turning(self,profile,N=40):
        # Each ring specifies y, radius, normal elevation and exposure.
        theta=np.arange(N)*2*pi/N
        horizontal=np.column_stack((np.cos(theta),theta*0,np.sin(theta)))
        y,r,b,a=np.asarray(profile).T
        p=r[:,None,None]*horizontal
        p[:,:,1]=y[:,None]
        normal=np.cos(b[:,None,None])*horizontal
        normal[:,:,1]=np.sin(b[:,None])
        self.sheet(p,normal,np.broadcast_to(a[:,None],p.shape[:2]))

    def core(self,tip):
        # Circular foot and shaft. The mounting face stays exactly on the ground.
        d=pi/2
        rings=[(0,0,-d,.2),(0,.33,-d,.23)]
        for a in np.linspace(-d,0,5):rings.append((.022+.022*sin(a),.35+.022*cos(a),a,.65))
        for a in np.linspace(0,d,6):rings.append((.099+.032*sin(a),.34+.032*cos(a),a,.9))
        rings+=[(.131,.144,d,.46)]
        for a in np.linspace(d,0,5):rings.append((.158-.027*sin(a),.144-.027*cos(a),a,.34))
        rings+=[(.46,.117,0,.67),(.65,.117,0,.14),(tip-.49,.094,0,.18),
                (tip-.23,.078,0,.40),(tip-.117,.079,0,.81),(tip-.099,.090,.1,.88)]
        for a in np.linspace(0,d,8):rings.append((tip-.09+.09*sin(a),.09*cos(a),a,.94))
        self.turning(rings)

    def arm(self,reach,width,height,drop,thickness,yaw):
        # Flat landing, gently pitched toward a fully rounded front corner.
        # A separate roll across the thickness catches a narrow highlight.
        w=width*.5
        fillet=thickness*.34
        corner=min(w*.90, .074)
        outline=[(.012,-min(.085,w),0,-1)]
        for side in (-1,1):
            for a in np.linspace(-pi/2,0,6) if side<0 else np.linspace(0,pi/2,6):
                outline.append((reach-corner+corner*cos(a), side*(w-corner)+corner*sin(a), cos(a),sin(a)))
        outline.append((.012,min(.085,w),0,1))
        x,z,nx,nz=np.array(outline).T
        # Close under the central stalk. Caps triangulate around a single
        # point on their pitched plane, leaving no diagonal specular seams.
        inner=.49*reach
        slope=drop/reach
        rings=[];norms=[]
        def ring(h,s,b,cap=False):
            u=x-s*nx if not cap else np.full_like(x,inner)
            v=z-s*nz if not cap else np.zeros_like(z)
            rings.append(np.stack((u,height+h-slope*u,v),axis=1))
            norms.append(np.stack((nx*cos(b)+slope*sin(b),np.full_like(x,sin(b)),nz*cos(b)),axis=1))
        for sign in (-1,1):
            if sign<0:ring(-thickness/2,0,-pi/2,True)
            for b in np.linspace(-pi/2,0,4) if sign<0 else np.linspace(0,pi/2,4):
                ring(sign*(thickness*.5-fillet)+fillet*sin(b),fillet*(1-cos(b)),b)
            if sign>0:ring(thickness/2,0,pi/2,True)
        M=np.array([[cos(yaw),0,sin(yaw)],[0,1,0],[-sin(yaw),0,cos(yaw)]])
        points=np.array(rings)
        access=np.clip((points[:,:,0]-.05)/max(reach-.05,.1),0,1)**.76
        self.sheet(points@M,np.array(norms)@M,access)

    def finish(self):
        data=np.vstack(self.vertices)
        ids=np.vstack(self.triangles)
        a,b,c=data[ids,:3].transpose(1,0,2)
        cross=np.cross(b-a,c-a)
        orientation=(cross*data[ids,3:6].sum(1)).sum(1)
        ids[orientation<0]=ids[orientation<0,::-1]
        ids=ids[np.linalg.norm(cross,axis=1)>1e-10]
        assert len(data)<65535 and np.isfinite(data).all()
        return data,ids.ravel()

    def slice(self,lo,hi,radius,bottom,height,axis=0):
        """Parallel ribs clipped to a tapered circle with a rolled edge."""
        # The outer wall slopes inward. Intersect each inset with BOTH
        # clipping planes so the exposed tips follow one perfect cone.
        b=.010
        turn=.014
        inset=.028
        rings=[]; normals=[]
        def section(h,trim,beta):
            r=radius-inset*h/height-trim
            a=lo+trim
            z=hi-trim
            # Inset the circle and clipping planes, then sweep the rounded
            # mould corners around their points of intersection.
            left=np.arccos(np.clip((a+turn)/(r-turn),-1.,1.))
            right=np.arccos(np.clip((z-turn)/(r-turn),-1.,1.))
            arc=np.linspace(right,left,14)
            def corner(origin,angles):
                return (r-turn)*np.array([cos(origin),sin(origin)])+turn*np.stack((np.cos(angles),np.sin(angles)),1)
            begin=np.linspace(0,right,5)[:-1]
            end=np.linspace(left,pi,5)[1:]
            upper=np.vstack((corner(right,begin),r*np.stack((np.cos(arc),np.sin(arc)),1),corner(left,end)))
            angles=np.r_[begin,arc,end]
            band=np.vstack((upper,upper[::-1]*[1,-1]))
            ang=np.r_[angles,-angles[::-1]]
            # Flatten the wall normal on either straight edge.
            side=np.stack((np.cos(ang),np.zeros_like(ang),np.sin(ang)),1)
            weight=np.clip(1.-(r-np.linalg.norm(band,axis=1))/.012,0,1)
            weight[[0,len(upper)-1,len(upper),len(band)-1]]=0
            slope=np.arctan(inset/height*weight)
            elev=beta+slope*(1.-abs(beta)*2/pi)
            n=side*np.cos(elev[:,None])
            n[:,1]=np.sin(elev)
            rings.append(np.column_stack((band[:,0],ang*0+bottom+h,band[:,1])))
            normals.append(n)
        for half in (-1,1):
            for angle in np.linspace(-pi/2,0,4) if half<0 else np.linspace(0,pi/2,4):
                h=(b if half<0 else height-b)+b*sin(angle)
                section(h,b*(1-cos(angle)),angle)
        # A common pole on each plane closes the cap. The tiny cap roll is
        # independent of the wider radius in the plane of the plate.
        for i in (0,-1):
            hub=np.broadcast_to(np.mean(rings[i],axis=0),rings[i].shape)
            if i==0:rings.insert(0,hub);normals.insert(0,normals[0])
            else:rings.append(hub);normals.append(normals[-1])
        p=np.asarray(rings)
        n=np.asarray(normals)
        if axis:
            p=p[:,:,[2,1,0]]
            n=n[:,:,[2,1,0]]
        self.sheet(p,n,np.clip(np.hypot(p[:,:,0],p[:,:,2])/radius,0,1)**.72)

def classic():
    part=Mold()
    part.core(2.5625)
    # Nine horizontal tiers, seen edge-on as six parallel fingers at
    # the bottom and two at the crown. No twist or radial spoke pattern.
    for j in range(9):
        r=.686-.0625*j
        y=.655+.200*j
        # Single transverse web, recessed just inside the fingers. The
        # center slot remains open all the way down the face of the tree.
        part.slice(-.065,.065,r-.003,y+.003,.106,1)
        for slot in range(3):
            a=.054+.238*slot
            if r-a<.077:continue
            part.slice(a,a+.131,r,y,.112)
            part.slice(-a-.131,-a,r,y,.112)
    return part.finish()

def round_top():
    part=Mold()
    part.core(2.15)
    # The nearly spherical crown has a flatter profile at both poles.
    for i in range(11):
        f=(i-5.)/5.35
        radius=.695*sqrt(1-f*f)
        n=6 if 1<i<9 else 4
        for j in range(n):
            part.arm(radius,.252 if n==6 else .206,.65+.138*i,.036*radius,.085,2*pi*j/n+(i%2)*pi/n+.13)
    return part.finish()

def angular():
    from angularFir import model
    p=model().reshape(-1,3,3)
    n=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    normal=np.repeat(n,3,axis=0)
    p=p.reshape(-1,3)
    # Round only the boss and gentle fillets, preserve sharp slope edges.
    groups={}
    for k,v in enumerate(np.round(p,7)):
        groups.setdefault(tuple(v),[]).append(k)
    for ix in groups.values():
        ns=normal[ix]
        like=ns@ns.T>.866
        normal[ix]=unit(like@ns)
    exposure=np.clip((np.hypot(p[:,0],p[:,2])-.16)/.37+.25,0,1)
    exposure[p[:,1]>1.8]=.93
    return np.column_stack((p,normal,exposure,p[:,1])),np.arange(len(p))

def register(G,track,geom,matrix,index):
    from townpark import FIRS, EXTRA
    from terrain import surface
    # Same green as the native tree paint, including the round foot.
    rgb='00782d'
    for name,shape in (('~classicFir',classic),('~steppedFir',angular),('~roundCrown',round_top)):
        data,ids=shape()
        G[name]=[('moldedTree',bytes.fromhex(rgb+'ff'),data,ids,np.eye(4),(0,0,b''))]
    # Preserve each native transform, animation, and the garden growth keys.
    # Key on geometry because the interactive plant names are interchangeable.
    track('~classicFir',matrix(),0,1,159)
    for name,rows in G.items():
        if not name.startswith(('plant','tree')):continue
        top=max(row[2][:,1].max() for row in rows)
        if abs(top-2.5625)<.01:index[name]=geom('~classicFir')
    for i,(x,z,s) in enumerate(FIRS):
        # Keep square fittings on the baseplate axes. Round feet turn freely.
        yaw=i*1.29 if s>.9 else (i%4)*pi*.5
        track('~classicFir' if s>.9 else '~steppedFir',matrix(x,surface(x,z)[0],z,yaw,s=s),0,1,1)
    for i,(x,z) in enumerate(EXTRA):
        track('~roundCrown',matrix(x,surface(x,z)[0],z,i*.96+.73),0,1,1)
