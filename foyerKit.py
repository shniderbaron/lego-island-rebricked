"""Two views of the circular Information Center foyer in the fixed 640x480 lens."""
from math import pi, cos, sin, log1p, exp, sqrt

WHITE, CHALK, LIGHT = 'fafaf3', 'd8e4ef', 'b2c8e2'
INK, DARK, STEEL = '111827', '273444', '51637c'
BLUE, COBALT, NAVY = '064cd1', '092b99', '071d5c'
RED, WINE, SCARLET = 'da161d', '86131d', 'f52318'
GOLD, YELLOW, AMBER = 'ffb511', 'ffda19', 'db7906'
SKY, GLASS, CYAN = '4ba9df', '287cbd', 'bbecff'


def island_map(m,l,t,r,b,z):
    """Inset survey in the original INFOMAIN grid, with raised contour plates."""
    sx,sy=(r-l)/273,(b-t)/151
    def point(u,v,h):return l+(u-184)*sx,t+(v-133)*sy,z+h
    def plate(outline,h,col):
        # Triangulate the concave headlands between horizontal station lines.
        edges=list(zip(outline,outline[1:]+outline[:1]))
        levels=sorted({p[1] for p in outline})
        for y,v in zip(levels,levels[1:]):
            intervals=[]
            for (x1,y1),(x2,y2) in edges:
                if min(y1,y2)<(y+v)*.5<max(y1,y2):
                    k=(x2-x1)/(y2-y1)
                    intervals.append((x1+(y-y1)*k,x1+(v-y1)*k))
            intervals.sort(key=lambda q:q[0]+q[1])
            for (a,c),(u,w) in zip(intervals[::2],intervals[1::2]):
                m.poly([point(a,y,h),point(u,y,h),point(w,v,h),point(c,v,h)],col)
        for a,d in edges:
            m.poly([point(*a,0),point(*d,0),point(*d,h),point(*a,h)],'374d34')
    m.block(l,t,r,b,z,'eee9da',1.2,.26)
    # Surveyed from the original Info Center panel. Chart the harbour fingers,
    # lagoon, east quays and narrow promenade separately rather than a hull.
    coast=[(200,170),(208,167),(208,157),(222,149),(228,138),(275,138),
        (284,142),(294,150),(388,150),(398,147),(437,148),(439,151),(439,168),
        (427,170),(422,174),(424,183),(435,186),(437,192),(436,204),(423,206),
        (417,219),(425,221),(437,219),(442,223),(441,233),(410,235),(409,247),
        (417,260),(409,270),(401,276),(397,276),(387,265),(380,254),(366,247),
        (349,244),(300,244),(293,245),(267,245),(262,247),(264,254),(272,257),
        (301,257),(308,259),(309,264),(306,269),(292,269),(288,264),(268,263),
        (259,259),(256,252),(237,253),(230,250),(226,242),(211,236),(204,231),
        (204,219),(207,199),(208,195),(208,184),(200,181)]
    def soften(path,rad=3.):
        out=[]
        for i,p in enumerate(path):
            a,b=path[i-1],path[(i+1)%len(path)]
            def toward(v):
                f=min(.47,rad/max(.001,((v[0]-p[0])**2+(v[1]-p[1])**2)**.5))
                return (p[0]+(v[0]-p[0])*f,p[1]+(v[1]-p[1])*f)
            a,b=toward(a),toward(b)
            for u in (0,.33,.67,1):out.append(tuple((1-u)**2*a[k]+2*u*(1-u)*p[k]+u*u*b[k] for k in (0,1)))
        return out
    plate(soften([(x+.9,y+1.8) for x,y in coast]),.13,'b3b0a1')
    plate(soften(coast),.32,'142d22')
    plate(soften([(320+.989*(x-320),205+.979*(y-205)) for x,y in coast]),.57,'264624')
    plate(soften([(202,171),(210,167),(211,158),(226,149),(231,140),(274,140),(294,153),
        (299,171),(272,190),(302,233),(283,240),(257,242),(257,250),(233,251),
        (224,240),(207,231),(207,220),(211,192),(211,183),(202,181)]),.77,'075130')
    plate(soften([(257,141),(271,140),(291,151),(394,151),(400,149),(434,150),(436,167),
        (415,169),(420,184),(433,189),(433,201),(414,205),(411,220),(394,223),
        (391,254),(369,239),(363,232),(338,231),(333,237),(304,236),(289,240),
        (289,231),(301,220),(262,202),(274,186),(276,162)]),.81,'297531')
    for x,y,u,v in ((279,155,292,172),(295,156,318,172),(317,175,345,199),
                      (301,204,325,222),(351,159,391,195),(346,203,373,222),(376,174,403,191)):
        plate(soften([(x,y),(u,y),(u,v),(x,v)],2.1),.89,'388439')
    # A constant-width strip with true corner radii and a recessed dark shoulder.
    def route(path,w,h,col,radius=3):
        rounded=[path[0]]
        for a,p,b in zip(path,path[1:],path[2:]):
            def toward(q):
                k=min(.47,radius/max(.01,((p[0]-q[0])**2+(p[1]-q[1])**2)**.5))
                return tuple(p[i]+k*(q[i]-p[i]) for i in (0,1))
            a,b=toward(a),toward(b)
            for t0 in (0,.25,.5,.75,1):
                rounded.append(tuple((1-t0)**2*a[k]+2*t0*(1-t0)*p[k]+t0*t0*b[k] for k in (0,1)))
        rounded.append(path[-1])
        prev=None
        for j,p in enumerate(rounded):
            u,v=rounded[max(0,j-1)],rounded[min(len(rounded)-1,j+1)]
            dx,dy=v[0]-u[0],v[1]-u[1]
            mag=.5*w/max(.0001,(dx*dx+dy*dy)**.5)
            pair=[point(p[0]+dy*sgn*mag,p[1]-dx*sgn*mag,h) for sgn in (-1,1)]
            if prev:m.poly([prev[0],prev[1],pair[1],pair[0]],col)
            prev=pair
        for p in (path[0],path[-1]):m.disc(*point(*p,h+.02),w*sx*.5,w*sy*.5,col)
    woodland=[[(240,168),(240,158),(246,153),(253,155),(257,161),(252,167),(263,173)],
       [(210,177),(231,178),(240,180),(241,195),(235,199),(224,199),(221,205),(210,205)],
       [(209,180),(208,221),(218,231),(227,235),(262,235),(264,229),(251,217),(242,212),(241,200)],
       [(208,219),(231,219),(239,227),(250,227),(253,217),(276,217),(292,231)],
       [(214,180),(215,162),(224,151),(231,149),(257,150),(257,140)]]
    for path in woodland:route(path,2.4,1.04,'162e21')
    # Named pins remain centered over the original roads, including both hairpins.
    roads=[[(262,155),(433,155),(434,165)],[(260,162),(274,162),(274,188),(261,192),
        (261,201),(347,201)],[(275,180),(294,180),(294,154)],[(291,176),(326,176),(330,180),
        (327,190),(303,190),(303,201)],[(258,238),(292,238),(299,230),(366,230),
        (375,220),(394,220),(394,255),(403,267)],[(347,155),(347,229)],[(327,201),(327,229)],
        [(292,228),(295,217),(303,217),(303,201)],[(347,198),(399,198),(408,190),(431,190),(433,201)],
        [(358,156),(358,194)],[(403,156),(411,179),(411,187)],[(378,218),(389,199)],
        [(397,222),(437,227)],[(410,192),(410,220)],[(421,155),(421,165),(434,165)]]
    for path in roads:route(path,6.85,1.11,'465d50')
    for path in roads:route(path,5.15,1.24,'babdb6')
    for x,y,c in [(228,191,'2379a6'),(251,219,'a32c1d'),(345,252,'d42725'),(281,231,'f2ca1c'),
                   (338,200,'2379a6'),(415,191,'e8ae17'),(432,160,'b12a25')]:
        m.disc(*point(x,y,1.53),2.35*sx,2.35*sy,INK)
        m.disc(*point(x,y,1.61),1.7*sx,1.7*sy,c)
    for j in range(8):
        def compass(a,d):return point(214+d*cos(a),261+d*sin(a),1.72)
        a=j*pi/4
        m.poly([compass(0,0),compass(a-.44,4.8),compass(a,13 if j%2==0 else 8),
                compass(a+.44,4.8)],'adb3b6' if j%2 else '868f98')
    m.disc(*point(214,261,1.9),2*sx,2*sy,WHITE)


