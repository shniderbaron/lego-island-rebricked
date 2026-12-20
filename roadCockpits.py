"""Driver-facing assemblies. A stud is .3125, the axle runs along X and the road is -Z."""
from math import cos, sin, pi
from pathlib import Path
import os
import numpy as np

from cast import G, matrix, track
from cockpits import _RoundParts
from garageBuggy import _model, _wheels
from motorcycle import _brick
from scenery import Y, Z, aim


WHITE, RED, INK, STEEL = 'fafafa', 'dd1521', '161b23', '8997a6'


def _buggy(kit):
    # The garage loader already assembles split MxCh records. Keep the fenders,
    # bonnet print, original UVs and paint slot exactly as on the built car.
    root = Path(os.getenv('ISLAND_SOURCE','../GameData')).resolve()
    groups, artwork = _model(root / 'LEGO/Scripts/Build/DUNECAR.SI')
    for name, tex, col, pos, normal, uv, ix in groups:
        if 'dbfrfny4' not in name and tex != 'dbfrfn.gif':
            continue
        surface = pos + .0015*normal if tex else pos
        vertices = np.column_stack((surface, normal, uv))
        G['~duneCab'].append((tex or 'garagePaint', bytes.fromhex(col+'ff'),
                            vertices, ix.ravel(), matrix(), artwork.get(tex,(0,0,b''))))
    # Support the full printed tile down to the white nose. Its upper
    # surface follows the original five-degree slope under DBFRFN.
    for i in range(2):
        z = -.793 + (i-.5)*.311
        _brick(kit,WHITE,(0,.847,z),(.624,.147,.311))
    top = _RoundParts()
    _brick(top,WHITE,(0,-.052,0),(.625,.104,.624))
    tilt = matrix(rx=-.087266)[:3,:3]
    for v,ix in top.groups[WHITE]:
        v[:,:3] = v[:,:3] @ tilt + [0,.994,-.791]
        v[:,3:6] = v[:,3:6] @ tilt
        kit.groups[WHITE].append((v,ix))
    _brick(kit, INK, (0,.546,-.320),(.605,.122,1.84))
    _brick(kit, WHITE, (0,.689,-.646),(.618,.174,.91))
    _brick(kit, WHITE, (0,.876,-.342),(.622,.223,.259))
    _brick(kit, WHITE, (0,.973,-.306),(.62,.154,.166))
    kit.cylinder(STEEL,(-.63,.40625,-.739),(.63,.40625,-.739),.064)
    kit.cylinder(WHITE,(0,1.047,-.313),(0,1.061,-.313),.098)
    # Both visible tires use the tread, recesses and hubs from garageBuggy.
    tires = _RoundParts()
    def add(col, p, n, faces):
        if p[0,0] > 0 and p[0,2] < 0:
            v = np.column_stack((p-[.594,.40625,-.739], n, np.zeros((len(n),2))))
            tires.groups[col].append((v,faces.ravel()))
    _wheels(add, True)
    tires.append('~duneTire')


def _handle(kit):
    # Profile sampled on the garage's DBHNDL, with its cross pin as the
    # local origin. The grips sweep toward the driver at the outer ends.
    from walkingRig import _Molding, _unit
    x = np.linspace(-.447, .447, 57)
    arc = np.linspace(0., 2*pi, 49)
    z = .036 + .295*np.maximum(abs(x)-.16,0)
    p = np.column_stack((x,.223+0*x,z))
    axis = _unit(np.gradient(p,axis=0))
    r = np.cos(arc)[:,None]*Y + np.sin(arc)[:,None]*np.cross(axis,Y)[:,None,:]
    shell = _Molding()
    shell.grid(p[:,None]+.06*r,r)
    for j,s in ((0,-1),(-1,1)):
        a = np.linspace(0.,pi/2,10)[:,None,None]
        normal = np.cos(a)*r[j]+s*np.sin(a)*axis[j]
        shell.grid(p[j]+.039*normal+.021*np.cos(a)*r[j],normal)
    kit.groups[RED].append(shell.finish(matrix()))
    for s in (-1,1):
        kit.cylinder(RED, (.111*s,.113,0),(.111*s,.222,.036),.033)
        kit.cylinder(RED, (.065*s,.113,0),(.148*s,.113,0),.043)
    # Leave room to yaw over the console, including the inside
    # knuckle at full lock. The axle sits on a round swivel boss.
    kit.cylinder(STEEL,(-.151,.113,0),(.151,.113,0),.026)
    _brick(kit, WHITE,(0,.123,.033),(.147,.124,.137))


