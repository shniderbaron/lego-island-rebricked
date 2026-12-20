"""Infomain map. Plate centers exclude the transparent presenter gutters."""
from math import sin,cos,pi

PINS=((60,409.5,205),(62,327,241.5),(64,324,156.5),(66,312.5,207),
      (68,372.5,184),(72,413.5,154),(74,419.5,247))
W='fffcf5'
R='ce111d'
B='0753ca'
INK='182334'
GREEN='058640'
Y='ffca16'


def destination(m,key,x,y):
    m.key=key
    # Flat, gold-trimmed porcelain tile set into a darker base. No original
    # map texture on the key itself, even while pressed or highlighted.
    for w,h,z,depth,col in ((11.45,13.35,18,3,'495569'),(11.28,13.24,20,2.2,'c7d4dd'),
                            (10.85,12.77,21,1.2,'d99d28'),(9.93,11.87,21.55,.73,W)):
        m.block(x-w,y-h,x+w,y+h,z,col,depth,.62)

    def poly(points,col,d=0):
        m.poly([(x+a,y+b,22+.18*d) for a,b in points],col)
    def oval(a,b,rx,ry,col,d=0):
        m.disc(x+a,y+b,22+.18*d,rx,ry,col)
    def line(a,b,u,v,width,col,d=0):
        m.line(x+a,y+b,x+u,y+v,22+.18*d,width,col)
    def box(l,t,r,b,col,d=0):
        poly([(l,t),(r,t),(r,b),(l,b)],col,d)

    if key==60:
        oval(0,0,9,8.4,R)
        oval(0,-4.3,2.1,2,W,1)
        box(-2.9,-1,1.8,.5,W,1)
        box(-1.4,-.4,1.8,4.8,W,2)
        box(-2.8,4.2,2.9,6,W,3)
    elif key==62:
        # Lifebuoy on a navy blue round-bottomed tile.
        box(-8.5,-9,8.5,1,B)
        oval(0,.9,8.5,8.5,B,1)
        oval(0,0,7.65,7.65,INK,2)
        for i in range(48):
            poly([(r*cos(j*pi/24),r*sin(j*pi/24)) for j,r in
                  ((i,7),(i+1,7),(i+1,3.85),(i,3.85))],W if (i+6)%24<12 else R,3)
        oval(0,0,3.05,3.05,B,4)
    elif key==64:
        for j in range(4):
            for i in range(j%2,8,2):
                u=-8.8+2.2*i
                v=-.9+2.2*j
                box(u,v,u+2.2,v+2.2,INK)
        for depth,col,w in ((1,INK,.87),(2,R,0)):
            poly([(4.1+w,-8-w),(.55+w,7+w),(-3.1-w,7+w),(-.42-w,-4.5+w)],col,depth)
            poly([(4.1+w,-8-w),(-.42-w,-4.5+w),(-2.43-w,-4.5+w),(-1.75-w,-8-w)],col,depth)
    elif key==66:
        oval(0,0,9.4,8.4,Y)
        for j in range(8):
            a=j*pi/4+.049
            b=(j+1)*pi/4-.049
            poly([(0,0)]+[(8.48*cos(t),7.57*sin(t)) for t in (a,.5*(a+b),b)],R,1)
            t=(a+b)*.5
            oval(5.85*cos(t),5.13*sin(t),.77,.72,'98201d',2)
            oval(3.6*cos(t+.1),3.21*sin(t+.1),.51,.47,GREEN,2)
    elif key==68:
        # Octan lobes and five letters, cut as part of the printed face.
        for j in range(32):
            def point(k,s):
                t=pi*(k/32-.5)
                v=sin(t)
                u=7.86*cos(t)*(s if abs(s)==1 else .48*sin(2*t))+.35*s
                return u-.85*v,-2.85+6*v-.155*u
            for s,col in ((-1,GREEN),(1,R)):
                poly([point(j,s),point(j+1,s),point(j+1,.5*s),point(j,.5*s)],col)
        for i,rows in enumerate(('75557','74447','72222','75755','56555')):
            for j,v in enumerate(rows):
                for k in range(3):
                    if int(v)&(4>>k):
                        u=-8.25+i*3.49+k*.88
                        b=5.05+j*.78
                        box(u,b,u+.88,b+.78,R if i<2 else GREEN)
    elif key==72:
        for j in range(3):
            a=pi/6+j*pi/3
            dx,dy=8.52*cos(a),8.52*sin(a)
            line(-dx,-dy,dx,dy,4.85,B,j)
        line(0,-6,0,6,1.12,W,3)
        oval(0,-6,1.1,1.1,W,4)
        points=[(-1.65,-4),(1.55,-2.8),(-1.55,-.3),(1.15,2.3),(-.7,4)]
        for p,q in zip(points,points[1:]):
            line(*p,*q,.8,W,4)
    elif key==74:
        outline=[(-8,-6),(0,-8),(8,-6),(7.5,2),(5.5,5),(0,9),(-5.5,5),(-7.5,2)]
        for j,(s,col) in enumerate(((1,INK),(.89,'ced7dc'),(.77,W))):
            poly([(u*s,v*s) for u,v in outline],col,j)
        box(-6.75,-3.7,6.75,2.5,INK,3)
        for j in range(5):
            tip=j*2*pi/5-pi/2
            poly([(0,0)]+[(r*cos(a),r*sin(a)) for r,a in
                 ((2.5,tip-pi/5),(5.8,tip),(2.5,tip+pi/5))],Y,4)
    m.key=0
