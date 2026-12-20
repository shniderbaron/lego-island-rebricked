"""Right, down, forward. Assemble the model before the lens, never in image space."""
from math import cos,sin,pi,hypot,log
import numpy as np

class Space:
    def __init__(self,kit,x=0,y=0,z=0,angle=0):
        self.kit=kit
        self.x,self.y,self.z,self.angle=x,y,z,angle
        self.c,self.s=cos(angle),sin(angle)
    @property
    def key(self):return self.kit.key
    @key.setter
    def key(self,k):self.kit.key=k
    def pos(self,x,y,z):
        return self.x+self.c*x-self.s*z,self.y+y,self.z+self.s*x+self.c*z
    def at(self,x,y,z,angle=0):
        return Space(self.kit,*self.pos(x,y,z),self.angle+angle)
    def proj(self,x,y,z):
        x,y,z=self.pos(x,y,z)
        k=680/(680-z)
        return 320+(x-320)*k,196+(y-196)*k,680*log(k)
    def poly(self,points,color,mat=0,normals=None):
        if normals is not None and self.angle:
            normals=[(x*self.c+z*self.s,y,-x*self.s+z*self.c) for x,y,z in normals]
        self.kit.poly([self.proj(*p) for p in points],color,mat,normals)
    def block(self,x1,y1,x2,y2,z,color,depth=6,r=1,mat=0):
        # Hard planar faces, softened injection-mould parting edges.
        x,u=sorted([x1,x2]);y,v=sorted([y1,y2])
        b=min((u-x)*.24,(v-y)*.24,depth*.24,r)
        def section(z,t):
            return [(x+b,y+t,z),(u-b,y+t,z),(u-t,y+b,z),(u-t,v-b,z),
                    (u-b,v-t,z),(x+b,v-t,z),(x+t,v-b,z),(x+t,y+b,z)]
        rear=section(z-depth,0)
        lip=section(z-b,0)
        front=section(z,b*.78)
        self.poly(rear,color,mat)
        self.poly(front,color,mat)
        for a,d in ((rear,lip),(lip,front)):
            for j in range(8):self.poly([a[j-1],a[j],d[j],d[j-1]],color,mat)
    def post(self,x,top,bottom,z,radius,color,rt=None,mat=0):
        if rt is None:rt=radius
        w=min(.6,min(rt,radius)*.15,(bottom-top)*.24)
        n=32 if radius>8 else 20
        ring=[(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)]
        prev=None
        for y,r,ny in [(top,rt-w,.92),(top+w,rt,0),(bottom-w,radius,0),(bottom,radius-w,-.92)]:
            curr=[(x+c*r,y,z+s*r) for c,s in ring]
            normal=[(c,ny+(radius-rt)/(bottom-top),-s) for c,s in ring]
            if prev:
                for j in range(n):
                    self.poly([prev[j-1],prev[j],curr[j],curr[j-1]],color,mat,
                        [last[j-1],last[j],normal[j],normal[j-1]])
            if ny:self.poly(curr,color,mat)
            prev,last=curr,normal
    def stud(self,x,y,z,r,color,mat=0):self.post(x,y,y+.60*r,z,r,color,mat=mat)
    def disc(self,x,y,z,rx,ry,color,mat=0):
        self.poly([(x+rx*cos(i*pi/20),y+ry*sin(i*pi/20),z) for i in range(40)],color,mat)
    def line(self,x1,y1,x2,y2,z,width,color,mat=0):
        dx,dy=x2-x1,y2-y1
        w=width*.5/max(.001,hypot(dx,dy))
        self.poly([(x-s*dy*w,y+s*dx*w,z) for x,y,s in [(x1,y1,1),(x2,y2,1),(x2,y2,-1),(x1,y1,-1)]],color,mat)