def _pane(m, corners, z, color, mat=0):
    m.poly([(x,y,z) for x,y in corners],color,mat)


def _floor(m, entrance):
    # All inlays use the same perspective plane as the tile grid. The small
    # depth bias separates the bound edges of the printed Information emblem.
    back = 296 if entrance else 278
    crown = 115 if entrance else 60
    def level(y):
        return 680*log1p((y-back)*(exp(267/680)-1)/(480-back))
    panels=[(-224,crown,864,back)]
    if entrance:
        panels=[(-224,crown,214,back),(214,crown,427,141),(427,crown,864,back)]
    for l,t,r,b in panels:_pane(m,[(l,t),(r,t),(r,b),(l,b)],0,CHALK,4)
    m.poly([(-224,0,178),(864,0,178),(864,crown,0),(-224,crown,0)],LIGHT,5)
    m.poly([(-224,back,0),(864,back,0),(864,480,267),(-224,480,267)],STEEL,3)
    for y,h,c in ((back-11,8,COBALT),(back-3,6,NAVY)):
        m.block(-224,y,864,y+h,7,c,6)
    # Cornice striped in the same order as the information hall. Its
    # brick joints alternate so the colored plates lock into one another.
    m.block(-224,crown-4,864,crown+1,6,STEEL,5)
    for side in (-1,1):
        a=320+side*(157 if entrance else 113)
        for row,(t,b,z,c) in enumerate(((-7,0,20,BLUE),(0,5,14,GOLD),(5,10,14,RED))):
            edges=[0]+list(range(38 if row%2 else 76,430,76))+[430]
            for u,v in zip(edges,edges[1:]):
                m.block(a+u*side,crown+t,a+v*side,crown+b,z,c,z-1,.46)
        for j in range(22):
            x=a+side*(9.5+j*19)
            if min(abs(x-u) for u in (-172,-2,642,812))>16:
                m.post(x,crown-10.4,crown-7,12,5.7,BLUE)
        # Base plates return in front of the wall but stop behind the rail.
        for j in range(6):
            u=a+side*72*j
            m.block(u,back-18,u+side*72,back-11,22,BLUE,20,.73)
            for i in range(4):
                x=u+side*(9+18*i)
                if min(abs(x-v) for v in (-172,-2,642,812))>15:
                    m.post(x,back-21.24,back-18,13,5.4,BLUE)
    # Leave a smooth central path to the opening, with studded baseplates
    # either side. Each post is anchored to the same physical floor.
    for row in range(7):
        d=680-row*29-14.5
        z=680*log1p(680/d-1)
        sy=back+(480-back)*(680/d-1)/(exp(267/680)-1)
        for j in range(-16,16):
            sx=320+(j+.5)*29*680/d
            if abs(sx-320)<165 or abs(sx-320)>458:continue
            if sy>=(383 if not entrance else 404)+(sx-320)**2*.00068:continue
            m.post(sx,sy-5.2*680/d,sy+2.4*680/d,z,8.5*680/d,STEEL)
    # The underside of the ceiling is built in courses of paired plates.
    # Keep the area under the light housings unobstructed.
    for row in range(4):
        d=680-row*38-19
        z=680*log1p(680/d-1)
        sy=crown*(1-(680/d-1)/(exp(178/680)-1))
        for j in range(-12,12):
            sx=320+(j+.5)*38*680/d
            if min(abs(sx-x) for x in ((121,527) if entrance else (80,563)))<72:continue
            if abs(sx-320)<(165 if entrance else 118) and row==0:continue
            if abs(sx-320)>450:continue
            # Hollow underside of a two-stud plate. The bore shares its
            # axis with the outside wall and seats against the ceiling.
            r=10.1
            bottom=sy+5.45*680/d
            old=None
            for radius,h,c in [(r,sy-4,'a8b5c1'),(r,bottom-.5,'a8b5c1'),
                               (r-.46,bottom,'c3ccd3'),(r*.77,bottom,'c3ccd3'),
                               (r*.73,bottom-.44,'717e91'),(r*.73,sy-2,'596573')]:
                pts=[]
                for i in range(24):
                    a=i*pi/12; k=1-radius*sin(a)/d
                    pts.append((320+(sx-320+radius*cos(a)*680/d)/k,
                                196+(h-196)/k,z-680*log1p(k-1)))
                if old is not None:
                    for i in range(24):
                        v=[old[i-1],old[i],pts[i],pts[i-1]]
                        if radius==r or h==sy-2:
                            sign=1 if radius==r else -1
                            normals=[(sign*cos(j*pi/12),0,-sign*sin(j*pi/12))
                                     for j in (i-1,i,i,i-1)]
                            m.poly(v,c,0,normals)
                        else:m.poly(v,c)
                old=pts
    # Only the leading arc of the large white floor seal is visible.
    def inlay(points,z,c):
        m.poly([(x,y,level(y)+z) for x,y in points],c)
    y0 = 407 if entrance else 386
    for margin,d,c in ((0,1,WHITE),(12,2,DARK),(24,3,WHITE)):
        def edge(i):
            a = i*pi/160
            return (320+(336-margin*1.4)*sin(a), y0+margin+182*(1-cos(a)))
        for i in range(-56,56):
            a,b = edge(i),edge(i+1)
            if min(a[1],b[1]) < 480:
                inlay([a,b,(b[0],482),(a[0],482)],d,c)
    if entrance:
        inlay([(234,446),(403,446),(413,471),(226,471)],4,RED)
        inlay([(271,471),(413,471),(417,482),(276,482)],4,RED)
    return level


