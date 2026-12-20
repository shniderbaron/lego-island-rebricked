"""Molded controls. All centers are in the original 640 by 480 action space.
The numeric key is the ID of the first child of the native control."""
from math import sin,cos,pi
W='f7f8f3';R='d60b19';N='172335';Y='ffcb0c';B='094ac9';I='c0cfd8'
def bell(m,x,y,z,axis,lenScale,radius,c,inside,throat):
    # Cup with a rolled rim, inset bell and closed back. Model the lathe
    # in the optical frame, then project its actual transverse distances.
    from math import hypot,log,exp
    a,b=axis
    mag=hypot(a,b);a/=mag;b/=mag
    rings=[(0,.53,c),(.14,.55,c),(.79,.875,c),(.88,.97,c),(.94,1,c),
           (.986,.98,c),(1,.93,c),(1,.81,c),(.968,.755,c),
           (.89,.72,inside),(.28,.37,inside),(.26,.345,throat)]
    def row(h,r):
        q=[]
        for i in range(36):
            t=i*pi/18
            u,v=cos(t)*radius*r,sin(t)*radius*r
            k=1+(lenScale*h*b+u*a)/680
            q.append((320+(x-320+lenScale*h*a-u*b)/k,196+(y-196+v)/k,z-680*log(k)))
        return q
    for i,(h,r,col) in enumerate(rings):
        pts=row(h,r)
        if i:
            dh=(h-rings[i-1][0])*lenScale;dr=(r-rings[i-1][1])*radius
            s=hypot(dh,dr)
            normals=[]
            for j in range(36):
                t=j*pi/18
                normals.append(((-a*dr-b*dh*cos(t))/s,-dh*sin(t)/s,(-b*dr+a*dh*cos(t))/s))
            for j in range(36):
                m.poly([prev[j-1],prev[j],pts[j],pts[j-1]],col,0,
                       [normals[j-1],normals[j],normals[j],normals[j-1]])
        prev=pts
    m.poly(pts,throat)
def button(m,x,y,z,r,c=W,edge=N,ry=None):
    # Continuous rolled ABS edge. Use smooth normals round the perimeter
    # and a separate front so printed faces stay crisp and planar.
    h=ry or r
    slices=48
    def row(i,s,d):
        a=i*2*pi/slices
        return x+r*s*cos(a),y+h*s*sin(a),z+d*r
    for s,t,d,e,color,bend in [(1,1,-.31,-.16,edge,.06),(1,.964,-.16,-.09,edge,.42),(.964,.93,-.09,-.036,c,.65),(.93,.879,-.036,0,c,.94)]:
        for j in range(slices):
            def normal(a):return (cos(2*pi*a/slices)*(1-bend),-sin(2*pi*a/slices)*(1-bend),-bend)
            m.poly([row(j,s,d),row(j+1,s,d),row(j+1,t,e),row(j,t,e)],color,0,
                [normal(j),normal(j+1),normal(j+1),normal(j)])
    m.disc(x,y,z,.879*r,.879*h,c)

def badge(m,id,x,y,r,style,ry=None,z=35):
    # The ink and cap share the same control transform and hit ellipse.
    # Recess the stem into the post. Keep the post fixed during a press.
    h=ry or r
    m.block(x-.32*r,y-.33*h,x+.32*r,y+.33*h,z-r*.21,N,15,.65)
    m.key=id
    m.anchors[id]=(x,y,r,h)
    button(m,x,y,z,r,W,'526479',ry)
    h=ry or r
    def shape(points,c=R):m.poly([(x+r*u,y+h*v,z+.76) for u,v in points],c)
    def bar(a,b,c,d,w):
        m.line(x+a*r,y+b*h,x+c*r,y+d*h,z+.83,r*w,R)
        for u,v in [(a,b),(c,d)]:m.disc(x+u*r,y+v*h,z+.87,r*w/2,r*w/2,R)
    if style in ('left','right'):
        s=1 if style=='right' else -1
        shape([(-.65*s,-.175),(.13*s,-.175),(.13*s,.175),(-.65*s,.175)])
        shape([(.04*s,-.55),(.709*s,0),(.04*s,.55)])
    elif style=='info':
        m.disc(x,y-h*.475,z+.85,r*.189,h*.189,R)
        shape([(-.29,-.156),(.153,-.156),(.153,.475),(-.15,.475),(-.15,.02),(-.29,.02)])
        shape([(-.29,.398),(.29,.398),(.29,.584),(-.29,.584)])
    else:
        l=[(-.295,-.285),(-.23,-.4),(0,-.467),(.263,-.4),(.315,-.235),(.22,-.09),(.055,0)]
        l.extend([(-.275,.31),(-.275,.423),(.31,.423)] if style=='2' else [(0,0),(.228,.044),(.317,.201),(.265,.362),(.065,.455),(-.173,.411),(-.301,.301)])
        for a,b in zip(l,l[1:]):bar(*a,*b,.175)
    m.key=0

