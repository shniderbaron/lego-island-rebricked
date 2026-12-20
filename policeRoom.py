"""Station facing the lift. One floor, two workbenches and a single world scale.
All coordinates are lengths in part space. Positive Z points out of the rear wall.
"""
from math import sin,cos,pi
from roomSpace import Space
import policeDoor,policeNotices,policeFixtures
from policeFixtures import cap,course,pier,_lathe
from panelKit import badge
red,oxblood,white,blue,navy='dc151c','860e1c','f8fafc','0546cf','092783'
gold,black,cool,metal='ffb416','14202e','d6e4f4','758aa4'
floor=325

def casing(s,x,y,z,rows):
    # Fronts on a shared carcase. Return reveals under the rolled handles.
    s.block(x,y,x+91,y+180,z-2,metal,38,1)
    cap(s,x-2,y-6.34,z+.8,95/6,6,'9eafc3')
    s.block(x-2,y+180,x+93,y+190,z+2,navy,44,1.3)
    for j in range(rows):
        u=x+45.5*j
        s.block(u+.6,y+.7,u+45,y+179,z,cool,4,1.4)
        for b in [14,19,24,145,150,155]:
            s.block(u+9,y+b,u+36,y+b+2.3,z+1,black,2,.4)
            s.block(u+9,y+b-.7,u+36,y+b+.6,z+2,metal,3,.37)
        s.block(u+31,y+89,u+39,y+109,z+1,black,3,.9)
        s.block(u+31,y+91,u+38,y+104,z+4,'96abc0',5,1)
        _lathe(s,u+34.5,y+97,z+4,[(4,0),(5.2,2),(5.2,4),(3.9,5)],'b9c6d5',True)
        shield(s.at(u+23,y+57,z+1),13)

def shield(s,r):
    # enamel print and raised shield mount
    rim=[(-.98,-.86),(-.41,-.76),(0,-1),(.41,-.76),(.98,-.86)]
    rim+=[(cos(i*pi/30),.12+sin(i*pi/30)) for i in range(31)]
    for j,(c,a) in enumerate([(black,1),(white,.88)]):
        for u,v in zip(rim,rim[1:]+rim[:1]):
            s.poly([(0,0,j*.31),(r*u[0]*a,r*u[1]*a,j*.31),(r*v[0]*a,r*v[1]*a,j*.31)],c)
    s.block(-r*.86,-r*.53,r*.86,-r*.17,.57,black,.25,.06)
    def star(j):
        t=r*(.67 if j%2==0 else .27)
        return sin(j*pi/5)*t,-.11*r-cos(j*pi/5)*t,.83
    for j in range(10):s.poly([(0,0,.83),star(j),star(j+1)],gold)

def desk(d,left):
    # Eight by three studs, three brick courses plus base and trim plates.
    B=d.block
    base=blue if left else 'dbebfa'
    rim=blue if left else black
    B(-74,-3.4,74,0,27,oxblood,54,.57)
    course(d,-76,-8,76,-3.4,28,56,red,2)
    B(-67,-60,67,-8,24,navy if left else metal,48,1)
    for row in range(3):
        y=-8-row*17.4
        offsets=[-68,-34,34,68] if row!=1 else [-68,-17,17,68]
        for a,b in zip(offsets,offsets[1:]):B(a,y-17.4,b,y,26,base,52,.85)
    for u in (-61,50):
        B(u,-60,u+11,-8,27.7,rim,55,.78)
    B(-79,-66,79,-60,30,gold,60,.81)
    B(-80,-74,80,-66,30,rim,60,1.1)
    # Terminal feet, coffee tray and lid leave these pitches clear.
    for u in ([-70,70] if left else [-70,-50]):
        for v in (-19,0,19):d.stud(u,-77.52,v,5.9,rim)
    if left:
        policeFixtures.coffee(d.at(39,-74,-3))
        d.key=14
        policeFixtures.box(d.at(-27,-74,4))
    else:
        d.key=16
        policeFixtures.radio(d.at(20,-74,-1))
    d.key=0

def rail(s,side):
    # Straight 1x4 rails with two hollow studs. Two lengths per side.
    pitch=17.5
    x=187.5 if not side else 457.5
    direction=1 if side else -1
    y=284
    for j in range(2):
        a=x+direction*(j*4-1)*pitch
        u,v=sorted((a-.494*pitch,a+3.494*pitch) if side else (a+.494*pitch,a-3.494*pitch))
        s.block(u,y,v,y+3,348,red,17,.62)
        s.block(u,318,v,325,348,red,17,.65)
        for i in range(4):
            cx=a+direction*i*pitch
            s.post(cx,y+2.9,316,339.5,3.32,red)
            s.post(cx,314,318.3,339.5,5.17,red)
            if j==0 and i==1:continue
            if i in (0,3):
                s.post(cx,y-3.35,y+.1,339.5,5.18,red)
                s.post(cx,y-3.45,y-3.32,339.5,3.1,oxblood)
            else:s.post(cx,y-.2,y+.1,339.5,3.36,oxblood)
    # Lock the mast to the top plate. The switch is keyed to the projected cap.
    z=339.5
    s.post(x,273,284,z,8,navy)
    s.post(x,272,275,z,7,blue)
    s.post(x,237,273,z,3,white)
    s.block(x-3,234,x+3,242,z+4.4,white,7,1)
    u,v,w=s.proj(x,238,z+5.9)
    badge(s.kit,9 if side else 7,u,v,21,'right' if side else 'left',z=w)

