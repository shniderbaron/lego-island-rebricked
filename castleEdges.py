"""Race-only guards and light boards for the long return leg.

Wall coordinates are measured from the player's race. A band is oriented on
the actual wall plane, including its bank and uphill grade. Solid parts below
car height stay inside the narrow gap between that plane and RacePath.
"""
from math import sin, cos
import numpy as np
from castleKit import Mold, PITCH, INK, ASH, STONE, SHALE, RED, AMBER, WINE, BRASS

WIDTH = 24
LENGTH = PITCH * WIDTH


def barrier():
    m=Mold()
    # Interlocked black feet and keyed grey panels sit flush in the wall.
    # The top rail can project further, above the vehicle envelope.
    for x in (-10,-6,-2,2,6,10):
        m.brick(INK,x,-.38,.58,4,1.98,1.52)
        # Leave two studs at both ends for the black corner bricks.
        width=2 if abs(x)==10 else 4
        center=x*.9 if width==2 else x
        m.brick(STONE if abs(x)==6 else ASH,center,1.6,.45,width,3.6,1.13)
        m.brick(SHALE,center,5.2,.43,width,2.4,1.14)
    for x in (-11,11):
        m.brick(INK,x,1.6,.46,2,6,1.38)
    m.brick(WINE,0,7.6,.19,24,1.2,1.62)
    for x in (-8,0,8):
        m.brick(RED,x,8.8,-.18,8,1.2,2)
    # Exposed top studs and two single amber reflector tiles.
    for j in range(WIDTH):
        m.stud(RED,j-11.5,10,-.64)
    for x in (-9,9):
        m.brick(INK,x,7.72,-1.22,4,2.16,.48)
        m.brick(AMBER,x,8,-1.48,3.42,1.6,.22)
    return m


def directions(sign):
    # Three 3D chevrons sit proud of a black fascia, with a golden surround.
    # The bracket projects the leading edge toward the approaching driver.
    m=Mold()
    def surround(color,w,h,z,d):
        low=12-h
        m.slab(color,[(w-1,h),(w,h-1),(w,1+low),(w-1,low),(1-w,low),
                      (-w,1+low),(-w,h-1),(1-w,h)],z,d)
    surround(INK,12,12,0,1.6)
    surround(BRASS,11.7,11.66,-.85,.22)
    surround(INK,11.31,11.25,-1.01,.22)
    for center in (-7,0,7):
        for half in (-1,1):
            pts=[(center+u*sign,5.72+v*half)
                 for u,v in ((3.08,0),(-.53,4.44),(-3.2,4.44),(.35,0))]
            m.slab(AMBER,pts,-1.22,.34)
    angle=-.40*sign
    a,b=cos(angle),sin(angle)
    for verts,_ in m.rows.values():
        for i,(x,y,z,nx,ny,nz,u,v) in enumerate(verts):
            verts[i]=(x*a-z*b,y+11.8,-6+x*b+z*a,
                      nx*a-nz*b,ny,nx*b+nz*a,u,v)
    for x in (-9,9):
        z=-6+x*b/a
        m.brick(INK,x,9.9,.32,2,11.3,2.36)
        m.brick(SHALE,x,13.2,z*.5,1.6,1.6,-z)
        m.brick(SHALE,x,18,z*.5,1.6,1.6,-z)
        m.brick(RED,x,12,z*.5,1.6,1.2,-z)
    return m


def unit(v):
    return v/np.linalg.norm(v)


def frame(start,end,up):
    # Columns are specified in direction of race travel. Arrange the third
    # axis to face away from the track, so local -Z faces the lane.
    x=unit(np.subtract(end,start))
    z=unit(np.cross(x,np.subtract(up,start)))
    return np.array([x,np.cross(z,x),z])


# Each tuple follows the course. sign chooses the wall facing and direction
# the driver should follow on that wall. The numbered slots count from start.
BANDS=(
    ((-214.263,-24.599,-8.402),(-252.201,-24.599,8.411),
     (-332.125,-.724,44.625),1,(1,2,3),{1}),
    ((-200.638,-24.599,47.161),(-252.201,-24.599,76.286),
     (-333,-.724,139.75),-1,(2,3,5,6),{5}),
    ((-332.388,-10.911,134.286),(-375.451,-10.911,159.473),
     (-375.388,-4.161,159.911),-1,(2,3,4,5),{2}),
    # Bottom of the U-turn leading to the long return climb.
    ((-585,-38.687,-41.063),(-432.5,-38.687,-101.188),
     (-585,-17.375,-41.062),-1,
     (0,1,2,3,4,5,7,8,9,10,11,12,13,14,17,18,19,20),{3,5,9,13,18}),
    ((-432.5,-38.687,-101.188),(-255.437,0,-103.5),
     (-255.437,14.375,-103.5),-1,
     (0,1,3,4,5,6,7,8,9,10,11,13,14,15,16,17,18,19,20,21),{5,10,16,20}),
    ((-432.5,-38.688,24.313),(-255.437,0,-.625),
     (-255.937,12.25,4.375),1,
     (0,1,2,3,4,5,6,7,8,9,12,13,14,15,16,17,18,19,21,22,23),{4,8,14,19}),
    ((-255.437,0,-103.5),(-174,0,-40.313),
     (-255.437,14.375,-103.5),-1,(0,1,2,3,4,7,8,9,11),{2,8}),
    ((-255.437,0,-.625),(-174,0,-29.938),
     (-174,7.438,-29.938),1,(3,4,5,8,9),{3}),
)


def placements():
    for j,(start,end,up,sign,slots,boards) in enumerate(BANDS):
        basis=frame(start,end,up)
        for slot in slots:
            shift=(slot+.5)*LENGTH
            assert shift+LENGTH/2 < np.linalg.norm(np.subtract(end,start))
            transform=np.eye(4)
            transform[:3,:3]=basis*np.array([[sign],[1],[sign]])
            transform[3,:3]=start+basis[0]*shift
            yield j,slot,'guide',transform
            if slot in boards:
                yield j,slot,('east' if sign>0 else 'west'),transform


def shapes():
    return {'guide':barrier(),'east':directions(1),'west':directions(-1)}


def register():
    from cast import G,track
    for key,model in shapes().items():
        G['~bat_'+key]=list(model.geometry())
        G['~bat_lit_'+key]=list(model.geometry(True))
    for _,_,key,transform in placements():
        track('~bat_'+key,transform,0,1,740)
        track('~bat_lit_'+key,transform,0,1,742)