def exit_sign(m,set,id,x,y,w,h):
    # The four return signs seat into the wall on a pin behind the triangle.
    # Their body, border, print and hit area all travel on the same button.
    z=(25,21,26,24)[set-11]
    cx,cy=x+w*.5,y+h*.65
    m.block(cx-4,cy-4,cx+4,cy+4,z-2,'657282',z,1)
    m.key=id
    m.anchors[id]=(cx,y+.5*h,w*.5,h*.5)
    from buildKit import panel
    panel(m,[(x,y+h,z),(cx,y,z),(x+w,y+h,z)],'6b1720',5)
    def face(pts,i,c):m.poly([(x+u*w,y+v*h,z+i) for u,v in pts],c)
    face([(0,1),(.49,.025),(1,1),(.99,1.05),(.02,1.05)],0,'6b1720')
    face([(0,1),(.495,0),(1,1)],1,R)
    face([(.096,.94),(.495,.135),(.904,.94)],2,(W,Y,B,N)[set-11])
    # Four molded workshop emblems on the inset faces.
    cx=x+w*.5;cy=y+h*.646
    if set==11:
        for i in range(32):
            a=i*pi/16;b=a+pi/16
            m.poly([(cx,cy,z+4),(cx+8*cos(a),cy+6*sin(a),z+4),
                    (cx+8*cos(b),cy+6*sin(b),z+4)],'16844e' if (i+4)%32<16 else R)
    elif set==12:
        for i in range(4):
            for j in range(3):
                u=cx-8+4*i;v=cy-5+3.3*j
                m.block(u,v,u+4,v+3.3,z+4,W if (i+j)%2 else N,1,.14)
    elif set==13:
        for i in range(32):
            a=i*pi/16;b=a+pi/16
            m.poly([(cx+r*cos(t),cy+.8*r*sin(t),z+4) for r,t in [(4,a),(8,a),(8,b),(4,b)]],
                W if (i+2)%8<4 else R)
    else:
        m.block(cx-7,cy-5,cx+7,cy+5,z+4,N,1,.26)
        for i in range(5):
            a=i*2*pi/5-pi*.5
            m.line(cx,cy,cx+6*cos(a),cy+5*sin(a),z+4.5,2.3,Y)

def workshop(m,set):
    i=set-11
    info=[(106,36.5,150,26),(135,115,190,24),(90,115,165,26),(137,150,174,22.5)][i]
    badge(m,*info,'info',z=(26,39,38,35)[i])
    exit_sign(m,set,*[(108,129,101,53,46),(137,602,169,36,39),(92,579,152,47,41),(139,4,150,49,42)][i])
    first=(74,73,73,75)[i]
    centers=[[(557.5+25.5*(j%3)-2*(j//3),55+52*(j//3)) for j in range(6)],
             [(572.5+19*(j%3),96+18*(j//3)) for j in range(6)],
             [(593,50),(540,60),(558,90),(568,34),(567,65),(591,81)],
             [(590,80),(570,98),(571,80),(588,98),(568,116),(587,116)]][i]
    for j,((x,y),c) in enumerate(zip(centers,[Y,R,'006ada','128e51','9ba3ad','171c23'])):
        m.key=first+j*3
        m.anchors[m.key]=(x,y,11 if i==0 else 9.5,17 if i==0 else 9)
        if i==0:
            # Wrap the fixed bottle at the shelf depth when paint is enabled.
            m.post(x,y-5.9,y+15.9,30,10.3,c)
        else:
            z=(0,37,20,41)[i]
            button(m,x,y,z,10 if i==2 else 8.9,c,'4c5054',7 if i==2 else 8.7)
    m.key=0

def finish(m,set):
    # Existing posts, bezels and the glass controls retain their original pivots.
    groups={
            2:[(9,100,246,16,'left'),(11,522,243,15,'right'),(13,159,250,17,'info')],
            3:[(49,29,311,11,'left'),(51,599.5,307,10.7,'right'),(53,323.5,349.5,22,'info')],
            4:[(303,30,247,26,'left'),(305,609,247,26,'right')],
            5:[(327,44,218,33,'left'),(329,599,218,32,'right')],
            6:[(299,109,34,25,'left'),(301,535,34,25,'right')],
            7:[(331,46,132,35,'left'),(333,564,136,24,'right')],
            8:[(281,231.5,426,23,'info'),(283,321.5,426,23,'2'),(285,411.5,426,23,'3')],
            9:[(5,37,138,31,'left'),(7,605,138,31,'right')],
            10:[(6,40,175,26,'left'),(8,607,175,26,'right'),(10,317,122,14.7,'info')],
            16:[(12,25,308,19,'left'),(14,614,295,18,'right')],
            }
    m.key=0
    # Front of each molded switch in the coordinate system of its bracket.
    seats={2:[101,83,48],3:[146,139,142],4:[194,194],
           5:[194,194],6:[194,194],7:[194,194],8:[73,73,73],
           9:[157,158],10:[170,174,104],
           16:[264,264]}
    for j,a in enumerate(groups.get(set,[])):badge(m,*a,z=seats[set][j])
    if set in range(11,15):workshop(m,set)
    if set==3:
        from mapKit import PINS,destination
        for pin in PINS:destination(m,*pin)
    m.key=0
