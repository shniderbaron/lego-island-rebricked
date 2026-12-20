"""Grandstand extension. Coordinates are measured at the three molded seat pans."""
EXTENSION_X=4.46
SEAT_PITCH=.9375
# First red chair center X, pan height, hip Z. The second tier is set one
# stud to the left. The top row sits .016 farther back to clear the waving
# hands behind the middle row's hard hat, with room under the checkerboard.
SEAT_ROWS=((-18.5621,.6875,10.1966),(-18.8746,1.,11.1341),(-18.5621,1.375,12.0876))

def audience_seats():
    # Leave one open chair per bank. Adjacent fans sit just off center in
    # their own seats to give the two independent sets of hands room.
    for row,(x,y,z) in enumerate(SEAT_ROWS):
        for bank in range(2):
            slots=(0,1,3) if (row+bank)%2 else (0,2,3)
            for seat in slots:
                adjacent=int(seat-1 in slots)-int(seat+1 in slots)
                yield x+bank*EXTENSION_X+seat*SEAT_PITCH+.015*adjacent,y,z,bool(adjacent)

def race_day(g,group,emit,box,stud,cylinder,bar,rot,spindle,aim,panel,V,I,Y):
    import numpy as np
    from math import sin,cos,pi
    red='d41420';blue='116ac6';gold='ffb512';white='fff9ef';teal='008877'
    yellow='ffd11c';black='201f28';navy='123867';ink='20283a'
    pale='cdd5dc';grey='8496ab'
    # Extend the stand onto the vacant foundation between the spectators and
    # timing tower. Use the same red seats, segmented canopy and stair profile.
    group('grid')
    for i,(tex,col,v,ix,_) in enumerate(g['racestnd']):
        if i in (3,4):continue
        tri=v[ix.reshape(-1,3)]
        tri=tri[tri[:,:,2].min(axis=1)>8.6] # omit trackside barrier
        if not len(tri):continue
        emit(col[:6] if not tex else white,tri.reshape(-1,3)+V((EXTENSION_X,0.,0.)),13 if i==5 else 16)
    # Checkerboard fascia between pillars on the new side.
    for j in range(3):
        for k in range(12):
            box([navy,white][(j+k)%2],(-14.53+.292*k,2.698-j*.283,12.591),(.294,.285,.042))
    # Full height poles on raised, anchored plinths behind the stands.
    for i in range(7):
        x=-19.26+i*1.302;z=12.96
        box(navy,(x,.159,z),(.37,.343,.405))
        box(pale,(x,.368,z),(.342,.106,.349))
        cylinder(ink,(x,.405,z),(x,6.155,z),.052,.042,10)
        for h in (.43,1.11,2.765,3.405,5.57,6.073):
            cylinder(white if h<5 else gold,(x,h-.067,z),(x,h+.038,z),.078,N=10)
            if 1<=h<4:box(pale,(x,h,12.768),(.132,.116,.392))
        stud(gold,(x,6.155,z),.079)
        for k in range(4):
            for j in range(2):
                c=[red,blue,gold,teal][i%4] if (j+k)%2 else white
                za=z+.068*sin(k*1.61);zb=z+.068*sin((k+1)*1.61)
                bar(c,(x+.022+k*.247,5.973-j*.261,za),(x+.272+k*.247,5.973-j*.261,zb),.263,.058)


    # The native character manager supplies the animated spectators.
