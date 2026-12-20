"""Flat part geometry in the surveyed 680-unit room lens.

Cut against actual planes, never the window. Tile tops stay on their survey
surface. Bevels drop inside it so a printed inset is still flush and a moving
control never gets buried. UVs are in part pitches and are independent of
window position, camera angle, aspect ratio and the current focal length.
"""
from math import floor,ceil
import numpy as np

def clip(poly,k,edge,side):
    if not poly:return []
    out=[]
    a=poly[-1]
    va=(a[k]-edge)*side
    for b in poly:
        vb=(b[k]-edge)*side
        if (va<0)!=(vb<0):
            f=va/(va-vb)
            out.append((a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1])))
        if vb>=0:out.append(b)
        a,va=b,vb
    return out

def tile(m,xyz,col,mat):
    if len(xyz)<3:return False
    # Determine a best-fit plane. Reject curved trims, short edges and
    # irregular decorative panels. A shared plane is essential at corners.
    center=xyz.mean(0)
    n=np.linalg.svd(xyz-center,full_matrices=False)[2][-1]
    if np.max(abs((xyz-center)@n))>.035:return False
    if n@center>0:n=-n
    if mat==4:
        if abs(n[1])>.62:return False
        u=np.cross(n,[0.,1.,0.])
        u/=np.linalg.norm(u)
        pitch=(56.,33.6)
    else:
        u=np.array([1.,0.,0.])-n*n[0]
        u/=max(.00001,np.linalg.norm(u))
        pitch=(58.,58.) if mat==3 else (76.,76.)
    v=np.cross(n,u)
    # Let Y grow down the wall and toward the lens along the floor.
    if v[1]>0:v=-v
    origin=np.array([0.,0.,680.])
    origin+=n*((center-origin)@n)
    pts=np.column_stack(((xyz-origin)@u,(xyz-origin)@v))
    if np.ptp(pts,axis=0).max()<42 or np.ptp(pts,axis=0).min()<2.:return False
    x0,y0=pts.min(0);x1,y1=pts.max(0)
    def vertex(a,b,depth):
        return [*(origin+u*a+v*b+n*depth),a/pitch[0],b/pitch[1]]
    seam=.50 if mat==4 else .59
    faces=[]
    def push(poly):
        for j in range(1,len(poly)-1):
            faces.append([poly[0],poly[j],poly[j+1]])
    for row in range(floor(y0/pitch[1]),ceil(y1/pitch[1])):
        t,b=row*pitch[1],(row+1)*pitch[1]
        rowPoly=clip(clip(pts.tolist(),1,t,1),1,b,-1)
        if len(rowPoly)<3:continue
        shift=(row%2)*.5*pitch[0] if mat==4 else 0.
        for c in range(floor((x0-shift)/pitch[0]),ceil((x1-shift)/pitch[0])):
            l,r=c*pitch[0]+shift,(c+1)*pitch[0]+shift
            part=clip(clip(rowPoly,0,l,1),0,r,-1)
            if len(part)<3:continue
            bevel=[];top=[]
            for x,y in part:
                # The interpolated displacement is shared by both sides
                # of a clipping cut, even on a diagonal or a curved wall.
                d=min(x-l,r-x,y-t,b-y)
                bevel.append(vertex(x,y,-.43*max(0.,1.-d/seam)))
                top.append(vertex(min(r-seam,max(l+seam,x)),min(b-seam,max(t+seam,y)),0.))
            push(top)
            for i in range(len(part)):
                push((bevel[i-1],bevel[i],top[i],top[i-1]))
    if not faces:return False
    a=np.asarray(faces)
    norm=np.cross(a[:,1,:3]-a[:,0,:3],a[:,2,:3]-a[:,0,:3])
    keep=np.linalg.norm(norm,axis=1)>1e-7
    a,norm=a[keep],norm[keep]
    norm/=np.linalg.norm(norm,axis=1)[:,None]
    flip=(norm*a[:,0,:3]).sum(1)>0
    a[flip]=a[flip,::-1];norm[flip]*=-1
    batch=m.batch[(col.lstrip('#'),mat+7+16*m.key)]
    batch.extend(np.concatenate([a[:,:,:3],np.repeat(norm[:,None,:],3,axis=1),a[:,:,3:]],axis=2))
    return True
