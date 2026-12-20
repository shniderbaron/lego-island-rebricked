"""Street furniture, paired signals and the closed traffic route."""
from math import sin,cos,pi
import numpy as np
from lanes import course,crossSignals
from cast import track,matrix
from towncars import registerCars

def signals(parts3):
    def mast(box,stud,cyl,bar):
        grey='b3b8be';dark='121720';gloss='292e37'
        box('868e96',(0,-.045,0),(.612,.09,.612))
        box(grey,(0,.058,0),(.618,.116,.618))
        for x in [-.15625,.15625]:
            for z in [-.15625,.15625]:stud(grey,(x,.116,z))
        cyl(grey,(0,.108,0),(0,.206,0),.124,.096,N=20)
        cyl('d0d3d6',(0,.18,0),(0,2.03,0),.053,N=18)
        cyl(dark,(0,1.851,0),(0,2.045,0),.109,N=16)
        box(dark,(0,2.52,0),(.347,1.09,.324))
        box(gloss,(0,3.096,0),(.359,.06,.37))
        stud(dark,(0,3.126,0),.098,N=22)
        bar(dark,(-.171,3.116,.142),(.171,3.116,.142),.072)
        from scenery import pitch
        box(dark,(0,3.057,.249),(.354,.063,.218),pitch(-.31))
        box(dark,(0,.99,.124),(.239,.334,.183))
        cyl('f4b50c',(0,1,.21),(0,1,.29),.101,N=18)
        cyl('ffd833',(0,1,.29),(0,1,.301),.079,N=18)
        for j,paint in enumerate(['6c1115','805107','095832']):
            y=2.87-.35*j
            cyl(gloss,(0,y,.146),(0,y,.224),.155,N=24)
            cyl(paint,(0,y,.224),(0,y,.252),.135,.124,N=24)
            cyl(paint,(0,y,.242),(0,y,.31),.086,N=24)
    parts3('crossing',mast)
    for j,(outer,inner) in enumerate([('f51219','ff4835'),('ffa703','ffda21'),('09dd49','37ff6d')]):
        def dome(box,stud,cyl,bar):
            y=2.87-.35*j
            cyl(outer,(0,y,.223),(0,y,.258),.137,.126,N=24)
            cyl(inner,(0,y,.258),(0,y,.313),.091,.085,N=24)
            cyl(outer,(0,y,.313),(0,y,.317),.065,N=24)
        parts3('signal'+str(j),dome)
    def signal(x,y,z,yaw,group,side):
        pose=matrix(x,y+.006,z,-yaw)
        track('~crossing',pose,mode=280)
        for i in range(3):track('~signal'+str(i),pose,mode=281+6*group+3*side+i)
    points,stops=course()
    a=np.asarray(points)
    route=np.zeros((len(a),4,4))
    delta=np.roll(a[:,:3],-1,axis=0)-a[:,:3]
    lap=np.linalg.norm(delta,axis=1).sum()
    # Four float3s per sample. Center, unit tangent and blinker,
    # stop-line group and steering angle, spare.
    route[:,0,:3]=a[:,:3]
    d=delta[:,::2]+np.roll(delta[:,::2],1,axis=0)
    d/=np.linalg.norm(d,axis=1)[:,None]
    route[:,1,:2]=d
    route[:,1,2]=a[:,3]
    turn=np.unwrap(np.arctan2(d[:,0],d[:,1]))
    w=round(.59*len(a)/lap)
    arc=np.roll(turn,-w)-np.roll(turn,w)
    route[:,2,1]=np.arctan(1.5625*np.sin(arc)/(2*w*lap/len(a)))
    for x,z in [(27.63,-6.79),(-33.16,-55.37)]:
        route[np.argmin((a[:,0]-x)**2+(a[:,2]-z)**2),2,2]=1.
    for i,x,y,z,yaw in stops:
        group=int(abs(cos(yaw))>.5)
        route[i,2,0]=1+group
        signal(x,y,z,yaw,group,0)
    for args in crossSignals:signal(*args,1)
    track('~crossing',route,0,lap,mode=299)
    registerCars()
    from townpark import benchVisitor
    benchVisitor()

