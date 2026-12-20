"""Police foyer facing the island. All furnishings share the y=308 floor."""
from math import sin,cos,pi,log,hypot
from roomSpace import Space
from policeFixtures import _lathe,cap,course,pier
from policeNotices import board
from railKit import fence
from panelKit import badge

WHITE,PEARL,COOL='fbfcff','e8ecf6','bbd1ec'
STEEL,SLATE,DARK='a8b7cb','53627b','111a2a'
BLUE,NAVY,INK='083cc9','102478','101426'
RED,GOLD,YELLOW='d51420','efa310','ffce19'
WOOD='a44a1a'


def _crest(m,x,y,z,w,h,floor=False):
    def p(u,v,d):
        if floor:return x+u*w,y-d,z+v*h
        return x+u*w,y+v*h,z+d
    shape=[(-.5,-.39),(-.24,-.36),(0,-.48),(.24,-.36),(.5,-.39)]
    shape.extend((.5*cos(i*pi/24),.45*sin(i*pi/24)) for i in range(25))
    for j,(k,c) in enumerate(((1,WHITE),(.934,INK),(.875,WHITE))):
        ring=[p(u*k,v*k,.15*j) for u,v in shape]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            m.poly([p(0,0,.15*j),a,b],c)
    m.poly([p(u,v,.47) for u,v in ((-.429,-.3),(0,-.265),(.429,-.3),(.426,-.036),(-.426,-.036))],INK)
    star=[p(r*sin(a*pi/5),-r*cos(a*pi/5),.65)
          for a in range(10) for r in [.324 if a%2==0 else .148]]
    for a,b in zip(star,star[1:]+star[:1]):m.poly([p(0,0,.65),a,b],YELLOW)


def _bay(s,l,r,t,b,door=False):
    # Open transoms and a clear view through each bay. The screen
    # printing is carried on the narrow horizontal frosted bars.
    for x in (l,r) if door else (l,(l+r)/2,r):
        # The two outer jambs have stepped shoulders. The central
        # mullion is a single slim bar so the view behind stays clear.
        s.block(x-5,t,x+5,b,9,DARK,17,.72)
        s.block(x-4,t,x-2,b,9.3,SLATE,1,.3)
        if x==l or x==r:
            sign=-1 if x==l else 1
            a=x+5.5*sign
            for j in range(6):
                y=t+j*(b-t)/6
                s.block(a-1.7,y,a+1.7,y+(b-t)/6,11,INK,14,.39)
            s.block(x-6,t,x+6,t+8,12,INK,20,.65)
            s.block(x-6,b-13,x+6,b,12,INK,20,.65)
    n=6 if door else 16
    cap(s,l-7,t-6.4,14,(r-l+14)/n,n,INK)
    pitch=(r-l-10)/(n-1)
    cap(s,l+5,b-9,14,pitch,n-1,INK,() if door else range(4,n-4))
    s.block(l+5,b-3,r-5,b,13,INK,16,.57)
    for y in ((t+4,b-4) if door else (t+4,156,222,b-4)):
        s.block(l-5,y-5,r+5,y+5,8.5,INK,15,1)
    for a,u in ([(l,r)] if door else [(l,(l+r)/2),((l+r)/2,r)]):
        for j in range(4):
            y=(204 if door else 241)+j*9
            s.block(a+4,y,u-4,y+2,4,PEARL,2,.4)
        _crest(s,(a+u)/2,218 if door else 255,4.5,19,29)
    if door:
        s.block(r-14,185,r-4,207,11,STEEL,6)
        s.block(r-24,191,r-6,196,15,DARK,5)
        _lathe(s,r-14,193,15,[(6,0),(6,1.5),(5.3,3),(5.3,5),(4.2,6)],STEEL,True)
        for y in (147,213,283):
            s.block(l-4,y,l+6,y+10,11.7,DARK,7,.36)
            s.post(l+1,y-1,y+11,13,2.3,SLATE)