def _window(m,corners):
    from windowKit import window
    x=corners[0][0]
    scene=0 if x<0 else 1 if x<320 else 2 if x<640 else 3
    window(m,[(x,y,31) for x,y in corners],scene)


def _lamp(m,x,y,scale):
    # A smoothly shaded trans-blue cone, white diffuser and red retaining
    # plate. Split the normals at mould edges, never round the rim into the cone.
    count=64
    angles=[2*pi*j/count for j in range(count)]
    def ring(r,h,z):
        return [(x+scale*r*cos(t),y+scale*(h+.128*r*sin(t)),z+r*sin(t)) for t in angles]
    profile=[(51,-27),(51,-23),(47,-22),(46,-15),(16,7),(16,11)]
    rings=[ring(r,h,146) for r,h in profile]
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        dr=profile[i+1][0]-profile[i][0]
        dy=profile[i+1][1]-profile[i][1]
        normals=[(cos(t),dr/dy,-sin(t)) for t in angles]
        for j in range(count):
            c=(WINE,RED,COBALT,GLASS,BLUE)[i]
            m.poly([a[j-1],a[j],b[j],b[j-1]],c,0,[normals[j-1],normals[j],normals[j],normals[j-1]])
    m.poly(rings[0],RED)
    m.poly(rings[-1],CYAN,1)
    m.disc(x,y+11*scale,164,12*scale,1.6*scale,WHITE,1)


