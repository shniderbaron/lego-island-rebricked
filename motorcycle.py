"""Police bike in motobk coordinates. X is the axle, -Z is forward."""
from math import pi, sin, cos

import numpy as np

from cast import G, matrix, track
from cockpits import _RoundParts
from scenery import aim, X, Y, Z
from walkingRig import _Molding, _unit


WHITE = 'fafafa'
BLACK = '161a22'
RUBBER = '10131a'
STEEL = 'a8b2bd'
FRONT, REAR, RADIUS = -.806, .642, .269


def _brick(kit, color, center, size, radius=.006):
    """Small rolling edge all the way around each rectangular molding."""
    shell = _Molding()
    half = np.array(size) * .5
    core = half - radius
    for axis in range(3):
        a, b = (axis+1) % 3, (axis+2) % 3
        def cuts(i):
            end = np.linspace(core[i], half[i], 4)
            return np.r_[-end[::-1], end]
        q = np.zeros((8, 8, 3))
        q[:,:,a], q[:,:,b] = np.meshgrid(cuts(a), cuts(b))
        for side in (-1,1):
            q[:,:,axis] = half[axis] * side
            base = np.clip(q, -core, core)
            normals = _unit(q - base)
            shell.grid(center + base + radius*normals, normals)
    kit.groups[color].append(shell.finish(matrix()))


def _handles(kit):
    # Flatten just the middle of the bend. At the grips the tangent is
    # exactly the handle pitch used for the wrist sockets in Riding.inl.
    line = np.linspace(-.483, .483, 49)
    angle = np.linspace(0., 2*pi, 49)
    curve = np.maximum(abs(line), .12)
    curve[abs(line)<.12] = .06 + line[abs(line)<.12]**2/.24
    spine = np.stack((line, 1.136+line*0, -.295+(curve-.42)*np.tan(.1831)), axis=1)
    tangent = _unit(np.gradient(spine,axis=0))
    radial = (np.cos(angle)[:,None]*Y +
              np.sin(angle)[:,None]*np.cross(tangent,Y)[:,None,:])
    shell = _Molding()
    shell.grid(spine[:,None,:]+.061*radial, radial)
    for index, sign in ((0,-1),(-1,1)):
        a = np.linspace(0., pi/2, 11)[:,None,None]
        normals = np.cos(a)*radial[index] + np.sin(a)*tangent[index]*sign
        shell.grid(spine[index]+.026*normals+.035*np.cos(a)*radial[index], normals)
    kit.groups[BLACK].append(shell.finish(matrix()))


def _fork(kit):
    _handles(kit)
    # Crossbar socket ahead of the top stud. The sloped instrument brick
    # abuts the rear of this piece at z=-.278 and steers on the same pivot.
    _brick(kit, WHITE, (0,1.026,-.499), (.156,.062,.048))
    _brick(kit, WHITE, (0,1.080,-.447), (.156,.050,.148), .009)
    _brick(kit, WHITE, (0,.875,-.403), (.308,.244,.250), .009)
    kit.stud(WHITE, (0,.997,-.377), .095, N=64)
    # Raked head and paired fork legs leave clearance on both sides of the
    # front tire. The raised white axle caps stay on the fork as it turns.
    kit.cylinder(WHITE, (-.177,.764,-.533), (.177,.764,-.533), .094)
    for side in (-1,1):
        axle = np.array([side*.172,RADIUS,FRONT])
        shoulder = np.array([side*.172,.789,-.515])
        kit.cylinder(WHITE, axle, shoulder, .045, .044)
        kit.cylinder(WHITE, axle, .37*axle+.63*shoulder, .049)
        kit.turn(WHITE, axle, aim(X*side), [
            (-.044,0),(-.044,.079),(-.039,.091),(-.031,.095),
            (.027,.095),(.037,.091),(.043,.082),(.043,.053),
            (.038,.050),(.038,0)], 48)
    # Aim the lamp at the road. The lens and its raised center sit below
    # the black bar as viewed from the saddle.
    p = np.array([0.,.813,-.494])
    beam = aim(-Z-.18*Y)
    kit.turn(WHITE, p, beam, [
        (0.,0.),(0.,.087),(.054,.143),(.071,.154),(.089,.154),
        (.102,.148),(.111,.137),(.111,.117),(.163,.117),
        (.167,.112),(.167,0.)], 64)
    kit.turn('fdf4cd', p, beam, [
        (.164,0.),(.164,.146),(.169,.153),(.194,.153),(.202,.145),
        (.202,.102),(.207,.096),(.255,.096),(.261,.09),(.263,0.)],64)


