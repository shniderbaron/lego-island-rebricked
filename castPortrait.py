"""Selection portraits built from the playable actors in the local cast.

Keep the original geometry, print UVs, bind transforms and mould colours.
Only cut the geometry outside each brass bezel, in lens space. That avoids
flattening the hats or losing the shoulders when the camera moves.
"""
from math import cos, sin, exp
import numpy as np


def _inside(poly,plane):
    """Clip positions, normal vectors and UVs together at a bezel edge."""
    if not len(poly):return []
    result=[]
    a=poly[-1];da=a[:3]@plane
    for b in poly:
        db=b[:3]@plane
        if (da<0)!=(db<0):
            result.append(a+(b-a)*(da/(da-db)))
        if db>=0:result.append(b)
        a,da=b,db
    return result


def bust(m,x,y,w,h,z,i):
    from cast import G
    # Display order. The two Laura prints are named "nora" on the disc.
    if i>=76:i=(i-76)//2
    actor=(1,2,0,3,4)[i]
    m.block(x,y,x+w,y+h,z,'8cafc7',1.2,.38)
    if not hasattr(m,'portraitTextures'):m.portraitTextures={}
    cx=x+w*.5;cy=y+h*.5
    # The face normal is -Z in the cast. Aim the miniature toward the
    # centre of the room lens, with the slight inward turn of the originals.
    axis=np.array([cx-320.,196.-cy,680.])
    axis/=np.linalg.norm(axis)
    right=np.cross([0.,1.,0.],axis)
    right/=np.linalg.norm(right)
    yaw=(.16,-.13,.21,-.19,.18)[i]
    a,b=cos(yaw),sin(yaw)
    rotation=np.array([[a,0,b],[0,1,0],[-b,0,a]])@np.stack(
        (right,np.cross(axis,right),axis))
    # Individual figures have noticeably different hat heights.
    scale=(51.6,51.6,54.,54.,54.)[i]*min(w/39.,h/46.)
    groups=[]
    for joint in (0,4,5,3,1):
        for paint,col,v,ix,pose,img in G[f'@{actor:02}_{joint:02}']:
            basis=pose[:3,:3]@rotation
            xyz=(v[:,:3]@basis+pose[3,:3]@rotation)*scale
            normals=v[:,3:6]@basis
            color=col[:3].hex()
            mat=16*m.key
            if img[0]:
                # Use a unique almost-white batch ID. The registrar binds
                # the actual unmodified RGBA image to the matching group.
                color=f'{255-i:02x}{255-joint:02x}ff'
                mat+=14
                m.portraitTextures[color,mat]=img
                # The same five appear behind the registration book, which
                # folds the lobby controls into unkeyed geometry.
                m.portraitTextures[color,14]=img
            groups.append((color,mat,xyz,normals,v[:,6:8],ix.reshape(-1,3)))

    allpts=np.concatenate([group[2] for group in groups])
    origin=np.array([cx-320.,196.-cy,680.])
    local=allpts-np.array([0.,1.30*scale,0.])@rotation
    # Seat the rear of the hats against the portrait back. Keep the entire
    # head inside the frame and expose as much of the actual chest as fits.
    scaleZ=exp(-(z+local[:,2].max()+2.5)/680.)
    bias=origin-np.array([0.,1.30*scale,0.])@rotation
    depth=allpts[:,2]+bias[2]
    bias[1]=np.min((196.-y-1.35)*depth/680.-allpts[:,1])
    planes=np.array([[680,0,320-x-.35],[-680,0,x+w-320-.35],
                     [0,-680,196-y-.35],[0,680,y+h-196-.55]])
    for color,mat,xyz,normals,uv,triangles in groups:
        points=np.column_stack(((xyz+bias)*scaleZ,normals,uv))
        dist=points[:,:3]@planes.T
        batch=m.batch[color,mat]
        for ids in triangles:
            d=dist[ids]
            if np.any(d.max(0)<0):continue
            poly=points[ids]
            if d.min()<0:
                for plane in planes:poly=_inside(poly,plane)
            for j in range(1,len(poly)-1):
                tri=np.array([poly[0],poly[j],poly[j+1]])
                a,b,c=tri[:,:3]
                if np.linalg.norm(np.cross(b-a,c-a))>1e-6:
                    batch.append(tri)