def _rail(m,entrance,right,level):
    from railKit import fence
    end=176 if entrance else 192
    def coord(x):return 640-x if right else x
    def section(x):
        q=((end-x)/end)**2
        top=(280 if entrance else 255)+(18 if entrance else 25)*q
        foot=(356 if entrance else 331)+(40 if entrance else 46)*q
        return top,foot+13,level(foot+13)
    def path(t):
        x=end-(end+224)*t
        return coord(x),*section(x)[:2]
    fence(m,path,level,RED,True)

    # The rail provides a single mounting stem. Only the moving cap has
    # a rim and arrow, at the exact center of the original hit rectangle.
    stem=(607 if right else 40) if entrance else (605 if right else 37)
    cy=175 if entrance else 138
    radius=26 if entrance else 31
    top,_,z=section(coord(stem))
    m.post(stem,cy,top-8,z,9.5,WHITE,rt=7)
    m.block(stem-7,cy-7,stem+7,cy+7,round(z+17)-.31*radius,STEEL,10,1)
    m.post(stem,top-19,top+2,z,21,GOLD,rt=22)
    m.post(stem,top-24,top-19,z,22,YELLOW)
    m.post(stem,top-26,top-24,z,13,AMBER)
    m.post(stem,top-32,top-26,z,13,GOLD)


