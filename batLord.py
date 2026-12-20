"""Black bat helm, scalloped banner cape and gold-buttoned guard uniform."""
from math import sin,cos,pi
import numpy as np
from cast import rest,G,wave,matrix
from scenery import V,I,X,Y,Z,spindle,stud,panel,cylinder as rod,emit,box
from skeletonMold import sweep
ink='141521';char='292936';gold='ffcf23';wine='a41432';red='c12239';steel='626570'
def seam(c,a,b,r):rod(c,a,b,r,N=12)
def badge(c,p0,outline,rev=1):
    for a,b in zip(outline,outline[1:]+outline[:1]):
        emit(c,[p0,a,b][::rev])
def helm():
    from hauntedCast import _eye
    spindle(gold,V((0,0,0)),I,[(1.078,.115),(1.113,.18),(1.138,.19),(1.39,.19),(1.421,.15),(1.425,0)],40)
    spindle(ink,V((0,0,0)),I,[(1.345,.15),(1.345,.242),(1.360,.244),(1.414,.237),(1.461,.213),
        (1.509,.161),(1.532,.103),(1.536,.092),(1.588,.092),(1.595,.086),(1.595,.061),(1.55,.061),(1.55,0)],48)
    # Two curved cheek guards, with eye openings through to the printed yellow head.
    for s in (-1,1):
        def p(a,y,r=.235):return V((s*r*sin(a),y,-r*cos(a)))
        _eye(s*.075,1.284,.023,.024,.19,.19)
        seam(ink,p(.18,1.30,.194),p(.66,1.338,.194),.011)
        # Rounded, narrow visor holes wrap the original head. The top edge
        # meets the center ridge in a shallow V and the cheek curls up at the temples.
        def low(a):return 1.112+.067*sin(min(a,pi/2))**2 if a<pi/2 else 1.145+.034*cos(a-pi/2)
        def edge(a,sign):
            t=max(0,min(1,(a-.073)/.593))
            window=(max(0,1-(2*t-1)**4))**.5
            return 1.276+.021*t+sign*.046*window
        arc=np.unique(np.r_[np.linspace(0,pi,68),np.linspace(.073,.666,25),.0734,.6656])
        for a,b in zip(arc,arc[1:]):
            for lower,upper in [(low,lambda x: edge(x,-1)),(lambda x: edge(x,1),lambda x:1.35)]:
                for r,d in [(.237,1),(.216,-1)]:
                    panel(ink,*[p(a,lower(a),r),p(a,upper(a),r),p(b,upper(b),r),p(b,lower(b),r)][::s*d])
            for fn in [low]+([lambda x:edge(x,1),lambda x:edge(x,-1)] if a>=.073 and b<=.666 else []):
                panel(ink,p(a,fn(a)),p(b,fn(b)),p(b,fn(b),.216),p(a,fn(a),.216),both=True)
        # Raised hinged bat wings running out from the side pins.
        rod(ink,(s*.21,1.339,0),(s*.293,1.339,0),.068,N=22)
        def wing(x,y,z):return V((s*x,1.339+y,z+.13*(x-.24)))
        bottom=[(.25,-.043),(.296,-.02),(.33,-.023),(.354,-.044),(.366,-.007),(.385,.013),(.413,.023),
                (.447,.021),(.443,.06),(.457,.085),(.488,.108),(.521,.11),(.509,.168),(.521,.214),(.555,.277)]
        def top(x):return min(.277,.047+(x-.25)*2.21)
        for (x,y),(u,v) in zip(bottom,bottom[1:]):
            for dz in (-.022,.022):
                panel(char,wing(x,y,dz),wing(u,v,dz),wing(u,top(u),dz),wing(x,top(x),dz),both=True)
            for z1,z2 in [(y,v),(top(x),top(u))]:
                panel(ink,wing(x,z1,-.022),wing(u,z2,-.022),wing(u,z2,.022),wing(x,z1,.022),both=True)
        for a,b in [((.277,.006),(.355,.263)),((.355,.263),(.554,.277)),((.355,.23),(.52,.109)),((.319,.13),(.447,.021)),((.298,.04),(.354,-.043))]:
            for z in (-.023,.023):seam(ink,wing(*a,z),wing(*b,z),.013)
    sweep(ink,[(0,1.114,-.244),(0,1.358,-.244),(0,1.445,-.219),(0,1.507,-.159),(0,1.539,-.081)],.047,.041,.009)
def cloak():
    def point(u,v,d=0):
        width=.239+.486*np.sqrt(v)
        hem=.215+.058*(abs(sin(u*4*pi))**.64)
        return V((width*u,1.075+(hem-1.075)*v,.152+v*.226-.117*u*u+.022*sin(u*4*pi)**2+d))
    for u in np.arange(-1,1,.025):
        for a,b in zip([0,.04,.14,.34,.58,.85],[.04,.14,.34,.58,.85,1]):
            panel('938f83',point(u,a),point(u,b),point(u+.025,b),point(u+.025,a),both=True)
    # The rear print follows the folds of the cape.
    for s in (-1,1):
        path=[(0,.13,.85),(.08,.16,.766),(.13,.203,.703),(.164,.187,.656),(.216,.12,.49),(.253,.085,.452),(.294,.06,.392),(.318,.14,.37)]
        def span(u,v,h):return point(u*s,v,h)
        for (x,yl,yh),(z,bl,bh) in zip(path,path[1:]):
            for t in np.linspace(0,.95,20):
                def q(u,a,b,t):return span(u,a*(1-t)+b*t,.012)
                panel(ink,q(x,yl,yh,t),q(z,bl,bh,t),q(z,bl,bh,t+.05),q(x,yl,yh,t+.05),both=True)
        for a,b in [((.028,.217),(.13,.255)),((.13,.255),(.25,.135)),((.225,.34),(.136,.311)),((.136,.311),(.115,.43)),((.046,.456),(.078,.597))]:
            seam(wine,span(*a,.021),span(*b,.021),.009)
def court():
    from walkingRig import _clip,_sleeve
    rig=rest.copy()
    wave(rig,0,.29);wave(rig,1,.29)
    for j in [0,2,8,9]:
        for _,_,v,ix,_,_ in G[f'@00_{j:02}']:
            emit(red if j==0 else ink if j==2 else steel,v[ix,:3]@rig[j,:3,:3]+rig[j,3,:3])
    for s in (0,1):
        for j,kind,c in [(4,_sleeve,ink),(6,_clip,gold)]:
            v,ix=kind(s);m=rig[j+s];emit(c,v[ix,:3]@m[:3,:3]+m[3,:3])
    # Straight printed gold clasps and a silver studded belt.
    for x in [-.187,-.064,.064,.187]:
        box(wine,(x,.798,-.138),(.026,.355,.007))
        for y in (.641,.755,.869,.983):
            rod('ffd472',(x,y,-.14),(x,y,-.147),.013,N=16)
    box(ink,(0,.702,-.147),(.52,.048,.009))
    for x in np.arange(-.231,.24,.051):box('dedbe3',(x,.702,-.153),(.043,.026,.005))
    for s in (-1,1):
        panel(ink,(0,1.084,-.141),(s*.19,1.084,-.141),(s*.102,1.013,-.145),(0,1.03,-.145),both=True)
        seam('be9545',(0,1.045,-.148),(s*.117,1.063,-.148),.011)
    cloak()
