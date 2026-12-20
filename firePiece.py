"""One trans-orange insert for the fire cups and the dragon's jaws.
The 554-unit design plane is in the coordinates of the supplied front view.
"""
import numpy as np
from math import pi, sin, cos
from batPiece import _panels

def insert(m,color):
    # Trace each of the five rounded tips. Two nubs and the collar fit a clip.
    outline=[(253,480)]
    def segment(h,k,e,n=6):
        a,b,c,d=map(np.asarray,(outline[-1],h,k,e))
        for t in np.linspace(0,1,n+1)[1:]:
            r=1-t
            outline.append(a*r**3+3*b*t*r*r+3*c*t*t*r+d*t**3)
    segment((254,434),(254,388),(210,359),9)
    segment((199,347),(219,323),(232,342))
    segment((249,375),(283,350),(266,331))
    segment((237,301),(200,245),(198,178),10)
    segment((197,156),(217,158),(224,176))
    segment((235,205),(269,205),(257,175))
    segment((242,118),(253,68),(272,10),11)
    segment((275,-2),(300,2),(295,19))
    segment((283,62),(282,119),(291,141),9)
    segment((298,155),(316,153),(321,138))
    segment((325,120),(324,110),(327,99))
    segment((330,86),(347,85),(350,102))
    segment((362,171),(325,243),(306,263),12)
    segment((294,282),(321,292),(331,270))
    segment((341,252),(366,265),(351,286))
    segment((315,333),(286,383),(292,480),13)
    u=.00725
    q=(np.array(outline)-[272,284])*[u,-u]
    d=np.roll(q,-1,axis=0)-q
    if (q[:,0]*d[:,1]).sum()<0:q=q[::-1];d=np.roll(q,-1,axis=0)-q
    d/=np.linalg.norm(d,axis=1,keepdims=True)
    t=d+np.roll(d,1,axis=0)
    n=t[:,[1,0]]*[1,-1]
    n/=np.linalg.norm(n,axis=1,keepdims=True)
    # Round the perimeter into the body as a single shell. No bright
    # separate core, overlapping lobes or intersecting transparent layers.
    r=.061
    prev=None
    caps=[]
    for angle in np.linspace(-pi/2,pi/2,7):
        p=np.column_stack((q-r*(1-cos(angle))*n,np.full(len(q),r*sin(angle))))
        normals=np.column_stack((n*cos(angle),np.full(len(q),sin(angle))))
        if prev is not None:
            for j in range(len(q)):
                ns=np.array([last[j-1],last[j],normals[j],normals[j-1]])
                m.face(color,[prev[j-1],prev[j],p[j],p[j-1]],ns.mean(0),ns)
        if abs(angle)>1.55:caps.append(p)
        prev,last=p,normals
    for tri in _panels(caps[0][:,:2]):
        for side,cap in zip((-1,1),caps):m.face(color,cap[list(tri)],(0,0,side))
    m.turn(color,0,0,[(-1.932,.176),(-1.911,.201),(-1.419,.201),(-1.375,.173)],24)
    # Molded clip pegs on opposite faces and transverse bar.
    for x,z in ((1,0),(0,-1),(0,1)):
        prev=None
        for length,radius in ((.145,.085),(.376 if x else .239,.085),(.398 if x else .257,.070)):
            xy=np.linspace(0,2*pi,17)[:-1]
            v=np.array([(z*cos(a),sin(a),-x*cos(a)) for a in xy])
            p=v*radius+[x*length,-1.503,z*length]
            if prev is not None:
                for j in range(len(p)):
                    m.face(color,[prev[j-1],prev[j],p[j],p[j-1]],v[j],[v[j-1],v[j],v[j],v[j-1]])
            prev=p
        m.face(color,p,(x,0,z))
    return m
