"""Info Center end walls. Bricks expressed in room space around a single floor slab."""
from roomSpace import Space
from math import pi
from windowKit import island, sailboat

BLUE='064ad7'
DARK='032a8b'
REVEAL='122760'
WHITE='eeeae4'
ACCENT='b6b6b7'
RED='d60e1c'
GOLD='ffca06'


def pier(m,right):
    # Five studs across. Match the horn stud's bearing face at z = 41.
    s=Space(m,488.5 if right else 151.5,0,41)
    def pad(a,b,z,r,color,studs=False):
        s.block(-r,a,r,b,z,color,z+41,.69)
        if studs:
            for j in range(-2,3):
                s.stud(j*12.2,a-2.24,3.83,3.64,color)
    # Base and plinth, horizontal courses and stacked capital plates.
    pad(315,331,6.1,34.4,BLUE)
    pad(302,315,6.1,34.4,BLUE)
    pad(296.8,302,4.7,33,DARK)
    pad(282.1,296.8,.2,30.5,BLUE)
    pad(267.4,282.1,.2,30.5,BLUE)
    pad(262.5,267.4,5,33.6,DARK)
    pad(252.7,262.5,12.2,35.1,BLUE,True)
    s.block(-30.45,76.26,30.45,252.76,-1.6,DARK,39,.2)
    for k in range(12):
        y=76.3+k*14.7
        cuts=(-30.5,6.1,30.5) if k%2 else (-30.5,-6.1,30.5)
        for a,b in zip(cuts,cuts[1:]):
            s.block(a+.09,y+.065,b-.09,y+14.635,0,BLUE,40,.65)
    pad(71.4,76.3,3.2,31.75,BLUE)
    pad(61.6,71.4,6.1,33,BLUE)
    pad(56.7,61.6,7.9,34.6,DARK)
    pad(46.9,56.7,12.2,36.6,BLUE,True)


def sash(s,right):
    # Through opening, a continuous reveal and two replaceable glazed panes.
    # The water and the objects behind the glass sit outside the wall.
    for i in (-1,1):
        x=43*i
        s.block(x-5,92,x+5,252,6.3,DARK,22,.66)
        for row in range(4):
            y=92+40*row
            s.block(x-5,y,x+5,y+40,9.6,BLUE,4,.6)
    for y,h in ((92,7.3),(166,9),(245,7)):
        s.block(-38,y,38,y+h,9.6,BLUE,22,.7)
    for a,b in ((99.3,166),(175,245)):
        for j in (-1,1):
            x=36.7*j
            s.block(x-1.3,a,x+1.3,b,4.25,'54b9ef',8,.32)
        for v in (a,b-2):
            s.block(-35.4,v,35.4,v+2,4.25,'54b9ef',8,.25)
        s.poly([(x,y,2.3) for x,y in ((-36,a),(36,a),(36,b),(-36,b))],'abd9f3',13)
    for y,z in ((82,17),(252,18.2)):
        s.block(-52,y,52,y+10,z,BLUE,z+15,.76)
        for k in range(-4,4):s.stud(12*k+6,y-2.2,z-4.3,3.53,BLUE)
    for i in (-1,1):
        x=i*33
        s.block(x-12,262,x+12,266,12,DARK,12,.62)
        s.block(x-12,78,x+12,82,12,DARK,12,.62)
    # Deep boxed diorama, at a constant depth from the window reveals.
    s.poly([(x,y,-38) for x,y in ((-62,80),(62,80),(62,200),(-62,200))],'61bffa',7)
    s.poly([(-62,200,-38),(62,200,-38),(62,264,-26),(-62,264,-26)],'159ed7',8)
    if right:sailboat(s.at(-12,222,-15,-.40))
    else:island(s.at(12,222,-15,.17),True)


def wing(m,right):
    # Stagger the bonding while matching the 14.4-high courses to each jamb.
    sign=1 if right else -1
    s=Space(m,320+213*sign,0,3,sign*.31)
    def layer(l,r,y,v,d,color,depth=12,b=.45):
        s.block(sign*l,y,sign*r,v,d,color,depth,b)
    # Headers and feet tie into the column at the far end.
    for top,end,d,c in ((300,315,4,BLUE),(295.2,300,3,BLUE),(59.6,66.8,3,RED),
                         (52.4,59.6,3,GOLD),(42.8,52.4,6,BLUE),(38,42.8,7,BLUE)):
        for i in range(0,336,48):
            layer(i-24,i+24,top,end,d,c,20,.45)
    for k in range(26):
        s.stud(sign*(6+12*k),35.76,.98,3.52,BLUE)
    layer(-18,325,-25,38,-3.2,'657384',15)
    layer(-18,325,315,349,2,DARK,14)
    # The backer stops at the aperture, as do all half-bond courses.
    for j in range(16):
        t=66.8+j*14.4
        y=min(t+14.4,295.2)
        for a,b in ([(-18,98),(194,324)] if t<252 and y>92 else [(-18,324)]):
            u=a
            while u<b:
                v=min(b,48*((u-24*(j%2))//48+1)+24*(j%2))
                layer(u+.05,v-.05,t+.05,y-.04,0,WHITE,15,.39)
                u=v
        if t<92<y:
            layer(98,194,t,92,0,WHITE)
        if t<252<y:
            layer(98,194,252,y,0,WHITE)
    # A few projecting masonry inserts, mostly above the radio and arch.
    for a,j in ([(40,2),(64,2),(52,1),(77,13)] if right else
                [(29,3),(41,2),(53,7),(65,6),(39,7)]):
        y=66.8+14.4*j
        layer(a,a+23.85,y+1.5,y+11,2.54,ACCENT,3,.68)
    sash(s.at(sign*146,0,0),right)
    # Extra bays visible only in wide views.
    for h in (92,252):
        layer(218,302,h,h+9,8,BLUE,9)
    for c in (218,293):
        layer(c,c+9,101,252,8,BLUE,9)
    layer(227,293,101,252,1.4,'4fbcf8',2)
    layer(227,293,170,177,8,BLUE,9)
    pier(m,right)