def floorPrint(s):
    # Thin badge inlay on the actual floor surface. y never varies with depth.
    def pt(u,v,h=0):return (310+u*61,324.81-h,229+v*42)
    rim=[(-1,-.9),(-.45,-.8),(0,-1),(.45,-.8),(1,-.9)]
    rim+=[(cos(j*pi/48),.10+.9*sin(j*pi/48)) for j in range(49)]
    for n,(a,c) in enumerate([(1,white),(.925,black),(.84,white)]):
        for u,v in zip(rim,rim[1:]+rim[:1]):
            s.poly([pt(0,0,n*.065),pt(u[0]*a,u[1]*a,n*.065),pt(v[0]*a,v[1]*a,n*.065)],c)
    s.poly([pt(x,z,.22) for x,z in [(-.83,-.51),(.83,-.51),(.83,-.16),(-.83,-.16)]],black)
    def star(i):
        a=.64 if not i%2 else .28
        return pt(a*sin(i*pi/5),-.13-a*cos(i*pi/5),.30)
    for i in range(10):s.poly([pt(0,0,.3),star(i),star(i+1)],gold)
    for j in range(8):
        s.block(399,323.95,441,325,227+16*j,'acb7c9',9,.32)

def police(m):
    s=Space(m)
    B=s.block
    # Panels run right into the jambs, leaving a through-opening at the lift.
    for a,b,h in [(-150,335,325),(405,790,325),(335,405,110)]:
        s.poly([(a,0,0),(b,0,0),(b,h,0),(a,h,0)],'edf1f5',4)
        if h>110:
            B(a,143,b,149,2.1,gold,3,.53)
            B(a,314,b,325,4,red,5,.9)
    s.poly([(-270,floor,-2),(910,floor,-2),(910,floor,580),(-270,floor,580)],'515c6c',3)
    s.poly([(-270,21,-2),(910,21,-2),(910,21,540),(-270,21,540)],'b4c9e0',5)
    # Lock the cornice to the recurring ceiling studs and recess the clerestory.
    B(-155,21,790,59,2,'889ebd',4,1)
    cap(s,-121,54,21,20,44,'89b7eb',(13,14,30,31))
    course(s,-155,62,790,69,15,16,'92b6e0',15)
    course(s,-155,69,790,73,14,15,'5e7a9b',15)
    for x in (-85,182,500,732):
        pier(s,x,62,325,11,12,2,cool,navy,white)
    for x in (144,493):
        s.post(x,21,31,81,22,navy)
        s.post(x,30,33,81,19,blue)
        s.post(x,32,36,81,16,'dcf8ff',mat=1)
    policeDoor.door(s.at(370,325,0))
    policeNotices.board(s.at(43,93,2.4),124,137,0)
    policeNotices.board(s.at(212,111,2.4),103,107,1)
    cap(s,514,125.4,19,14,2,blue)
    B(514,131,544,178,16,blue,17,1)
    shield(s.at(529,153,17),12)
    for x in (-33,674):casing(s,x,135,60,2)
    # Sorting bin, with two 2x3 roof slopes and a letter slot.
    B(231,317,290,325,62,cool,43,1)
    for h in (265,291):B(231,h,290,h+26,62,white,43,.74)
    B(230,261,291,267,63,gold,46,1)
    for a,b,v in [(230,244,-1),(291,277,1)]:
        face=[(a,261,63),(b,247,63),(b,261,63)]
        s.poly(face,red)
        s.poly([(a,261,63),(a,261,17),(b,247,17),(b,247,63)],red)
    B(244,247,277,261,63,red,46,.5)
    B(248,254,273,260,63.8,black,2,.4)
    for x in [251,268]:s.stud(x,244,30,5,red)
    desk(s.at(163,floor,93,-.072),True)
    desk(s.at(468,floor,86,.072),False)
    floorPrint(s)
    rail(s,0);rail(s,1)
    B(433,160,454,184,14,metal,15,1)
    x,y,z=s.proj(443,171,15)
    badge(m,11,x,y,22.5,'info',z=z)
    # Non-circular props carry their full projected bounding ellipse.
    m.anchors[14]=(106,232,48,32)
    m.anchors[16]=(513,225,66,43)
    assert all(mat%16!=2 for _,mat in m.batch)
