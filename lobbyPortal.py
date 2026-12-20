"""Information Center. Barrel hinges, voussoirs and door use one local frame."""
from math import pi,cos,sin
from roomSpace import Space


def build(m,background=False):
    s=Space(m).at(565.8,0,0)
    b,p=s.block,s.poly
    blue,deep,ink='064ad7','062f98','031e59'
    steel,silver,chrome='60738a','a0b1c1','cfdae4'
    dark,door='182237','46556d'

    def shell(x,y,r,base,z,c):
        p([(x-r,base,z)]+[(x-r*cos(j*pi/48),y-r*sin(j*pi/48),z)
          for j in range(49)]+[(x+r,base,z)],c)

    def arch(x,y,base,profile):
        def shape(r,z):
            return [(x-r,base,z)]+[(x-r*cos(j*pi/48),y-r*sin(j*pi/48),z)
                    for j in range(49)]+[(x+r,base,z)]
        for (a,d,_),(r,z,c) in zip(profile,profile[1:]):
            u,v=shape(a,d),shape(r,z)
            for j in range(1,len(u)):
                p([u[j-1],u[j],v[j],v[j-1]],c)

    def relief(points,z0,z1,c,edge):
        # Chamfer a convex molded panel.
        x=sum(v[0] for v in points)/len(points)
        y=sum(v[1] for v in points)/len(points)
        prev=None
        for k,z,col in ((1,z0,edge),(1,z1-.7,edge),(.93,z1,c)):
            curr=[(x+(a-x)*k,y+(h-y)*k,z) for a,h in points]
            if prev:
                for j in range(len(curr)):p([prev[j-1],prev[j],curr[j],curr[j-1]],col)
            prev=curr
        p(prev,c)

    # Deep reveal with a black gasket all the way round, inside the blue casing.
    shell(0,225,44.6,329,40,ink)
    arch(0,225,329,[(44.8,4,None),(44.8,56,deep),(37,56,ink),(37,52,deep),
                    (36,51,'112d67'),(32.5,51,'0b1121')])
    # Four separate quarter-arch halves with radial seams and rounded lips.
    for q in range(4):
        a0=q*pi/4
        sections=[]
        for r,z,c in ((45,54,None),(45,63.8,deep),(44.3,64.55,'1961dd'),
                      (36.1,64.55,blue),(35.3,63.75,deep),(35.3,54,ink)):
            da=.009 if z>64 else .002
            pts=[(-r*cos(a),225-r*sin(a),z) for a in
                 (a0+da+(pi/4-2*da)*j/16 for j in range(17))]
            if sections:
                prev=sections[-1]
                for j in range(1,len(pts)):
                    p([prev[j-1],prev[j],pts[j],pts[j-1]],c)
            sections.append(pts)
        for k in (0,-1):p([edge[k] for edge in sections],deep)

    for side in (-1,1):
        x=side*40.2
        for j in range(4):
            top=225+23.5*j
            b(x-5,top,x+5,top+23.48,64.55,blue,14,.52)
        b(x-6.5,224,x+6.5,232,65.6,blue,15,.72)
        b(x-8.1,220.5,x+8.1,226.4,68,blue,18,.8)
        b(x-6.25,312,x+6.25,320,66,blue,21,.68)
        b(x-6.8,320,x+6.8,331,68,blue,22,.7)
    relief([(-10,177.6),(10,177.6),(6.6,194),(-6.6,194)],52,69,blue,deep)
    s.post(0,175.5,177.65,62,3.8,blue)
    # Front of step reaches the floor at the forward lip.
    b(-46.8,330.6,46.8,338.35,72,blue,38,.65)
    b(-34,324,34,330.6,72,deep,38,.65)
    b(-33.8,319,33.8,324,71.6,'758ba8',35,.55)
    for i in range(-3,4):s.stud(i*9.65,317.32,64,2.85,'869bb5')

    if not background:m.key=59
    # Door with a rounded upper shoulder, a horizontal mould seam, and a kick grille.
    arch(0,225,319,[(33,42,None),(33,53,dark),(32.1,54,'62758b')])
    shell(0,225,32.1,319,54,door)
    for y in (239,272):
        b(-32.1,y,32.1,y+.52,54.11,'2e374a',.36,.09)
        b(-32.1,y+.52,32.1,y+.85,54.14,'677288',.38,.09)
    b(-21,298,21,313,55,'2a364b',1.5,.56)
    for y in (299,303.5,308):
        b(-20.5,y,20.5,y+3.4,57.5,steel,3.8,.66)
        b(-20.3,y,20.3,y+.8,57.8,'94a3ba',1,.25)

    # Recessed glazing behind the bowed light frame. Glints lie on the glazing.
    arch(0,238,258,[(12.6,53,None),(12.6,59.3,dark),(12,60.2,'72869a'),
                    (10.8,60.2,'374963'),(10.2,59.4,dark),(10.2,55,'163353')])
    shell(0,238,10.37,257,55.1,'16b4e0')
    p([(-8.9,256,55.28),(-5.7,256,55.28),(2.9,228.4,55.28),(-.55,227.94,55.28)],'8ce2fa')
    p([(-2.9,256,55.28),(-1.4,256,55.28),(6.5,230.15,55.28),(5.1,229.14,55.28)],'67d1f7')
    b(-11,242,11,244.15,58.7,'254465',4,.48)
    b(-12.6,256.1,12.6,258.7,60,'34455b',6,.53)
    # Three silver pin hinges with alternating knuckles, two leaf plates and rivets.
    for y in (249,279,309):
        b(26,y-4,35.6,y+4,58.4,steel,5.2,.72)
        b(26.5,y-3.6,31,y+3.6,59.2,silver,2.8,.54)
        for v in (-2.,2.):s.disc(28.7,y+v,59.45,.72,.72,chrome)
        b(34,y-4,37,y+4,64.8,steel,8,.51)
        for j in (-1,0,1):
            s.post(32.65,y+j*3.5-1.72,y+j*3.5+1.72,60,2.45,silver if j else steel)

    relief([(-20,271),(-13.2,277.8),(-20,284.6),(-26.8,277.8)],54,57.7,deep,ink)
    relief([(-20,272.4),(-14.6,277.8),(-20,283.2),(-25.4,277.8)],57.5,60,blue,deep)
    prev=None
    for r,z,c in [(6,53.7,dark),(6,55,dark),(5.2,56,'373a49'),(3.9,57,dark),
                  (3.9,60,dark),(5.3,61,'343745'),(5.3,63,dark),(4.8,64,'4f5262'),(4,64.4,'303544')]:
        pts=[(17.5+r*cos(j*pi/20),283+r*sin(j*pi/20),z) for j in range(40)]
        if prev:
            for j in range(40):p([prev[j-1],prev[j],pts[j],pts[j-1]],c)
        prev=pts
    p(prev,'292d3a')
    m.key=0

