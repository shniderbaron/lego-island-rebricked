"""Molded Act 3 ammunition. Geometry follows the native ammo's landing axes."""
from math import cos, sin, pi
from cast import track, matrix
from scenery import spindle, emit, panel, I, X, Y, Z, aim, rot, V


def throw_kits(parts3):
    # The game scales pizza by 2 and doughnuts by 5. Keep the base of each
    # model at ground level when its native actor lands on a sloping road.
    from classicPie import install
    install()

    def donut(box, stud, cylinder, bar):
        # Its local X axis (unlike the pizza's Y) is normal to the ground.
        basis = aim(X)
        spindle('c05e1a',V((0,0,0)),basis,
                [(0,.037),(0,.068),(.005,.081),(.015,.089),(.031,.090),
                 (.040,.081),(.046,.066),(.046,.038),(.040,.029),(.031,.026),
                 (.015,.026),(.006,.030),(0,.037)],36)
        spindle('f34e8f',V((0,0,0)),basis,
                [(.029,.090),(.033,.091),(.042,.083),(.048,.067),(.048,.038),
                 (.042,.029),(.031,.025),(.029,.026)],36)
        for i in range(12):
            a = i*pi/6
            u = Y*cos(a)+Z*sin(a)
            v = Z*cos(a)-Y*sin(a)
            p = .048*X + u*(.055+.006*cos(i*3))
            if i%2: stud('ff93bc',p,.010,basis,N=12)
            else:
                d = .009*v+.005*sin(4*i)*u
                bar(('fff3bb','63e5ff','ffee0e')[i//2%3],p-d,p+d,.005)

    parts3('deliveryRing',donut)
    track('~deliveryRing',matrix(),0,1,153)
