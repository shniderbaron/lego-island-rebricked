"""Off-track castle cast. Local forward is -Z; a stud is 5/16 world units.

Rigging stays separate from live race actors and their collision boundaries.
Each animation has its own seamless cycle sampled by the race clock.
"""
from math import pi, sin, cos, atan2
import numpy as np

from cast import G, matrix, rest, track, wave
from scenery import (X, Y, Z, I, V, bar, batches, box, cylinder as rod,
                     emit, group, panel, pitch, spindle, stud)


INK, IRON, STEEL = '171922', '38404e', '95a0ae'
RED, GOLD, BONE = 'c41a24', 'ffc224', 'fffbea'
SIDES = (-1, 1)
TAU = 2*pi


def _part(name, build, alpha=255):
    """Separate smooth round moldings from the hard edges of flat plates."""
    key = '~haunt' + name
    if key in G:
        return key
    group(key)
    build()
    for batch in list(batches):
        if batch[0] != key:
            continue
        p = np.concatenate(batches.pop(batch)).reshape(-1, 3, 3)
        n = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
        good = np.linalg.norm(n, axis=1) > 1e-10
        p, n = p[good], n[good]
        n /= np.linalg.norm(n, axis=1)[:, None]
        # Average distinct adjacent directions, so the diagonal splitting
        # a quad cannot bias the highlights on a round bar or helmet.
        dirs = np.repeat(n, 3, axis=0)
        pos = p.reshape(-1, 3)
        weld = {}
        for x, d in zip(pos.round(6), dirs.round(6)):
            weld.setdefault(tuple(x), set()).add(tuple(d))
        for j, x in enumerate(pos.round(6)):
            fan = np.array(list(weld[tuple(x)]))
            dirs[j] = fan[fan @ dirs[j] > .79].sum(0)
        dirs /= np.linalg.norm(dirs, axis=1)[:, None]
        v = np.column_stack((pos, dirs, np.zeros((len(pos), 2))))
        v, ix = np.unique(v.round(6).astype('<f4'), axis=0, return_inverse=True)
        color = bytes.fromhex(batch[2]) + bytes((alpha,))
        G[key].append(('', color, v, ix.ravel(), np.eye(4), (0, 0, b'')))
    return key


def _loop(name, matrices, seconds, mode=745):
    track('~haunt'+name, matrices, 0, seconds, mode)


def _pivot(p, **rotation):
    return matrix(*-V(p)) @ matrix(*p, **rotation)


def _sections(color, spans):
    """Cross sections along Z, ordered from nose to tail (z, low, high, half-width)."""
    rings = [V([(-w,a,z), (w,a,z), (w,b,z), (-w,b,z)]) for z,a,b,w in spans]
    panel(color, *rings[0][::-1])
    panel(color, *rings[-1])
    for a,b in zip(rings, rings[1:]):
        for i in range(4):
            panel(color, a[i-1], a[i], b[i], b[i-1])


def _line(color, points, radii, n=12):
    for a,b,r,s in zip(points, points[1:], radii, radii[1:]):
        rod(color, a, b, r, s, N=n)


def _eye(x, y, w, h, rx=.193, rz=.193):
    # Project the print around a cylindrical or elliptical face. Subdivide
    # into vertical spans so the center never sinks through the forehead.
    def vertex(a, sign):
        u = x+w*cos(a)
        return (u, y+sign*h*sin(a), -rz*(1-(u/rx)**2)**.5-.004)
    arc = np.linspace(0,pi,13)
    for a,b in zip(arc,arc[1:]):
        panel(INK, vertex(a,-1),vertex(b,-1),vertex(b,1),vertex(a,1))


def _patrols():
    import skeletonMold as bone
    for name, shape in [('Ribs',bone.torso), ('Skull',bone.skull),
                        ('Shin',bone.leg), ('Arm',bone.arm)]:
        _part(name, shape)
    # Narrow elliptical patrols parallel to the berm. The local Z axis
    # is the long dimension. Even the outstretched limbs stay off the lane.
    for index,(x,z,yaw,y) in enumerate([(-478.9,255,-.57,-16.32),
                                         (-755.8,292.5,.138,-16.312),
                                         (-781.6,319,.052,-16.312)]):
        root = matrix(x,y,z,yaw)
        seconds = 8.4+.47*index
        t = np.linspace(0,TAU,241) + 1.83*index
        # Equal distance between samples around the curved ends avoids
        # running in place during a turn.
        a = np.linspace(0,TAU,1001)
        path = np.stack((.54*np.cos(a),1.76*np.sin(a)), axis=1)
        length = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        turn = np.interp((t/TAU)%1*length[-1], length, a)
        stride = 11*t
        bases = [matrix(.54*cos(u), -.014*sin(v)**2, 1.76*sin(u),
                       atan2(-.54*sin(u), -1.76*cos(u))) @ root for u,v in zip(turn,stride)]
        _loop('Ribs', bases, seconds)
        _loop('Skull', [_pivot((0,1.06,0), yaw=.5*sin(3*u), rx=.08*cos(2*v)) @ m
                        for u,v,m in zip(t,stride,bases)], seconds)
        for s in SIDES:
            _loop('Shin', [_pivot((0,.445,0), rx=s*.391*sin(v)) @ matrix(x=s*.133) @ m
                           for v,m in zip(stride,bases)], seconds)
            _loop('Arm', [matrix(s*.303,.982,0,rx=.085-.434*s*sin(v-.1),rz=s*.19) @ m
                          for v,m in zip(stride,bases)], seconds)


