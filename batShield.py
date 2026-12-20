"""The same curved shield and vector print for a keep or a guard.

Coordinates trace one half of the supplied photograph. The x origin is the
shield's center. Split the enamel into adjacent triangles on the curved face
so the border, bat and red linework never compete for depth.
"""
from functools import lru_cache
from math import sqrt


SILVER='bfc2c9'
SCARLET='cc3021'
BLACK='17151a'
# Outer mould, painted border and silver field.
ART=[
    (SILVER,[(0,3),(94,3),(99,4),(101,8),(101,46),(100,67),(97,89),
             (92,110),(85,131),(76,151),(65,169),(51,188),(36,205),(19,222),(3,236),(0,237)]),
    (SCARLET,[(0,7),(94,7),(97,8),(98,11),(98,47),(97,66),(94,88),
              (89,109),(82,130),(73,149),(62,167),(48,186),(33,203),(16,219),(2,230),(0,231)]),
    (SILVER,[(0,21),(83,21),(83,48),(82,65),(79,85),(74,105),
             (68,123),(59,142),(49,159),(36,177),(21,194),(7,207),(0,214)]),
    # Dark wing membrane, concave side scallops and pointed tail.
    (BLACK,[(0,91),(6,90),(12,87),(16,83),(17,75),(21,67),(27,59),
            (34,52),(41,46),(49,41),(58,37),(69,34),(66,39),(63,46),
            (61,56),(61,66),(62,75),(64,89),(60,92),(55,99),(52,105),
            (50,112),(49,122),(49.5,130),(50.5,141),(45,139),(40,138),
            (35,139),(31,142),(29,147),(28,154),(28.5,168),(24,166),
            (19,165),(13,165),(8,166),(5,169),(3,177),(0,199)]),
    # Separate ear tips and a fine strip of silver below the chin.
    (BLACK,[(0,60),(5,61),(15,53),(14,67),(14.5,77),(13,81),
            (10,84),(5,87),(0,88)]),
    # Slanting eyes, smile and two little points in the mouth.
    (SCARLET,[(2,71),(2.8,68),(5,66.5),(8,66),(7.6,68.5),(6,70.5),(4.5,71.4)]),
    (SCARLET,[(0,81),(2,80.6),(3,75),(6,75),(6,80),(8,77),(9,75),
              (9.6,78),(8,81),(5,83),(2,84),(0,84.5)]),
    # Ribs of the wing. Each has a hooked return into the membrane.
    (SCARLET,[(28,64),(34,58),(41,53),(49,48),(57,44),(53,51),(51,57),
              (50,62),(46,62),(47,57),(49,52),(43,55),(37,60),(32,66)]),
    (SCARLET,[(25,87),(34,86),(42,86),(49,87),(55,89.5),(50,92),
              (46,97),(44,103),(40.5,102),(42,97),(46,91),(37,90),(26,91)]),
    (SCARLET,[(23,121),(30,122),(37,125),(41,129),(42,132),(36,131),
              (30,132),(25,135),(22,138),(19,135),(24,131),(31,128),(35,128),
              (29,126),(22,125)]),
    (SCARLET,[(10,95),(14,94),(17,103),(19,113),(20,124),(19,134),
              (16,143),(12,149),(5,155),(2,152),(9,146),(13,140),(15,133),
              (16,124),(15,113),(13,103)]),
]


@lru_cache(None)
def strips(flag=False):
    art=flag_art() if flag else ART
    # Sweep the contour nodes. Each open interval has a fixed stack of
    # inks. A second pass closes the back, top and lower edge.
    edges=[]
    for i,(_,path) in enumerate(art):
        for (x,y),(u,v) in zip(path,path[1:]+path[:1]):
            if u!=x:
                slope=(v-y)/(u-x)
                edges.append((min(x,u),max(x,u),slope,y-x*slope,i))
    nodes=sorted({x for _,path in art for x,y in path})
    result=[]
    for l,r in zip(nodes,nodes[1:]):
        mid=(l+r)/2
        spans=sorted((m*mid+b,m*l+b,m*r+b,k) for low,high,m,b,k in edges if low<mid<high)
        active=set()
        for a,b in zip(spans,spans[1:]):
            active.symmetric_difference_update([a[3]])
            if not active: continue
            assert a[1]<=b[1]+1e-6 and a[2]<=b[2]+1e-6
            result.append((art[max(active)][0],l,r,a[1],a[2],b[1],b[2]))
    return result


def shield(face,x,y,z,w,h,bow,thick):
    def p(u,v,d=0):
        return (x+w*u/101,y+h*(111-v)/117,z+bow*(u/101)**2+d)
    def skin(col,points,side):
        # x right and y down on the print, the face looks towards -Z.
        a,b,c,d=points
        for tri in ((a,b,c),(a,c,d)):
            if len(set(tri))==3:face(col,tri[::side])
    for sign in (-1,1):
        for col,l,r,t,u,b,v in strips():
            skin(col,(p(sign*l,t),p(sign*r,u),p(sign*r,v),p(sign*l,b)),sign)
        for l,r,top,low in back():
            t,u=top
            b,v=low
            l*=sign;r*=sign
            skin(SILVER,(p(l,t,thick),p(r,u,thick),p(r,v,thick),p(l,b,thick)),-sign)
            for a,c,direction in ((t,u,-sign),(b,v,sign)):
                skin(SILVER,(p(l,a),p(r,c),p(r,c,thick),p(l,a,thick)),direction)
        e=101*sign
        skin(SILVER,(p(e,8),p(e,46),p(e,46,thick),p(e,8,thick)),-sign)