def _threshold(m,level,entrance):
    # Smooth yellow curved tiles surrounding a turntable, with individual
    # extruded front faces. All follow the same ground plane as the floor.
    x,y,rx,ry=(324,300,133,33) if entrance else (321,282,99,35)
    def pt(t,r,h):
        sx,sy=x+r*rx*cos(t),y+r*ry*sin(t)
        return sx,sy-h,level(max(y-3,sy))+9
    for j in range(64):
        a,b=j*pi/32,(j+1)*pi/32
        m.poly([pt(a,1,0),pt(b,1,0),pt(b,1,4),pt(a,1,4)],INK)
        m.poly([pt(a,0,4),pt(a,1,4),pt(b,1,4)],INK,6)
    for j in range(11):
        a=(j+.5)*pi/11
        u,v,z=pt(a,.776,6)
        m.post(u,v-4.7,v+2,z,7.5,YELLOW)
    for j in range(8):
        a=j*pi/8+.005
        for k in range(5):
            u=a+(pi/8-.01)*k/5
            v=a+(pi/8-.01)*(k+1)/5
            m.poly([pt(u,.58,6),pt(v,.58,6),pt(v,.94,6),pt(u,.94,6)],YELLOW)
            m.poly([pt(u,.94,4),pt(v,.94,4),pt(v,.94,6),pt(u,.94,6)],AMBER)


def _room(m,entrance):
    level=_floor(m,entrance)
    for side in (False,True):
        if entrance:
            corners=[(60,142),(157,142),(163,256),(66,256)]
            if side: corners=[(490,142),(588,142),(581,256),(485,256)]
            _lamp(m,527 if side else 121,82,1.29)
        else:
            corners=[(72,92),(191,92),(199,228),(83,231)]
            if side: corners=[(451,93),(568,93),(556,231),(443,228)]
            _lamp(m,563 if side else 80,63,1.)
        _window(m,corners)
        # Continue the curved curtain wall with a second glazed bay on
        # either side of the wayfinding arrows and a white round pillar.
        def xx(t):return 640-t if side else t
        y=142 if entrance else 92
        foot=256 if entrance else 231
        extra=[(xx(-140),y-4),(xx(-21),y),(xx(-9),foot),(xx(-125),foot+4)]
        _window(m,extra[::-1][2:]+extra[::-1][:2] if side else extra)
        cap=110 if entrance else 55
        bottom=304 if entrance else 286
        for x in (-172,-2):
            u=xx(x)
            # Round 2x2 brick stacks. Only the horizontal parting lines
            # remain visible, with clean normals on the curved sides.
            dy=(bottom-cap-38)/5
            for i in range(5):
                m.post(u,cap+18+dy*i,cap+18+dy*(i+1),41,13.7,WHITE)
            for a,b,r,c in [(cap-5,cap,17.5,COBALT),(cap,cap+9,16,BLUE),
                            (cap+9,cap+18,15,GOLD),(bottom-20,bottom-10,15,BLUE),
                            (bottom-10,bottom,16,COBALT)]:
                m.post(u,a,b,41,r,c)
        _rail(m,entrance,side,level)
    _threshold(m,level,entrance)