def _ghosts():
    from spiritMold import ghost
    _part('Shade',ghost,248)
    for j,(x,z,yaw) in enumerate([(-507,297,-.38),(-714,312,2.01),
                                  (-781,341,-1.29),(-764,399,-.84)]):
        seq = [matrix(.83*sin(t),1.18+.41*sin(2*t),.3*sin(t*3),yaw=.35*cos(t),
                      rz=.13*cos(t*3)) @ matrix(x,-16.312,z,yaw)
               for t in np.linspace(0,TAU,121)+j*1.4]
        _loop('Shade', seq, 5.3+j*.24, 746)

    # Sight lines face the incoming driver. The narrow entry and exit
    # shafts have no dirt verge, so keep those two up by the wall lights,
    # well above car height even at the low point of the float.
    verges = [
        # x, hem height, z, yaw, cycle seconds
        (-92,  -5.05,  -.8,  1.91, 5.72),  # first drop
        (-340, -8.92,  109,  1.56, 6.45),  # beyond the first pizza run
        (-519,-14.32,  248,  1.35, 5.05),  # outer keep
        (-670,-12.84,  333,  1.00, 6.04),  # far side of the bridge
        (-692,-16.41,  374, -2.12, 5.47),  # returning S bend
        (-645,-35.98,  140,  1.32, 6.31),  # second cavern
        (-545,-35.90,   89, -1.08, 5.86),  # bend before the late pizzas
        (-98,   2.11,  -29, -1.25, 5.26),  # exit ramp
    ]
    for j,(x,y,z,yaw,seconds) in enumerate(verges):
        anchor = matrix(x,y,z,yaw)
        seq = [matrix(.33*sin(2*t), .39*sin(2*t+.7), .81*sin(t),
                      yaw=.28*cos(t), rx=.08*sin(2*t), rz=.14*cos(2*t)) @ anchor
               for t in np.linspace(0,TAU,121)+j*2.4]
        _loop('Shade', seq, seconds, 746)


def _rig_part(j, color):
    """Retain the game's shoulder pivots, clip hands and socketed legs."""
    for _,_,v,ix,_,_ in G[f'@00_{j:02}']:
        points = v[:,:3] @ _rig[j,:3,:3] + _rig[j,3,:3]
        emit(color, points[ix.ravel()])


_rig = rest.copy()
for _arm in (0,1):
    wave(_rig,_arm,1.42)


def _armor(trim):
    for j in (0,2,4,5,6,7,8,9):
        _rig_part(j, trim if j in (4,5,8,9) else INK if j in (2,6,7) else IRON)
    # A rolled gorget and stepped silver breastplate over the native shirt.
    spindle(IRON, V((0,0,0)), I,
            [(1.027,.19),(1.054,.244),(1.103,.206),(1.111,.159),(1.111,0)],24)
    for s in SIDES:
        rod(STEEL, (s*.208,1.012,.021), (s*.344,.987,.021), .131,.108,N=18)
        chest = [(0,.675,-.189),(0,1.056,-.203),
                 (.216*s,1.056,-.139),(.247*s,.675,-.14)]
        panel(STEEL,*chest[::s])
        for k in range(3):
            y = .701+.08*k
            bar(IRON, (0,y,-.202), (s*.226,y+.045,-.153),.019)
    box(INK, (0,.641,-.147), (.559,.086,.061))
    box(GOLD, (0,.641,-.187), (.126,.077,.019))
    box(IRON, (0,.641,-.199), (.074,.041,.014))
    # Ground the lance inside the raised left hand (not beside the figure).
    rod('76402b', (-.37,.014,-.402), (-.37,1.982,-.402), .049,N=16)
    rod(STEEL, (-.37,1.837,-.402), (-.37,1.949,-.402), .07,N=16)
    _line(STEEL, [(-.37,1.948,-.402),(-.37,2.047,-.402),(-.37,2.336,-.402)],
          [.04,.107,.005], 6)
    box(INK,(.365,.867,-.435),(.101,.25,.201))
    from batShield import carried
    carried(emit)