@lru_cache(None)
def back():
    spans={}
    for _,l,r,t,u,b,v in strips():
        a=spans.setdefault((l,r),[(t,u),(b,v)])
        a[1]=(b,v)
    return [(l,r,t,b) for (l,r),(t,b) in spans.items()]


def wall(m,x,y,z,s):
    # Reuse vertices along shared print edges to keep the wall banks small.
    s*=.65
    m.brick(SILVER,x,y-.33*s,z+.11,.65*s,.72*s,.41)
    indices={}
    def add(col,points):
        if max(p[2] for p in points)-min(p[2] for p in points)>.12:
            m.face(col,points)
            return
        vertices,ids=m.rows[col]
        for point in points:
            key=col,point
            if key not in indices:
                dx=point[0]-x
                slope=2*.132*dx/(1.768*s)**2
                nz=(-1 if point[2]<z-.1 else 1)/sqrt(1+slope*slope)
                indices[key]=len(vertices)
                vertices.append((*point,-nz*slope,0,nz,0,0))
            ids.append(indices[key])
    shield(add,x,y,z-.265,1.768*s,2.045*s,.132,.19)


def carried(emit):
    shield(emit,.369,.848,-.569,.347*.65,.424*.65,.058*.65,.055)


@lru_cache(None)
def flag_art():
    from math import sin, cos, pi
    outer=[(20,380),(30,33),(35,24),(71,11),(119,4),(164,3),(206,6),(254,17),
           (311,35),(348,43),(386,46),(418,39),(464,24),(506,19),(545,24),
           (583,43),(627,78),(651,84),(679,88),(717,86),(690,116),(669,131),
           (643,137),(560,128),(515,129),(490,133),(466,144),(461,153),(465,160),
           (482,163),(524,162),(557,167),(585,179),(625,204),(654,218),
           (687,224),(731,225),(711,247),(690,260),(669,266),(637,268),
           (554,253),(515,252),(492,256),(470,264),(468,271),(478,278),
           (527,286),(575,299),(632,330),(691,355),(699,362),(696,376),
           (675,391),(640,398),(605,397),(556,386),(510,376),(481,375),
           (432,384),(351,401),(301,405),(261,401),(210,390),(166,388),
           (120,393),(61,406),(38,404),(25,396)]
    inner=[(38,374),(48,44),(80,32),(124,24),(167,22),(205,25),(246,35),
           (305,53),(346,62),(388,65),(425,57),(470,42),(505,38),(542,43),
           (570,58),(618,94),(653,103),(678,106),(661,117),(643,119),
           (562,109),(512,110),(484,115),(456,127),(444,137),(441,150),
           (444,166),(454,176),(478,183),(523,181),(553,186),(578,197),
           (617,222),(652,238),(688,244),(661,249),(640,249),(556,233),
           (512,233),(481,239),(458,249),(448,259),(446,271),(452,285),
           (470,296),(523,305),(565,317),(625,348),(674,370),(651,378),
           (615,379),(563,367),(511,357),(478,356),(426,366),(344,383),
           (301,386),(265,382),(207,370),(165,369),(116,374),(63,387),(45,385)]
    art=[(SCARLET,outer),('eee8da',inner)]
    for sign in (-1,1):
        for col,path in ART[3:]:
            art.append((col,[(262+sign*1.52*u,40+1.59*v) for u,v in path]))
    for y in (84,167,254,337):
        art.append((None,[(85+16*cos(i*pi/8),y+16*sin(i*pi/8)) for i in range(16)]))
    return art


def pennant(m,x,y,z):
    # Cut the three tails and mounting holes all the way through the cloth.
    def point(u,v,side):
        return (x+(u-20)*.00844,y-.17-v*.0085,z+side*.035)
    # Small loops pass through the four eyelets and around the mast.
    from math import sin, cos, pi
    for v in (84,167,254,337):
        cy=y-.17-v*.0085
        for i in range(20):
            a=2*pi*i/20
            cx,cz=x+.15+.398*cos(a),z+.265*sin(a)
            nx,nz=.265*cos(a),.398*sin(a)
            length=sqrt(nx*nx+nz*nz)
            ns=[(nx/length*cos(j*pi/4),sin(j*pi/4),nz/length*cos(j*pi/4)) for j in range(8)]
            ring=[(cx+.042*u,cy+.042*b,cz+.042*c) for u,b,c in ns]
            if i==0:first,firstN=ring,ns
            if i>0:
                for j in range(8):
                    m.face(BLACK,[prev[j-1],prev[j],ring[j],ring[j-1]],ns[j],[last[j-1],last[j],ns[j],ns[j-1]])
            prev,last=ring,ns
        for j in range(8):
            m.face(BLACK,[prev[j-1],prev[j],first[j],first[j-1]],firstN[j],[last[j-1],last[j],firstN[j],firstN[j-1]])
    ids={}
    for col,l,r,t,u,b,v in strips(True):
        if not col: continue
        for side in (-1,1):
            verts,ix=m.rows[col]
            quad=[]
            for a,d in ((l,t),(r,u),(r,v),(l,b)):
                pos=point(a,d,side)
                key=col,pos
                if key not in ids:
                    ids[key]=len(verts)
                    verts.append((*pos,0,0,side,0,0))
                quad.append(ids[key])
            for tri in (quad[:3],quad[::2]+quad[3:]):
                if len(set(tri))==3:ix.extend(tri[::-side])
    for col,path in flag_art()[:1]+flag_art()[-4:]:
        for a,b in zip(path,path[1:]+path[:1]):
            shell=[point(*a,-1),point(*a,1),point(*b,1),point(*b,-1)]
            m.face(col or 'eee8da',shell if col else shell[::-1])
