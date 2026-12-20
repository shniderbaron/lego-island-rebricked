"""Back-project surveyed outlines into the original fixed lenses. Units are plate pixels at the back wall."""
from math import cos,sin,pi,exp,hypot,log1p,expm1
from collections import defaultdict
import numpy as np

class Kit:
    def __init__(self):
        self.batch=defaultdict(list)
        self.key=0
        self.anchors={}
        self.portraitTextures={}
    def poly(self,points,color,mat=0,normals=None):
        p=np.asarray(points,float)
        if len(p)<3:return
        assert p.shape[1]==3 and len(color.lstrip('#'))==6,(points,color)
        d=np.exp(-p[:,2]/680)
        xyz=np.stack([(p[:,0]-320)*d,(196-p[:,1])*d,680*d],1)
        if mat in (3,4,5) and normals is None:
            from roomSurfaces import tile
            if tile(self,xyz,color,mat):return
        for j in range(1,len(p)-1):
            inds=[0,j,j+1]
            a,b,c=xyz[inds]
            n=np.cross(b-a,c-a)
            area=np.linalg.norm(n)
            if area<1e-6 or abs(n@a)<.00001:continue
            # In the left-handed camera the front side faces negative Z.
            if n@a>0:
                n=-n
                inds.reverse()
            N=np.broadcast_to(n/area,(3,3)) if normals is None else np.asarray(normals)[inds]
            self.batch[(color.lstrip('#'),mat+16*self.key)].append(np.column_stack([xyz[inds],N,p[inds,:2]/[640,480]]))
    def block(self,x1,y1,x2,y2,z,color,depth=6,r=1,mat=0):
        x1,x2=sorted((x1,x2));y1,y2=sorted((y1,y2))
        r=min(r,(x2-x1)*.26,(y2-y1)*.26,depth*.35)
        def rim(t,a,b):
            f=exp(-a/680)
            return [(320+(x-320)*f,196+(y-196)*f,z-b) for x,y in [(x1+t,y1+t),(x2-t,y1+t),(x2-t,y2-t),(x1+t,y2-t)]]
        side=rim(0,0,r)
        front=rim(r,0,0)
        self.poly(front,color,mat)
        back=rim(0,depth,depth)
        for a,b in ((front,side),(side,back)):
            for j in range(4):self.poly([a[j-1],a[j],b[j],b[j-1]],color,mat)
    def disc(self,x,y,z,rx,ry,color,mat=0):
        self.poly([(x+rx*cos(i*pi/28),y+ry*sin(i*pi/28),z) for i in range(56)],color,mat)
    def line(self,x1,y1,x2,y2,z,width,color,mat=0):
        dx,dy=x2-x1,y2-y1
        r=.5*width/max(.0001,hypot(dx,dy))
        self.poly([(x-s*dy*r,y+s*dx*r,z) for x,y,s in [(x1,y1,1),(x2,y2,1),(x2,y2,-1),(x1,y1,-1)]],color,mat)
    def pavement(self,outline,col,back,front,z0,z1):
        # A single inverse-depth equation keeps the tiles coplanar across
        # the entire room, including the two widescreen returns.
        k=expm1((z1-z0)/680.)/(front-back)
        self.poly([(x,y,z0+680*log1p(k*(y-back))) for x,y in outline],col,3)
    def post(self,x,top,bottom,z,radius,color,rt=None,mat=0):
        if rt is None:rt=radius
        # Lathe around the 3-D axis, including the off-centre rays. A
        # projected ellipse painted over a barrel detaches near screen edges.
        def point(a,y,r):
            depth=-r*sin(a)/680.
            return (320+(x-320+r*cos(a))/(1+depth),196+(y-196)/(1+depth),z-680*log1p(depth))
        ang=np.linspace(0,2*pi,41 if max(rt,radius)>7 else 25)
        bevel=min(.72,.14*min(rt,radius),abs(bottom-top)*.22)
        rings=((top,rt-bevel,.9),(top+bevel,rt,.0),(bottom-bevel,radius,.0),(bottom,radius-bevel,-.9))
        def ring(a,item):
            y,r,s=item
            h=(radius-rt)/max(.01,abs(bottom-top))
            return point(a,y,r), (cos(a),s+h,-sin(a))
        for a,b in zip(ang,ang[1:]):
            for t,u in zip(rings,rings[1:]):
                pts,N=zip(ring(a,t),ring(b,t),ring(b,u),ring(a,u))
                self.poly(pts,color,mat,N)
        for y,r,h in (rings[0],rings[-1]):
            self.poly([point(a,y,r) for a in ang[:-1]],color,mat,[(0,1 if h>0 else -1,0)]*(len(ang)-1))
    def stud(self,x,y,z,r,color,mat=0):
        self.post(x,y,y+.42*r,z,r,color,mat=mat)
    def register(self,name,mode):
        from cast import G,track,matrix
        rows=[]
        for (color,mat),tris in sorted(self.batch.items(),key=lambda b:b[0][1]%16==13):
            for k in range(0,len(tris),21000):
                v=np.concatenate(tris[k:k+21000])
                assert np.isfinite(v).all()
                tag=str(mat)
                if mat//16 in self.anchors:
                    # Store the actual part centre and radii in tenths of
                    # a presenter unit. Older renderers read the numeric tag.
                    tag+=':'+','.join(str(round(n*10)) for n in self.anchors[mat//16])
                    assert len(tag)<48
                rows.append((tag,bytes.fromhex(color+'ff'),v,np.arange(len(v)),matrix(),self.portraitTextures.get((color,mat),(0,0,b''))))
        G[name]=rows
        track(name,matrix(),0,1,mode)
        print(name,len(rows),'draw groups',sum(len(r[2])//3 for r in rows),'triangles')
def interiors():
    import hospitalKit,garageKit,infoKit,skyKit,foyerKit
    import buildKit,policeRoom,policeEntry,serviceEntryKit,scoreKit,bookKit,jukeboxKit,panelKit
    for i,build in enumerate([hospitalKit.build,garageKit.build,infoKit.build,skyKit.observe,skyKit.sea,
                              skyKit.welcome,skyKit.down,skyKit.lift,foyerKit.elevator,foyerKit.entry,
                              buildKit.build,buildKit.race,buildKit.jetski,buildKit.copter,policeRoom.police,
                              scoreKit.scores,scoreKit.history,bookKit.register,jukeboxKit.build,policeEntry.foyer,
                              serviceEntryKit.build]):
        m=Kit()
        build(m)
        panelKit.finish(m,i+1)
        if any(t%16==2 for _,t in m.batch):
            raise ValueError("Background image material in interior %02d"%(i+1))
        # Rotating assemblies need surfaces that face away at rest.
        double={4:(315,317,388,389,390),16:(6,7,8,9,390,391,392,393)}.get(i+1,())
        for (_,t),tris in m.batch.items():
            if t//16 in double:
                back=np.asarray(tris)[:,::-1].copy()
                back[:,:,3:6]*=-1
                tris.extend(back)
        m.register('~set%02d'%(i+1),700+i)