def _cab(kit, ambulance):
    # Reuse the outside vehicle's dimensions after centering on the seat.
    # AMBODY's 2x4 hood starts at x=1.25. TWBODY's one stud windshield
    # shelf ends at z=.6835 relative to the .756 cab centre in roadRescue.
    top = 1.198 if ambulance else 1.104
    _brick(kit, RED, (0,.568,-.375),(1.247,.123,1.745))
    _brick(kit, INK, (0,.636,-.213),(.992,.063,1.24))
    _brick(kit, '334459',(0,.691,.083),(.67,.095,.627))
    for s in (-1,1):
        _brick(kit,WHITE,(s*.595,(top+.63)/2,-.001),(.058,top-.63,1.172))
        _brick(kit,'dce3eb',(s*.499,.858,.056),(.026,.07,.176))
        kit.cylinder(STEEL,(s*.462,.858,.03),(s*.572,.858,.03),.033)
    if ambulance:
        _brick(kit, WHITE,(0,.948,-.9125),(1.25,.5,.625))
        for z in (-.75625,-1.06875):
            for j in range(4):
                kit.stud(WHITE,((j-1.5)*.3125,top,z),.093)
    else:
        _brick(kit,WHITE,(0,.9165,-.726),(1.25,.375,.625))
        for j in range(4):
            kit.stud(WHITE,((j-1.5)*.3125,top,-.883),.093)
        for s in (-1,1):
            _brick(kit, WHITE,(s*.504,.9165,-.3485),(.216,.375,.129))
            kit.stud(WHITE,(s*.504,top,-.394),.093)
    # Slanted instrument carriers bridge the shelf and the four controls.
    # The side pods on the tow truck sit one plate forward of the doors.
    for s in (-1,1):
        for outer in (False,True):
            x = (.484 if outer else .323) if ambulance else (.494 if outer else .321)
            z = -.470 if ambulance else -.245 if outer else -.345
            kit2 = _RoundParts()
            _brick(kit2,WHITE,(0.,0.,-.081),(.159 if ambulance else .171,.199,.162))
            tilt = matrix(rx=-.48)[:3,:3]
            for v, ix in kit2.groups[WHITE]:
                v[:,:3] = v[:,:3] @ tilt + [x*s,top-.103,z]
                v[:,3:6] = v[:,3:6] @ tilt
                kit.groups[WHITE].append((v,ix))
    # Black steering column, fixed shroud, floor and two raised pedal pads.
    _brick(kit,INK,(0,.817,-.47),(.246,.287,.2))
    kit.cylinder(INK,(0,.92,-.506),(0,top-.078,-.427 if ambulance else -.342),.057)
    for s in (-1,1):
        _brick(kit,'485668',(s*.159,.742,-.401),(.125,.125,.095))
        for j in range(3):
            _brick(kit,INK,(s*.159,.708+j*.034,-.347),(.106,.013,.022),.003)


def _wheel(kit):
    # Polar axis is the steering column. Keep a deep centre dish around
    # the working horn, just like the original three-spoke truck wheel.
    kit.turn(INK, np.zeros(3), aim(Z), [(.037*sin(a),.215+.037*cos(a))
             for a in np.linspace(0,2*pi,25)],96)
    for a in (pi, pi*.354,-pi*.354):
        rim = np.array([sin(a),cos(a),0])
        kit.cylinder(INK,.048*rim-.035*Z,.214*rim,.044,.032)
    kit.turn(INK,np.zeros(3),aim(Z),[(-.082,0),(-.082,.074),(-.069,.096),
             (.01,.096),(.018,.09),(.018,.077),(.009,.074),(.009,0)],64)


def _horn(kit):
    kit.turn('323b49',np.zeros(3),aim(Z),[(-.035,0),(-.035,.072),
             (.003,.072),(.008,.068),(.008,0)],56)
    kit.cylinder(RED,(0,0,.008),(0,0,.010),.065)
    kit.cylinder(WHITE,(-.024,0,.012),(.037,0,.012),.006,.026)
    kit.cylinder(INK,(-.033,0,.011),(-.033,0,.016),.018)
    kit.cylinder(INK,(.038,0,.012),(.043,0,.012),.028)


def _radio(kit):
    kit.turn(STEEL,np.zeros(3),aim(Z),[(-.031,0),(-.031,.071),(.002,.071),
             (.009,.064),(.009,0)],56)
    for j,w in enumerate((.069,.094,.111,.094,.069)):
        _brick(kit,INK,(0,.039-.013*j,.009),(w,.007,.005),.002)
    for s in (-1,1):
        kit.cylinder(INK,(.023*s,-.036,.009),(.023*s,-.036,.015),.014)
        kit.cylinder('ffbd10',(.023*s,-.036,.015),(.023*s,-.036,.018),.009)


def register():
    for mode, name, build in [
        (200,'duneCab',_buggy), (201,'duneHandle',_handle), (202,'duneTire',None),
        (203,'medicCab',lambda kit:_cab(kit,True)), (204,'towCab',lambda kit:_cab(kit,False)),
        (205,'truckWheel',_wheel), (206,'dashHorn',_horn), (210,'dashRadio',_radio)
    ]:
        key = '~'+name
        if build:
            kit = _RoundParts()
            build(kit)
            kit.append(key)
        track(key,matrix(),0,1,mode)
