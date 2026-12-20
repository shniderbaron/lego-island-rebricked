"""Registration book in front of the Info Center control desk."""
from math import cos,sin,pi,sqrt

# Stroke paths on an 8 x 10 grid. A colon represents the tenth row.
_PATHS=(
    '0:407: 1767','0:00608183654505 4586896:0:','817060201001091:7:89',
    '000:5:798783715000','80000:8: 0575','80000: 0575','8170200218182:7:898555',
    '000: 808: 0585','2060 404: 2:6:','208087795:2:0907','000: 80068:','000:8:',
    '0:0046808:','0:008:80','2060818288796:2:19080020','0:006081846606',
    '2060818288796:2:19080020 568:','0:006081846606 468:',
    '8170602010020325456587896:2:09','0080 404:','0008192:6:798880','004:80',
    '002:446:80','008: 800:','004580 454:','00800:8:'
)


def lettering(m,word,x,y,w,h,z,color):
    """Raised round-section lettering shared by the keys and record sleeves."""
    from buildKit import axle
    pitch=w/len(word)
    radius=min(h*.093,pitch*.082)
    for j,ch in enumerate(word):
        if ch=='.':
            m.disc(x+(j+.48)*pitch,y+h-radius,z+radius,radius*1.3,radius*1.3,color)
        if not 'A'<=ch<='Z':continue
        for path in _PATHS[ord(ch)-65].split():
            pts=[(x+(j+.14+int(a)*.09)*pitch,y+(ord(b)-48)*h*.1) for a,b in zip(path[::2],path[1::2])]
            for a,b in zip(pts,pts[1:]):
                axle(m,*a,*b,z,radius,color,5)


def letter(m,x,y,z,i):
    lettering(m,chr(65+i),x+4.25,y+7.2,15.2,11.4,z,'151f2a')


def portrait(m,x,y,w,h,z,i):
    """Five half-round relief busts on the portrait controls, in disc order."""
    if i>=76:i=(i-76)//2
    black,red,white,yellow='131a27','d71620','fffdf6','ffcb08'
    cx=x+w*.5
    m.block(x,y,x+w,y+h,z,'86cde2',.9,.4)
    # Shoulder slopes, printed collars and the neck fit behind the head.
    coat=(red,black,red,'162138','162138')[i]
    def p(path,t,c):m.poly([(cx+u,y+v,z+t) for u,v in path],c)
    p([(-17,45),(-15,36),(-10,33),(10,33),(15,36),(17,45)],3,coat)
    m.post(cx,y+29,y+35,z+3,4.4,yellow)
    if i==0:
        p([(-8,33),(0,37),(8,33),(11,45),(-11,45)],5,white)
    elif i==2:
        for v in (38,42):m.block(cx-10,y+v,cx+10,y+v+1.6,z+5,white,1,.21)
    else:
        p([(-7,33),(7,33),(0,45)],4.8,white)
        if i==1:
            for side in (-1,1):p([(0,36),(5*side,34),(5*side,39)],6,'891326')
        else:
            p([(-2,35),(2,35),(1,38),(0,43),(-1,38)],6,black)
            m.disc(cx+9,y+39,z+5,2.1,2.3,'ffd351')
    m.post(cx,y+12,y+32,z+2,9.9,yellow)
    # Conform the face print to the molded barrel across its full width.
    def point(u,v,d=0):
        t=sqrt(max(.1,9.9**2-u*u))
        f=1/(1-t/680)
        return 320+(cx+u-320)*f,196+(y+v-196)*f,z+2+680*(f-1)+.38+d
    def oval(u,v,a,b,c,d=0):
        rim=[point(u+a*cos(j*pi/8),v+b*sin(j*pi/8),d) for j in range(16)]
        for j in range(16):m.poly([point(u,v,d),rim[j-1],rim[j]],c)
    def line(a,b,u,v,r,c):
        for j in range(4):
            def ab(k,s):return point(a+(u-a)*k/4,b+(v-b)*k/4+r*s,.24)
            m.poly([ab(j,-1),ab(j+1,-1),ab(j+1,1),ab(j,1)],c)
    for side in (-1,1):
        u=3.62*side+.65
        oval(u,21,1.15,1.47,black)
        oval(u-.22,20.6,.28,.36,white,.27)
        line(u-1.95,18.6+.5*side,u+1.95,18.6-.5*side,.52,black)
        if i in (0,4):line(u,20.9,u+side*2,19.94,.39,black)
        if i==1:oval(.7+side*2.57,25,2.95,1.2,'553026')
        if i==2:
            for a,b in ((.1,0),(1.9,-.4),(1,.98)):oval(u+a*side,24.1+b,.44,.41,'943913')
    lip='b41120' if i in (0,4) else black
    for j in range(6):
        u=-4+1.5*j
        line(u,27.8-.087*(u-.5)**2,u+1.5,27.8-.087*(u+1)**2,.79,lip)
    if i in (0,1):
        m.post(cx,y+9,y+16,z+4,10.7,white,12.7)
        for u,v,r in [(-8,8.3,6.2),(8,8.3,6.2),(0,6.7,8)]:
            from buildKit import boss
            boss(m,cx+u,y+v,z+15.3-abs(u)*.25,r,5.48,white)
        m.post(cx,y+12.8,y+16,z+4,10.91,white)
    else:
        cap='8e959f' if i==2 else black
        m.post(cx,y+4,y+14,z+3,11.2,cap,13.82)
        m.post(cx,y+2.5,y+6,z+3,13.82,cap,10.7)
        from buildKit import boss
        boss(m,cx-(3.5 if i==2 else 0),y+14.8,z+18,14,2.42,'636d80' if i==2 else '080e1b')
        boss(m,cx,y+8.2,z+16.5,2.4,2.6,red if i==2 else yellow)


