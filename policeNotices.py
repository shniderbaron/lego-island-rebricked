"""Local police boards with stud sockets, pinned paper and inked photographs.

Board axes are right, down, toward the viewer. The portrait and type stay
attached to the sheet, independent of the camera and original bitmap.
"""
from math import cos,sin,pi


INK='121b2a'
PAPER='fffcef'
RED='d61823'
GOLD='ffba12'
FACE='ffdb17'
BLUE='0646be'
STEEL='8ca0b9'


def stud(m,x,y,z,r,h,c,edge,segments=16):
    """Short, forward-facing round button with a rolled upper rim."""
    def ring(scale,depth):
        return [(x+r*scale*cos(i*2*pi/segments),y+r*scale*sin(i*2*pi/segments),z+depth)
                for i in range(segments)]
    base=ring(1,0)
    for s,d,col in ((1,h*.74,edge),(.90,h,c)):
        top=ring(s,d)
        for j in range(segments):
            m.poly([base[j-1],base[j],top[j],top[j-1]],col)
        base=top
    m.poly(base,c)


def sheet(m,x,y,scale,tilt,who):
    """A 36 x 50 paper form with two matching booking photographs."""
    c,s=scale*cos(tilt),scale*sin(tilt)
    def point(u,v,z):
        return x+(u-18)*c-(v-25)*s,y+(v-25)*c+(u-18)*s,z
    def poly(path,color,z):
        m.poly([point(u,v,z) for u,v in path],color)
    def box(l,t,r,b,color,z):
        poly(((l,t),(r,t),(r,b),(l,b)),color,z)
    def ellipse(x,y,rx,ry,color,z,n=16):
        poly([(x+rx*cos(j*2*pi/n),y+ry*sin(j*2*pi/n)) for j in range(n)],color,z)

    # Clipped corner. The little turned-over flap is a separate plane.
    cut=[(0,0),(36,0),(36,45),(31,50),(0,50)]
    for j in range(5):
        a,b=cut[j-1],cut[j]
        m.poly([point(*a,7.1),point(*b,7.1),point(*b,8),point(*a,8)],'ccbca1')
    poly(cut,PAPER,8)
    m.poly([point(31,50,8.1),point(31,45,9.5),point(36,45,8.1)],'e9d7ae')
    box(1.6,4,34.4,13.5,RED,8.25)

    # Wide block capitals. Each stroke terminates on another edge, keeping
    # the counters of the A and D open even in the wide room shot.
    def letter(path):poly([(3+u,5.7+v) for u,v in path],PAPER,8.6)
    for path in (
        [(0,0),(1.27,0),(1.85,6),(0.58,6)],
        [(1.85,6),(1.53,3.2),(2.3,1.5),(3.3,1.5),(4,3.2),(3.72,6),(2.78,3.7)],
        [(4.3,0),(5.56,0),(5,6),(3.72,6)],
        [(6,6),(7.4,0),(8.9,0),(7.4,6)],
        [(8.8,0),(9.34,0),(10.85,6),(9.38,6),(8.35,1.8)],
        [(7.5,3.5),(9.2,3.5),(9.43,4.68),(7.24,4.68)],
        [(11.5,0),(12.8,0),(12.8,6),(11.5,6)],
        [(12.8,0),(14.66,3.55),(14.66,6),(12.8,2.55)],
        [(14.66,0),(15.96,0),(15.96,6),(14.66,6)],
        [(16.67,0),(20.99,0),(20.99,1.35),(16.67,1.35)],
        [(18.13,1.35),(19.53,1.35),(19.53,6),(18.13,6)],
        [(21.74,0),(23.08,0),(23.08,6),(21.74,6)],
        [(23.08,0),(25.16,0),(25.16,1.22),(23.08,1.22)],
        [(23.08,2.34),(24.93,2.34),(24.93,3.56),(23.08,3.56)],
        [(23.08,4.78),(25.16,4.78),(25.16,6),(23.08,6)],
        [(25.99,0),(27.28,0),(27.28,6),(25.99,6)],
        [(27.28,0),(28.82,0),(30,1.19),(28.78,1.65),(28.3,1.23),(27.28,1.23)],
        [(28.78,1.65),(30,1.19),(30,4.81),(28.78,4.35)],
        [(27.28,4.77),(28.3,4.77),(28.78,4.35),(30,4.81),(28.82,6),(27.28,6)]
    ):letter(path)

    # Two captures of the original live actor, projected into the plane
    # of the paper. The board, sheet, and photo have a single transform.
    from PIL import Image
    import numpy as np
    box(1.6,14.65,34.4,37.6,INK,8.27)
    kit=m.kit
    for side,(l,r) in enumerate(((2.18,17.73),(18.27,33.82))):
        number=2*who+side
        with Image.open(f'studio/police{number:02}.png') as img:
            data=img.convert('RGBA')
        paint=f'ff{250-number:02x}ff'
        material=14+16*kit.key
        kit.portraitTextures[paint,material]=(*data.size,data.tobytes())
        coords=np.array([m.pos(*point(u,v,8.54)) for u,v in ((l,15.18),(r,15.18),(r,37.04),(l,37.04))])
        coords=(coords-[320,196,680])*[1,-1,-1]
        normal=np.cross(coords[1]-coords[0],coords[2]-coords[0])
        normal/=np.linalg.norm(normal)
        assert normal@coords[0]<0
        tri=np.column_stack((coords,np.tile(normal,(4,1)),[[.003,.003],[.997,.003],[.997,.997],[.003,.997]]))
        kit.batch[paint,material].extend((tri[[0,1,2]],tri[[0,2,3]]))

    # Dotted case index and a short machine-readable strip.
    box(2.1,39.32,33.9,40.22,INK,8.35)
    for i in range(4):
        ellipse(4.3+i*3.5,44.44,1.22,1.22,RED if (who+1)&(1<<i) else STEEL,8.49)
    for j in range(8):
        l=17+j*1.52
        box(l,42,l+(.97 if (j+who)%3 else .5),46.72,INK,8.43)
    u,v,z=point(18,2.25,8.22)
    stud(m,u,v,z,2*scale,3,RED if who%2==0 else BLUE,INK,20)


def board(m,w,h,variant):
    m.block(0,0,w,h,4,'9f481b',4,1.22)
    m.block(5,5,w-5,h-5,4.8,STEEL,1,.35)
    # Two full-width rails capture the posts and the studded insert.
    for l,t,r,b in ((.7,.7,w-.7,8),(.7,h-8,w-.7,h-.7),
                    (.7,8,8,h-8),(w-8,8,w-.7,h-8)):
        m.block(l,t,r,b,9.6,'f29b11',6,1.08)
    for x in (4.5,w-4.5):
        for y in (4.35,h-4.35):stud(m,x,y,9.56,2.1,1.55,GOLD,'be6c11')
    n=6 if not variant else 5
    for j in range(n):m.stud(w*(j+.5)/n,-2.2,5.3,3.92,GOLD)
    columns,rows=(7,8) if not variant else (6,6)
    for j in range(rows):
        for i in range(columns):
            x=8+(i+.5)*(w-16)/columns
            y=8+(j+.5)*(h-16)/rows
            stud(m,x,y,4.75,4.17,2.38,'c1cfdb','71859f')
    sheets=(((52,35,.96,-.052),(96,35,.955,.039),(30,89,.956,.055),(77,88,.956,-.031)),
            ((76,30,.811,.044),(26,47,.873,-.064),(63,76,.819,-.034)))
    for i,(x,y,s,angle) in enumerate(sheets[variant]):
        sheet(m,x,y,s,angle,4*variant+i)