def _portico(m,entrance):
    x,y,r=(322,110,159) if entrance else (321,57,110)
    base=300 if entrance else 282
    for side in (-1,1):
        edge=x+side*(119 if entrance else 87)
        color=BLUE if entrance else RED
        m.block(edge-17,y,edge+17,base,24,NAVY,21)
        for j in range(8):
            step=(base-y)/8
            y0=y+j*step
            m.block(edge-17,y0,edge+17,y0+step-.55,32,color,12,r=1)
            # Blue, side-facing exposed studs on the two stacks.
            sx=edge+side*18
            m.block(sx-3,y0+4,sx+3,y0+step-4,17,COBALT,11)
        # Tie the jamb into a wide foot, a narrow return, and a separate
        # bearing plate under the canopy. Studs face sideways into the wall.
        for j in range(8):
            top=y+j*step
            m.block(edge+side*13,top,edge+side*18,top+step,34,COBALT,15,.68)
        m.block(edge-20,base-10,edge+20,base,40,COBALT,31,.93)
        m.block(edge-19,base-15,edge+19,base-10,38,color,29,.6)
        m.block(edge-20,y+31,edge+20,y+41,38,COBALT,30,.86)
        m.block(edge-19,y+41,edge+19,y+46,36,BLUE,28,.65)
    for dy,rx,ry,z,c in [(0,r,11,52,INK),(2,r-11,8,53,GOLD)]:
        m.disc(x,y+dy,z,rx,ry,c)

    # Complete the curved top with a strip of yellow arc plates.
    span=138 if entrance else 98
    for j in range(48):
        def cornice(i,offset):
            a=max(.0,min(pi,i*pi/48))
            h=sin(a)
            return (x+(span+2)*cos(a),y-2*h+offset,44+54*h)
        m.poly([cornice(j,-10),cornice(j+1,-10),cornice(j+1,0),cornice(j,0)],GOLD)
    for j in range(15):
        t=(j+.5)*pi/15
        m.post(x+(span-4)*cos(t),y-13.6-2*sin(t),y-8.5-2*sin(t),44+48*sin(t),5.4,YELLOW)

    # Short curved canopy built from wedge sections below the cap.
    def arc(t):
        h=sin(t)
        xx=x+span*cos(t)
        z=41+h*52
        return [(xx,y-2*h,z),(xx,y-2*h+2,z+1),(xx,y+33+6*h,z+1),(xx,y+35+6*h,z-1)]
    for j in range(40):
        a,b=arc(pi*j/40),arc(pi*(j+1)/40)
        def normal(t):
            v,w=cos(t)*52,-sin(t)*span
            h=sqrt(v*v+w*w)
            return (v/h,0,w/h)
        na,nb=normal(pi*j/40),normal(pi*(j+1)/40)
        for k,c in enumerate(('377ce1',BLUE,NAVY)):
            m.poly([a[k],b[k],b[k+1],a[k+1]],c,0,[na,nb,nb,na] if k==1 else None)
    if entrance:
        m.block(310,115,324,129,99.45,NAVY,8,1)
    else:
        m.disc(x,74,98,17,17,NAVY)


