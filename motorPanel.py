"""Molded instruments shared by the police bike and the road dashboards."""
from math import atan2, cos, sin

import numpy as np


def register(parts3):
    import scenery
    from cast import matrix, track
    from cockpits import _RoundParts

    # The slope joins the rear of the studded casing on the white fork.
    # Local +X appears on the left in the rider's view. +Y runs uphill,
    # and +Z points out of the dial glass. The origin is the info button.
    mount = matrix(0, .9035, -.188, rx=-atan2(.180, .187))
    mount = matrix(0, .018, .034) @ mount
    white, dark, red = 'f6f8fa', '151d29', 'e11320'
    silver, slate, steel = 'c7d0d7', '38475b', '8797a6'
    pump, yellow = '2c66b4', 'ffd01a'
    bezels = _RoundParts()
    axis = np.array([[1.,0,0], [0,0,1.], [0,-1.,0]])
    def ring(color, x, y, profile):
        bezels.turn(color, [x,y,0], axis, profile, 56)

    def stripe(color, x, y, z, width, height, depth=.0014, angle=0.):
        rot = matrix(rz=angle)[:3,:3]
        scenery.box(color, (x,y,z), (width,height,depth), rot)

    def triangle(color, points, z):
        p = np.array([(x,y,z) for x,y in points])
        if np.cross(p[1]-p[0], p[2]-p[0])[2] < 0:
            p = p[::-1]
        scenery.emit(color, p)

    gauge_y, spacing = -.039, .098
    def panel(*unused):
        # A single solid wedge with a short vertical toe and planar underside.
        section = [(.727,-.278), (.997,-.278), (.810,-.098), (.727,-.098)]
        corners = np.array([[x,y,z,1] for x in (-.154,.154) for y,z in section])
        corners = (corners @ np.linalg.inv(mount))[:,:3]
        for ids in scenery.cube_faces:
            # Perimeter order 0,1,2,3 on the side profile, versus 0,1,3,2 on a cube.
            face = corners[np.array([0,1,3,2,4,5,7,6])[ids]]
            n = np.cross(face[1]-face[0], face[2]-face[0])
            if n @ (face.mean(0)-corners.mean(0)) < 0:
                face = face[::-1]
            scenery.emit(white, face[scenery.triidx])

        for x in (spacing, -spacing):
            bezel(x, gauge_y)
        tank(spacing, gauge_y)
        dial(-spacing, gauge_y)
        info()

    def bezel(x, gauge_y):
        ring(slate,x,gauge_y,[(-.035,.047),(-.031,.0485),(-.027,.0485),(-.026,.047),(-.026,0)])
        ring(steel,x,gauge_y,[(-.027,.046),(-.022,.046),(-.020,.045),(-.019,.042),(-.019,0)])
        ring(silver,x,gauge_y,[(-.020,.041),(-.0175,.041),(-.017,.039),(-.017,0)])

    def tank(spacing, gauge_y):
        # Blue fuel pump with a hose and the original yellow level strip.
        x, y = spacing+.009, gauge_y
        stripe(pump,x,y,-.0158,.026,.043)
        stripe(pump,x,y-.021,-.0156,.034,.006)
        stripe(white,x,y+.009,-.0146,.017,.013)
        stripe(white,x,y-.010,-.0146,.003,.015)
        stripe(pump,x+.019,y+.007,-.0156,.004,.019,angle=-.28)
        stripe(pump,x+.017,y-.007,-.0156,.004,.014,angle=.55)
        stripe(dark,spacing-.020,y,-.0155,.013,.052)

    def dial(spacing, gauge_y):
        # Raised speed scale, redline and forward arrow on the right dial.
        x, y = spacing, gauge_y
        for a,b,color in ((-1.4,.71,white),(.71,1.4,red)):
            for lo,hi in zip(np.linspace(a,b,25)[:-1],np.linspace(a,b,25)[1:]):
                p = np.array([(x-r*sin(u), y+r*cos(u), -.0156)
                              for r,u in ((.021,lo),(.030,lo),(.030,hi),(.021,hi))])
                scenery.emit(color,p[scenery.triidx])
        for j in range(9):
            a = -1.22 + j*2.44/8
            stripe(dark,x-.030*sin(a),y+.030*cos(a),-.0146,.0025,.010 if j%2==0 else .006,angle=a)
        stripe(dark,x+.004,y-.016,-.0155,.041,.006)
        triangle(dark,[(x-.027,y-.016),(x-.013,y-.024),(x-.013,y-.008)],-.0143)
        ring(dark,x,y,[(-.017,.007),(-.005,.007),(-.004,.006),(-.004,0)])

    def info(*unused, plate=True):
        # Center button, with a separate shaped red i above the white face.
        if plate:
            stripe(steel,0,0,-.027,.093,.102,.015)
        ring(dark,0,0,[(-.023,.045),(-.008,.045),(-.004,.043),(-.003,.040),(-.003,0)])
        ring(white,0,0,[(-.004,.040),(-.002,.040),(0,.038),(0,0)])
        ring(red,0,.021,[(-.001,.0085),(.002,.0085),(.003,.0075),(.003,0)])
        stripe(red,0,-.009,.0014,.014,.032,.003)
        stripe(red,.002,.005,.0015,.020,.006,.0035)
        stripe(red,0,-.022,.0015,.025,.006,.0035)

    parts3('patrolPanel',panel)
    bezels.append('~patrolPanel')
    track('~patrolPanel',mount,0,1,178)
    def speed(*unused):
        stripe(red,0,.012,0,.0055,.028,.002)
        triangle(red,[(-.006,.020),(.006,.020),(0,.033)],.0012)
    parts3('patrolNeedle',speed)
    track('~patrolNeedle',matrix(-spacing,gauge_y,-.010) @ mount,0,1,179)
    # The pivot is at the bottom of the slot so the level rises vertically.
    parts3('patrolFuel',lambda *a: stripe(yellow,0,.023,0,.0085,.046,.0018))
    track('~patrolFuel',matrix(spacing-.020,gauge_y-.023,-.013) @ mount,0,1,181)

    # Separate mountings for the truck instrument bricks and buggy slope.
    # Their needles and fuel columns use the same two pivots as the bike.
    for mode, name, draw in [(207,'dashInfo',info), (208,'dashTank',tank), (209,'dashSpeed',dial)]:
        def fixture(*unused):
            if draw == info:
                info(plate=False)
            else:
                bezel(0,0)
                draw(0,0)
        parts3(name,fixture)
        bezels.append('~'+name)
        track('~'+name,matrix(),0,1,mode)