def register(m):
    import infoKit,scoreKit
    from buildKit import axle,panel
    from panelKit import badge,button
    infoKit.build(m,background=True)
    # The lobby behind the open book is scenery. It must not be wired
    # to the identically numbered user-name buttons in this area.
    for (c,k),v in list(m.batch.items()):
        if k>15:m.batch[(c,k%16)].extend(m.batch.pop((c,k)))
    m.key=0
    B=m.block
    B(102,83,573,431,303,'073579',28,3)
    B(107,85,568,427,305,'125bcb',16,2)
    B(300,90,378,437,306,'795333',19,1.4)
    for a,b in [(121,336),(338,552)]:
        for i in range(5):
            B(a+i*1.7,85,b-i*1.7,419,312+i*4,'f0e8cd' if i%2==0 else 'd6c69c',5,.7)
        B(a+9,85,b-9,418,334,'fff9e5' if a<300 else 'f4fff9',7,1.1)
    B(332,85,342,418,336,'ece6cc',4,.8)
    B(336,86,338,417,337,'948d78',2,.4)
    scoreKit.binding(m)
    scoreKit.page(m,342)
    for i in range(28):
        x=(155,181,208,234)[i%4]; y=113+round(28.8*(i//4))
        m.key=i+400
        B(x,y+1,x+23.5,y+27,342,'b46509',5,1.1)
        B(x+.6,y+.4,x+23,y+25.3,345,'ffc300',3,.95)
        if i<26:
            letter(m,x,y,345.22,i)
        elif i==26:
            panel(m,[(x+4,y+13,346),(x+19,y+4,346),(x+19,y+22,346)],'242630')
        else:
            badge(m,427,x+12,y+13,10,'info',10,349)
    for j in range(10):
        m.key=69+j*3
        x=509;y=122+j*27
        B(x,y,x+24,y+26.6,353,'b06305',7,1)
        B(x+.6,y+.6,x+23.5,y+24.8,357,'ffcf15',4,1)
        for a,b in [((5,13),(10,19)),((10,19),(19,6))]:
            axle(m,x+a[0],y+a[1],x+b[0],y+b[1],358,1.75,'172237')
    m.key=0