def elevator(m):
    """Ground floor lift, with the control mask centered at x=288..355."""
    _room(m,False)
    m.block(239,69,403,282,9,NAVY,8)
    m.block(279,96,364,275,13,LIGHT,4,mat=4)
    m.key=9
    m.block(293,97,350,272,16,CHALK,3)
    m.key=0
    _portico(m,False)
    # Cylindrical silver door returns, facing the opening.
    for side in (-1,1):
        def edge(a):
            x=321+side*(60*cos(a))
            h=sin(a)
            return (x,92+h*5,28+h*48),(x,281+h*18,28+h*48)
        for j in range(20):
            a,b=edge(1.07*j/20)
            c,d=edge(1.07*(j+1)/20)
            m.poly([a,c,d,b],LIGHT if j<17 else STEEL)
        top,bottom=edge(1.07)
        m.post(top[0],96,296,top[2],2.4,COBALT)
    # Lit up arrow and the three-floor indicator behind the native click mask.
    m.disc(321,74,99,15.5,15.5,CYAN,1)
    _pane(m,[(310,80),(321,63),(332,80)],100,'269838')
    m.block(297,121,345,168,22,COBALT,4)
    m.block(300,125,342,164,24,SKY,2)
    m.line(302,147,316,127,24.3,2,CYAN)
    for rx,ry,z,c in ((24,21,25,COBALT),(21,17,26,YELLOW)):
        _pane(m,[(321+rx*cos(t*pi/32),122-ry*sin(t*pi/32)) for t in range(33)],z,c)
    for j in range(5):
        t=(j+.5)*pi/5
        m.line(321+15*cos(t),122-12*sin(t),321+19*cos(t),122-15*sin(t),26.4,1.4,INK)
    m.line(321,119,309,114,27,2.4,RED)
    m.disc(321,119,28,2.8,2.8,INK)
    digits=(((0,1),(2,0),(2,6)),((0,0),(4,0),(4,3),(0,3),(0,6),(4,6)),
            ((0,0),(4,0),(4,6),(0,6)))
    for j,points in enumerate(digits):
        x=305+j*16
        m.block(x-7,168,x+7,183,21,RED,3)
        m.disc(x,175.5,22,5.4,5.4,NAVY)
        for (a,b),(c,d) in zip(points,points[1:]):
            m.line(x+a-2,172.5+b,x+c-2,172.5+d,23,1.35,WHITE,1)
        if j==2: m.line(x-1,175.5,x+2,175.5,23,1.3,WHITE,1)


def entry(m):
    """Revolving door looking through the lobby onto the promenade."""
    from roomSpace import Space
    _room(m,True)
    _portico(m,True)
    world=Space(m)
    world.block(158,78,490,347,-192,SKY,12)
    world.block(158,193,490,363,-183,'1097c4',12)
    world.block(164,291,486,307,-1,'c3c7cd',190,1.5)
    for i in range(12):
        x=184+i*24
        world.block(x,266,x+24,291,-134,'169649',42,1)
        for u in (6,18):world.stud(x+u,262,-147,5,'169649')
    for j in range(5):
        world.block(179+j*58,215,237+j*58,224,-127,RED,11)
        world.post(198+j*58,218,268,-132,4,WHITE)
    for x in (231,399):
        world.post(x,145,291,-105,5,INK)
        world.post(x,153,178,-105,12,INK,7)
        world.post(x,176,202,-105,9,'ffc641',12,1)
        world.post(x,199,204,-105,11,INK)
        world.post(x,265,291,-105,10,INK,6)
    for x in (203,423):world.block(x,113,x+15,297,14,COBALT,212)
    # Three radial leaves share the center post and the same floor plane.
    m.key=12
    hub=world.at(321,0,31)
    hub.post(0,146,290,0,6.8,WINE)
    hub.post(0,143,154,0,9,RED)
    hub.post(0,282,290,0,9,RED)
    for j in range(3):
        leaf=hub.at(0,0,0,(.32+j*2/3)*pi)
        for x,y,u,v in ((6,148,87,157),(6,280,87,290),(79,157,87,280)):
            leaf.block(x,y,u,v,4.5,RED,9,1.2)
        leaf.poly([(x,y,.3) for x,y in ((6,157),(79,157),(79,280),(6,280))],'81c8e8',13)
        leaf.block(6,219,79,224,2,RED,4,.7)
        for u in (12,24,36,48,60,72):leaf.stud(u,146,0,3.6,RED)
    m.key=0