def _frame(kit, name):
    # Step-through web of the one-piece chassis. The narrow central spine
    # fits the gap between the original minifigure's two legs.
    kit.cylinder(WHITE, (0,.68,-.492), (0,.793,-.448), .093)
    kit.cylinder(WHITE, (0,.723,-.454), (0,.297,-.240), .089)
    _brick(kit, WHITE, (0,.482,-.254), (.193,.426,.177), .025)
    _brick(kit, WHITE, (0,.608,-.373), (.221,.206,.203), .020)
    _brick(kit, WHITE, (0,.393,.051), (.032,.368,.596), .006)
    # Curved saddle between the tank and the two-stud rear carrier.
    a = np.linspace(-.79,1.12,33)
    y = np.r_[.712,.72,.721,.821-.148*np.cos(a)]
    z = np.r_[-.24,-.170,-.088,.123+.25*np.sin(a)]
    p = np.column_stack((y*0,y,z))
    shell = _Molding()
    n = _unit(np.cross(np.gradient(p,axis=0),X))
    shell.grid([p-.015*X,p+.015*X], n)
    for side in (-1,1):
        edge = p + .015*X*side
        shell.grid([edge, edge - (y-.56)[:,None]*Y], X*side)
    kit.groups[WHITE].append(shell.finish(matrix()))
    # Tall white panniers around a real wheel well, two parallel exhausts
    # with hollow outlets, and the original side print from the local game.
    for side in (-1,1):
        _brick(kit, WHITE, (.226*side,.5625,.638), (.173,.3125,.625))
        hub = np.array([.174*side,RADIUS,REAR])
        kit.cylinder(WHITE, hub, hub-.23*Z+.199*Y, .049)
        kit.cylinder(WHITE, hub-.045*side*X, hub+.042*side*X, .086)
        pipe = np.array([.205*side,.159,-.171])
        port = pipe-.181*Z+.307*Y
        kit.cylinder(WHITE, pipe, port, .064)
        kit.cylinder(WHITE, port, port-.164*side*X, .064)
        kit.turn(WHITE,port,aim(side*X),[(.064*sin(a),.064*cos(a))
                    for a in np.linspace(-pi/2,pi/2,17)],32)
        kit.cylinder(WHITE, pipe, pipe-.195*side*X, .063)
        kit.turn(WHITE, pipe, aim(Z), [
            (-.062,0.),(-.057,.029),(-.044,.046),(-.031,.058),
            (-.014,.064),(.959,.064),(.972,.061),(.978,.054),
            (.978,.043),(.972,.041),(.93,.041),(.93,0.)], 40)
        kit.cylinder(BLACK, pipe+.928*Z, pipe+.935*Z,.042)
    _brick(kit, WHITE, (0,.641,.638), (.308,.154,.620))
    for paint, color, v, ix, _, image in G.get('motobk', ()):
        if paint == 'polwhi01.gif':
            decal = v.copy()
            decal[:,0] = .313 * np.sign(v[:,0])
            decal[:,1] = .5625 + (v[:,1]-.5625)*.95
            decal[:,2] = .638 + (v[:,2]-.638)*.974
            G[name].append((paint, color, decal, ix, matrix(), image))
    # Red tail lens, blue beacon and the ball-tipped radio antenna.
    _brick(kit,'cb1022',(0,.613,.995),(.307,.194,.109),.009)
    kit.turn('104bbd',(0,.716,.796),np.eye(3),[
        (0,.119),(.091,.119),(.091,.152),(.132,.152),
        (.135,.147),(.135,.095),(.186,.095),(.191,.09),(.191,0.)],48)
    kit.turn(WHITE,(0,.718,.467),np.eye(3),[
        (0,.112),(.109,.112),(.146,.106),(.177,.089),(.197,.067),
        (.215,.034),(.219,0.)],48)
    tip = np.array([0.,1.374,.781])
    kit.cylinder(BLACK,(0,.883,.467),tip,.025)
    kit.turn(BLACK,tip,np.eye(3),[(.049*sin(a),.049*cos(a))
                                for a in np.linspace(-pi/2,pi/2,17)],32)


def _wheel(kit):
    # Recess the tread in the original .269 radius envelope. The two wheels
    # share this mesh, each spinning in its own local hub space.
    half = [(0.,RADIUS),(.028,.269),(.033,.264),(.038,.264),(.042,.268),
            (.070,.267),(.086,.263),(.097,.254),(.103,.239),(.105,.211),
            (.105,.163),(.104,.155),(.101,.151),(.094,.149)]
    kit.turn(RUBBER,(0.,0.,0.),aim(X),
             [(-a,b) for a,b in reversed(half)] + half[1:], 80)
    kit.cylinder(STEEL,-.13*X,.13*X,.061)
    for s in (-1,1):
        kit.turn(WHITE,(0.,0.,0.),aim(s*X),[
            (-.001,.140),(-.001,.153),(.099,.153),(.106,.148),
            (.108,.141),(.105,.132),(.091,.126),(.091,.065),
            (.107,.065),(.107,.059),(.087,.059),(.087,.140),(-.001,.140)],64)
        for a in np.arange(6)*pi/3:
            p = .097*(cos(a)*Y+sin(a)*Z)
            kit.cylinder(BLACK,p+.090*s*X,p+.092*s*X,.017,N=16)


def register():
    kit = _RoundParts()
    _frame(kit, '~motorFrame')
    kit.append('~motorFrame')
    track('~motorFrame',matrix(),0,1,175)
    _fork(kit)
    kit.append('~motorFork')
    track('~motorFork',matrix(),0,1,176)
    _wheel(kit)
    kit.append('~motorTire')
    for z in (FRONT,REAR):
        track('~motorTire',matrix(0,RADIUS,z),0,1,177)
