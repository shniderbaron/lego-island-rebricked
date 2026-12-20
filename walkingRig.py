"""The five look-down rigs only. Preserve the disc pivots used in Pilot.inl."""
from math import pi, sin, cos
import numpy as np

from cast import G, rest, matrix, track


def _unit(p):
    return p / np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),1e-12)


class _Molding:
    def __init__(self):
        self.points = []
        self.elements = []

    def grid(self,points,normals):
        """Join the rings. Winding follows the supplied outward normals."""
        p = np.asarray(points)
        n = np.broadcast_to(normals,p.shape)
        ids = np.arange(p.size//3).reshape(p.shape[:2])
        a,b = ids[:-1,:-1],ids[1:,:-1]
        faces = np.stack((a,b,b+1,a,b+1,a+1),axis=-1).reshape(-1,3)
        v = p.reshape(-1,3)
        w = n.reshape(-1,3)
        x,y,z = v[faces].transpose(1,0,2)
        cross = np.cross(y-x,z-x)
        flip = (cross*w[faces].sum(axis=1)).sum(axis=1)<0
        faces[flip] = faces[flip,::-1]
        faces = faces[np.linalg.norm(cross,axis=1)>1e-11]
        self.elements.append(faces+sum(len(row) for row in self.points))
        self.points.append(np.column_stack((v,w,np.zeros((len(v),2)))))

    def finish(self,transform):
        v = np.vstack(self.points)
        v[:,:3] = v[:,:3] @ transform[:3,:3] + transform[3,:3]
        v[:,3:6] = _unit(v[:,3:6] @ np.linalg.inv(transform[:3,:3]).T)
        v, remap = np.unique(v.round(7).astype('<f4'),axis=0,return_inverse=True)
        return v,remap.reshape(-1)[np.vstack(self.elements).ravel()].astype('<u4')

    def loft(self,profile):
        # height, depth of center, lateral radius, longitudinal radius.
        # Ring derivatives produce continuous normals around the elbow and
        # along the taper, independent of the triangles' split direction.
        h,z,rx,rz = np.asarray(profile).T[:,:,None]
        a = np.linspace(0,2*pi,49)
        p = np.stack((rx*np.cos(a),h+0*a,z+rz*np.sin(a)),axis=2)
        circum = np.stack((-rx*np.sin(a),h*0+0*a,rz*np.cos(a)),axis=2)
        along = _unit(np.diff(p,axis=0))
        tangent = np.concatenate((along[:1],along[1:]+along[:-1],along[-1:]))
        normals = _unit(np.cross(tangent,circum))
        normals[0] = (0,-1,0)
        normals[-1] = (0,1,0)
        self.grid(p,normals)


def _sleeve(side):
    # The wrist is slightly rotated relative to each shoulder. Construct
    # the cuff in the *wrist* basis, then bind the whole sleeve to the arm.
    wrist = rest[6+side] @ np.linalg.inv(rest[4+side])
    length = -wrist[3,1]/wrist[1,1]
    bend = -wrist[3,2]-length*wrist[1,2]
    shell = _Molding()
    profile = [(.001,0,0,0),(.001,0,.055,.055),(.002,0,.065,.065),
               (.004,0,.069,.069),(.008,0,.071,.071),(.022,0,.071,.071),
               (.026,0,.069,.069),(.029,0,.068,.068),(.046,0,.068,.068)]
    for u in np.linspace(0,1,19):
        k = u*u*(3-2*u)
        profile.append((.105+(length-.105)*u,bend*k,
                        .069+.009*k,.069+.035*k+.007*sin(pi*u)))
    # Rounded shoulder dome seats on the hinge at the top of the shirt.
    for t in np.linspace(0,pi/2,13)[1:]:
        profile.append((length+.101*sin(t),bend,.078*cos(t),.104*cos(t)))
    shell.loft(profile)
    return shell.finish(wrist)


def _clip(side):
    # A constant-radius bar socket with two round jaw tips. Sweep a rolled
    # lip around the entire C outline, including the inside and both ends.
    hand = _Molding()
    # Bias the clip slightly outward on its wrist boss. The open ends must
    # clear the wide lower corners of the shirt at maximum backswing.
    center = np.array([.018 if side else -.018,-.158,0.])
    radius, thickness, half, fillet = .081,.021,.062,.006
    angles = np.linspace(-2.23,2.23,77)
    radial = np.stack((angles*0,np.cos(angles),np.sin(angles)),axis=1)
    tangent = np.stack((angles*0,-np.sin(angles),np.cos(angles)),axis=1)
    spine = center + radius*radial
    axis = np.array([1.,0.,0.])
    turns = np.linspace(0,pi,19)[:,None]
    tips = [(spine[i],np.cos(turns)*radial[i]+s*np.sin(turns)*tangent[i])
            for i,s in ((0,-1),(-1,1))]
    # Each contour uses normals shared with its neighbors at the tangency.
    for base,direction in [(spine,radial),(spine,-radial),*tips]:
        pts,normals = [],[]
        for s in (-1,1):
            for t in np.linspace(0,pi/2,5)[::s]:
                x = s*(half-fillet+fillet*sin(t))
                r = thickness-fillet+fillet*cos(t)
                pts.append(base+x*axis+r*direction)
                normals.append(s*sin(t)*axis+cos(t)*direction)
        hand.grid(pts,normals)
    for s in (-1,1):
        x = s*half*axis
        r = thickness-fillet
        hand.grid([spine+x+r*radial,spine+x,spine+x-r*radial],s*axis)
        for base,direction in tips:
            hand.grid([base+x+direction*0,base+x+r*direction],s*axis)
    # Short, coaxial wrist stem. Its lower end stops inside the closed
    # palm, before the bore. No side studs or additional fingers.
    hand.loft([(-.081,0,0,0),(-.081,0,.039,.039),(-.069,0,.041,.041),
               (-.05,0,.042,.042),(-.031,0,.043,.043),(-.021,0,.045,.045),
               (-.017,0,.049,.049),(-.014,0,.05,.05),(.006,0,.05,.05),
               (.009,0,.045,.045),(.009,0,0,0)])
    # Roll each hand on its socket so the C can be read from above.
    return hand.finish(matrix(yaw=.39 if side else -.39))


def register():
    parts = {4:_sleeve(0),5:_sleeve(1),6:_clip(0),7:_clip(1)}
    for actor in range(5):
        for i in (0,2,4,5,6,7,8,9):
            key = f'@{actor:02}_{i:02}'
            if i in parts:
                color = G[key][0][1]
                key = f'~walk{i}_{color.hex()}'
                if key not in G:
                    v,ix = parts[i]
                    G[key] = [('',color,v,ix,rest[i],(0,0,b''))]
            track(key,rest[i],0,1,300+actor*10+i)