def _helm():
    spindle(GOLD, V((0,0,0)), I, [(1.092,.114),(1.122,.192),(1.415,.192),
                                       (1.445,.154),(1.448,0)],24)
    # Open sight slit, nasal guard, cheek pieces and red plume.
    spindle(INK, V((0,0,0)), I, [(1.363,.16),(1.36,.238),(1.38,.237),
              (1.463,.21),(1.527,.165),(1.571,.088),(1.579,.063),(1.579,0)],24)
    for s in SIDES:
        _eye(s*.076,1.298,.024,.028)
        bar(INK,(s*.04,1.318,-.193),(s*.099,1.344,-.166),.018)
        rod(INK,(s*.182,1.127,.009),(s*.166,1.412,0),.073,.082,N=14)
        rod(IRON,(s*.187,1.327,0),(s*.25,1.327,0),.058,N=16)
    box(INK,(0,1.286,-.212),(.049,.172,.052))
    spindle(INK,V((0,0,0)),I,[(1.123,.172),(1.132,.222),(1.242,.226),
                                     (1.242,.191)],24)
    for x in (-.1,-.05,0,.05,.1):
        box(IRON,(x,1.188,-.225+2.3*x*x),(.023,.064,.014))
    rod(IRON,(0,1.56,0),(0,1.645,0),.064,N=14)
    for offset in (0,.066):
        _line(RED,[(0,1.628,0),(0,1.726,.064),(0,1.736-offset,.24),
                   (0,1.662-1.8*offset,.349)], [.042,.062,.043,.004])


def _knights():
    _part('Knight',lambda:_armor('a61c22'))
    _part('Sentinel',lambda:_armor('2b303c'))
    import batLord
    _part('Helm',_helm)
    _part('Count',batLord.court)
    _part('BatHelm',batLord.helm)
    for j,(x,y,z,yaw) in enumerate([(-583,-15.163,310.9,2.265),(-720.6,-16.312,289,-2.24),
                                    (-751.4,-16.313,375.9,-2.06),(-747,-16.316,216,2.5),
                                    (-727,-16.337,335.29,.93)]):
        root = matrix(x,y,z,yaw)
        _loop('Count' if j in (2,4) else 'Knight' if j%2 == 0 else 'Sentinel',root,1)
        seq = [_pivot((0,1.087,0), yaw=.59*sin(a),rx=.045*sin(3*a)) @ root
               for a in np.linspace(0,TAU,91)+j*.94]
        _loop('BatHelm' if j in (2,4) else 'Helm',seq,4.3+.16*j)


def _horse():
    import horseMold
    _part('Bay',horseMold.body)
    _part('Bridle',horseMold.head)
    root = matrix(-729.1,-16.342,335.42,1.14)
    _loop('Bay',root,1)
    seq = [_pivot((0,1.118,-.681),rx=-.086+.12*sin(a),yaw=.076*sin(2*a)) @ root
           for a in np.linspace(0,TAU,83)]
    _loop('Bridle',seq,3.7)


def _breath():
    # Same rigid insert as the torches. The clip is the pivot at the mouth.
    import castleKit
    key='~hauntBlaze'
    G[key]=[]
    for name,c,v,ix,tr,tex in castleKit.flame().geometry():
        orient=matrix(rx=-pi/2,rz=pi/2)[:3,:3]
        v[:,:3]=(v[:,:3]+[0,1.79*castleKit.PITCH,0]) @ orient
        v[:,3:6]=v[:,3:6] @ orient
        G[key].append((name,c,v,ix,tr,tex))


def _dragon():
    from dragonMold import install, wing_pivot
    install(G)
    _breath()
    root = matrix(-757.9,-16.313,280,2.219)
    phases = np.linspace(0,TAU,145)
    seconds = 5.4
    _loop('Wyrm',root,1)
    heads, jaws, fire = [], [], []
    for a in phases:
        gust = (.5+.5*sin(2*a))**2
        head = _pivot((0,1.873,-.977),yaw=.187*sin(a),rx=.054*sin(2*a)+.018) @ root
        heads.append(head)
        jaws.append(_pivot((0,1.742,-1.143),rx=.109-.181*gust) @ head)
        flame = matrix(0,1.633,-1.716,rx=-.038+.069*sin(8*a),
                       rz=.124*sin(7*a)) @ head
        fire.append(flame)
    _loop('Snout',heads,seconds)
    _loop('Jaw',jaws,seconds)
    _loop('Blaze',fire,seconds,747)
    for s in SIDES:
        name = 'Wing'+str(s)
        seq = [_pivot(wing_pivot(s),rz=s*(.064+.267*sin(3*a)),
                      yaw=s*.117*sin(3*a+.81)) @ root for a in phases]
        _loop(name,seq,seconds,748)


def register():
    _patrols()
    _ghosts()
    _horse()
    _knights()
    _dragon()