def _walls(s):
    # The doorway swings toward the observer around the corner at x=270.
    left=s.at(270,0,0,-.69)
    def wall(m,l,r,foot,c,band=True):
        m.block(l,48,r,foot,0,c,17,1,4)
        n=max(1,round((r-l)/18.))
        m.block(l,48,r,63,4,'99b8db',7,.5)
        cap(m,l,62,17,(r-l)/n,n,'8db7e8')
        course(m,l,62+.4*(r-l)/n,r,78,9,11,'a3c5ef',max(1,n//3))
        if band:
            course(m,l,168,r,177,5,7,GOLD,max(1,n//4))
            course(m,l,298,r,308,5,7,SLATE,max(1,n//3))
    wall(left,-495,-154,308,COOL)
    wall(left,-154,-72,134,PEARL,False)
    wall(left,-72,0,308,PEARL)
    wall(s,270,353,308,PEARL)
    wall(s,353,595,87,WHITE,False)
    wall(s,595,1150,308,COOL)
    # Joined corner return and matching end of the glazed showroom wall.
    pier(s,607,78,308,13,13,1,PEARL,SLATE,WHITE)
    _bay(left,-154,-72,133,308,True)
    _bay(s,353,595,86,308)
    board(left.at(-353,98,2),145,136,0)
    # A single unbroken tiled plane continues into the recessed threshold.
    s.poly([(-520,308,-22),(1150,308,-22),(1150,308,530),(-520,308,530)],'555c69',3)
    s.poly([(-520,48,-22),(1150,48,-22),(1150,48,530),(-520,48,530)],PEARL,5)
    for x in (184,505):
        s.post(x,48,52,113,18,SLATE)
        s.post(x,51.7,54,113,15,WHITE,mat=1)
    _crest(s,443,307.7,407,191,159,True)


def _seating(s):
    for x,angle in ((389,-1.05),(514,1.05)):
        m=s.at(x,308,30,angle)
        _lathe(m,0,0,0,[(13,0),(13,3),(12,4),(7,5),(6,6),(6,22),(11,23),(11,26)],DARK)
        m.block(-16,-31,16,-25,16,BLUE,32,1.5)
        from policeFixtures import _brick
        _brick(m,-16,-65,16,-28,-15,-9,BLUE,4.2)
        m.block(-14,-63,14,-32,-8,NAVY,2,1)
        for u in (-8,8):m.stud(u,-33,4,4.4,BLUE)
    m=s.at(451,308,32)
    m.block(-34,-26,34,-19,17,BLUE,34,1.25)
    for sign in (-1,1):
        u=sign*24
        m.block(u-9,-19,u+9,0,15,DARK,30,1.1)
    for x in (-25.5,-8.5,8.5,25.5):
        for v in (-8.5,8.5):m.stud(x,-29.02,v,5.1,BLUE)


def _rod(m,x,y,a,b,z,r,c):
    # Tube axis lies in the local XY plane, rolled rims are perpendicular
    # to it even for the diagonal pegs supporting the helmet and cap.
    length=hypot(a-x,b-y)
    dx,dy=(a-x)/length,(b-y)/length
    circle=[(cos(j*pi/10),sin(j*pi/10)) for j in range(20)]
    for i,(t,w) in enumerate(((0,.83),(.5,1),(length-.5,1),(length,.83))):
        ring=[(x+dx*t-dy*w*r*u,y+dy*t+dx*w*r*u,z+w*r*v) for u,v in circle]
        if i:
            ns=[(-dy*u,-dx*u,-v) for u,v in circle]
            for j in range(len(ring)):
                m.poly([prev[j-1],prev[j],ring[j],ring[j-1]],c,0,[ns[j-1],ns[j],ns[j],ns[j-1]])
        if i in (0,3):m.poly(ring,c)
        prev=ring


def _stand(s):
    m=s.at(298,308,41)
    _lathe(m,0,0,0,[(15,0),(15,4),(14,5),(9,5),(8,7),(5,8),(4,154),(3,156)],WOOD)
    _lathe(m,0,-151,0,[(5,0),(6,3),(5.6,6),(4.2,8),(2,9)],WOOD)
    _lathe(m,0,-7,0,[(7.5,0),(7.5,8),(5.2,8.8)],WOOD)
    for x,y,h in ((-25,-90,-67),(-14,-108,-89),(26,-126,-92),(21,-133,-113)):
        _rod(m,0,h,x,y,0,2.1,WOOD)
    # A cap with a visor and crest, perched on the high peg.
    cap=m.at(24,-124,0,-.35)
    _lathe(cap,0,0,0,[(10,0),(10,5),(13,9),(13,12),(11,14),(6,15)],INK)
    cap.block(-10,-2,10,1,17,DARK,15,1.2)
    cap.disc(0,-9,13.1,2.7,3.3,GOLD)
    # Helmet shell and a white baton on the lower two pegs.
    hat=m.at(-15,-90,3,.37)
    _lathe(hat,0,0,0,[(13,0),(13,12),(12,16),(9,20),(5,22),(1,23)],BLUE)
    _lathe(hat,0,-11,5,[(11,4),(11,6),(10,7.8),(8.8,8.5)],DARK,True)
    hat.line(-6,-17,-3,-19,13.7,1,STEEL)
    _rod(m,-39,-74,-22,-93,1,5,WHITE)


def _bin(s):
    b=s.at(92,308,155,-.15)
    for y in (-54,-29):b.block(-25,y,25,y+25,22,PEARL,44,.82)
    b.block(-24,-4,24,0,21,STEEL,42,.62)
    b.block(-26,-57,26,-53,23,STEEL,46)
    # Two continuous sloped facets meeting a short flat ridge.
    for side in (-1,1):
        pts=[(x,y,side*22) for x,y in ((-25,-57),(-12,-72),(12,-72),(25,-57))]
        b.poly(pts,RED)
        if side==1:
            for j in range(4):
                a,c=pts[j-1],pts[j]
                b.poly([a,c,(*c[:2],-22),(*a[:2],-22)],RED)
    b.block(-10,-64,10,-59,22.5,DARK,1,.35)
    for x in (-6,6):
        for z in (-13,0,13):b.stud(x,-74.15,z,3.65,RED)


def _lockers(s):
    # Side bay visible on the widescreen return. The two small vents
    # below each handle are stepped louvres, carried by the steel door.
    m=s.at(634,308,0)
    m.block(-3,-11,111,0,33,NAVY,33,1)
    m.block(0,-189,108,-11,29,SLATE,29,1.5)
    cap(m,-3,-196.6,33,19,6,STEEL)
    for x in (0,54):
        m.block(x+1,-187,x+53,-13,32,COOL,3,.8)
        m.block(x+8,-176,x+46,-162,33,BLUE,1,.4)
        _crest(m,x+27,-143,32.15,20,25)
        for j in range(3):
            y=-46+j*8
            m.block(x+9,y,x+45,y+3,33,DARK,1,.3)
            m.block(x+8,y-1,x+46,y+.5,34,STEEL,2,.3)
        m.block(x+38,-101,x+44,-83,36,SLATE,4)
        _lathe(m,x+41,-110,32,[(5,0),(5,2),(4,3)],SLATE,True,n=20)
        m.disc(x+41,-110,35.1,2,2,DARK)


def _signs(s,m):
    # Inverse projection of the shared horizontal floor into the Kit lens.
    def ground(y):return 680*log((y-196)/112)
    for id,x,y,r,style,l,u,v,w,h in (
            (337,92,231,22,'left',-103,116,453,412,77),
            (339,570,213,18,'right',554,774,363,349,67)):
        def path(t):
            b=v+(w-v)*t
            return l+(u-l)*t,b-h,b
        fence(m,path,ground,RED)
        _,top,foot=path((x-l)/(u-l))
        k=112/(foot-196)
        z=680*(1-k)
        a=320+(x-320)*k
        ty=196+(top-196)*k
        s.post(a,196+(y-196)*k,ty-4*k,z,5.5*k,WHITE)
        s.post(a,ty-17*k,ty+k,z,13*k,NAVY)
        s.post(a,ty-21*k,ty-17*k,z,8*k,STEEL)
        s.post(a,ty-5*k,ty+k,z,14*k,BLUE)
        badge(m,id,x,y,r,style,z=s.proj(a,ty,z+.48*r*k)[2])


def foyer(m):
    s=Space(m)
    _walls(s)
    _bin(s)
    _lockers(s)
    _stand(s)
    _seating(s)
    _signs(s,m)
