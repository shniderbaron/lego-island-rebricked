"""Skateboard at the native skate pivot. Keep the disc axle, floor and shoe heights."""
from collections import defaultdict
import numpy as np


def mold():
    groups=defaultdict(list)
    yellow='ffcb08'
    def grid(color,p,reverse=False,normals=None):
        rows,cols=p.shape[:2]
        if normals is None:
            a,b=np.gradient(p,axis=(0,1))
            b[:,0]=b[:,-1]=p[:,1]-p[:,-2]
            normals=np.cross(a,b)
        if reverse:normals=-normals
        normals/=np.maximum(1e-12,np.linalg.norm(normals,axis=2,keepdims=True))
        v=np.concatenate((p,normals,np.zeros((rows,cols,2))),axis=2)
        j=np.arange(rows*cols).reshape(rows,cols)[:-1,:-1].reshape(-1,1)
        ix=(j+[0,cols,cols+1,0,cols+1,1]).reshape(-1,3)
        if reverse:ix=ix[:,::-1]
        groups[color].append((v.reshape(-1,8),ix.ravel()))

    # Capsule footprint with rolled edges. Bend all layers together at
    # the axles, including the underside and the normals on both kicks.
    r=.252
    stem=.357
    t=np.linspace(0,np.pi,65)
    def bend(x,y,z):
        k=np.maximum(0,abs(z)-.366)
        return np.stack((x,y+1.08*k*k,z),axis=-1)
    def contour(w,y):
        x=w*np.cos(t)
        z=stem+w*np.sin(t)
        return bend(np.r_[x,-x,x[0]],y,np.r_[z,-z,z[0]])
    profile=[(r-.014,.154),(r-.009,.1545),(r-.004,.157),(r,.164),
             (r,.199),(r-.003,.206),(r-.009,.21),(r-.014,.211)]
    grid(yellow,np.array([contour(w,y) for w,y in profile]))
    for y in [.154,.211]:
        a=np.r_[t[:33][::-1]*-1,t[:33]]
        x=(r-.014)*np.cos(a)
        z=stem*np.sign(np.arange(len(a))-32.5)+(r-.014)*np.sin(a)
        p=np.stack([bend(x,y,z),bend(-x,y,z)],axis=1)
        slope=2.16*np.maximum(abs(z)-.366,0)*np.sign(z)
        norm=np.zeros_like(p);norm[:,:,1]=-1;norm[:,:,2]=slope[:,None]
        grid(yellow,p,y>.20,norm)

    def lathe(color,center,section,axis=1,side=1,segments=56):
        t=np.linspace(0,2*np.pi,segments+1)
        h,w=np.array(section).T
        a=w[:,None]*np.cos(t)
        b=w[:,None]*np.sin(t)
        y=np.broadcast_to(h[:,None],a.shape)
        xyz=(a,y,b) if axis==1 else (side*y,-side*a,b)
        grid(color,np.stack(xyz,axis=-1)+center)
    for sign in [-1,1]:
        # Hollow one-stud sockets and bevels.
        lathe(yellow,[0,0,sign*.15625],[(.209,.091),(.214,.089),(.263,.089),
            (.268,.088),(.271,.085),(.272,.081),(.272,.061),(.271,.058),
            (.268,.056),(.262,.055),(.210,.055)])
        z=sign*.322
        hub=[0,.077,z]
        lathe('18191d',hub,[(-.211,.021),(.211,.021)],0)
        for side in [-1,1]:
            # Narrow open truck with two flared bearing cheeks.
            lathe(yellow,[side*.115,0,z],[(.043,.0001),(.043,.032),(.048,.039),
                (.076,.042),(.137,.059),(.153,.072),(.158,.072)],segments=32)
            lathe(yellow,hub,[(.094,.024),(.094,.043),(.099,.048),(.129,.048),
                (.137,.043),(.137,.024)],0,side)
            # Rounded rubber shoulders, a deep dish, and a recessed black cap.
            lathe('111219',hub,[(.147,.038),(.147,.062),(.149,.069),
                (.154,.074),(.161,.077),(.212,.077),(.222,.076),(.228,.073),
                (.232,.068),(.233,.059),(.233,.048),(.231,.045),(.225,.043),
                (.214,.043),(.214,.037)],0,side)
            lathe('26272b',hub,[(.148,.0001),(.148,.040),(.211,.044),(.216,.042),
                (.216,.035),(.219,.032),(.224,.031),(.225,.026),(.225,.0001)],0,side)
    groupsOut=[]
    for color,parts in groups.items():
        v=np.vstack([a for a,b in parts])
        offset=np.cumsum([0]+[len(a) for a,b in parts])
        i=np.concatenate([b+n for (a,b),n in zip(parts,offset)])
        assert len(v)<65536 and np.isfinite(v).all()
        groupsOut.append(('skateABS',bytes.fromhex(color+'ff'),v,i,np.eye(4),(0,0,b'')))
    return groupsOut


def register():
    from cast import G,track,matrix
    G['~skate']=mold()
    track('~skate',matrix(),0,1,172)
