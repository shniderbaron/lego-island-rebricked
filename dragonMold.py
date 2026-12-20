"""Single-color molded castle dragon for the existing haunted race rig.

Profiles follow the side elevation in the supplied photograph. Their common
registration points are the jaw axle and the tip of the flame connector.
The skin has two cheek shells, two jaw shells and a recessed mouth channel.
All dimensions emitted here are in world space, with -Z facing forward.
"""
from math import pi, sin, cos
import numpy as np
from castleKit import Mold, PITCH

BLACK, EDGE, DARK = '181922', '1e1f27', '0c0d12'
WEB, RIB, RIM = 'ff4214d8', 'ff5619ee', 'ff7329ed'
SIDE = (-1, 1)


def _profile(uv):
    """Undo perspective compression toward the tail in the three-quarter view."""
    u, v = np.asarray(uv, float).T
    f = 1.143 + .00234*(u-994) + .00078*np.minimum(u-905, 0)
    f += .00115*np.minimum(u-480, 0)
    return np.column_stack((f, (1068-v)*.002148))


def _unit(v):
    return v/np.maximum(1e-12, np.linalg.norm(v, axis=-1, keepdims=True))


def _xyz(x, q):
    return np.column_stack((np.broadcast_to(x,len(q)), q[:,1], -q[:,0]))


def _corners(profile, radius):
    """Fillet the sketched corners, preserving long straight runs and notches."""
    prev = np.roll(profile, 1, 0)-profile
    nxt = np.roll(profile, -1, 0)-profile
    d = np.minimum(np.linalg.norm(prev,axis=1), np.linalg.norm(nxt,axis=1))
    r = np.minimum(.465*d, radius)
    a, b = _unit(prev)*r[:,None], _unit(nxt)*r[:,None]
    return np.array([p+(1-t)**2*aa+t*t*bb for p,aa,bb in zip(profile,a,b)
                     for t in (0., .25, .5, .75, 1.)])


def _cover(m, color, loops, x, sign):
    """Triangulate a cap with through-holes by even-odd vertical decomposition."""
    p = np.concatenate(loops)
    q = np.concatenate([np.roll(a,-1,axis=0) for a in loops])
    u = np.unique(p[:,0])
    outward = (sign,0.,0.)
    for l,r in zip(u,u[1:]):
        if r-l < 2e-7:
            continue
        mid = (l+r)/2
        ids = (p[:,0]<mid)!=(q[:,0]<mid)
        delta = q[ids]-p[ids]
        if not len(delta):
            continue
        a = p[ids]
        sl = delta[:,1]/delta[:,0]
        y = a[:,1,None] + sl[:,None]*(np.array([l,r])[None,:]-a[:,0,None])
        assert len(y)%2==0
        for low, high in y[np.argsort(y.mean(1))].reshape(-1,2,2):
            if high[0]-low[0]>1e-7:
                m.face(color,[(x,low[0],-l),(x,high[0],-l),(x,high[1],-r)],outward)
            if high[1]-low[1]>1e-7:
                m.face(color,[(x,low[0],-l),(x,high[1],-r),(x,low[1],-r)],outward)


def _strip(m, color, p, q, np_, nq):
    for j in range(len(p)):
        n = [np_[j-1],np_[j],nq[j],nq[j-1]]
        m.face(color,[p[j-1],p[j],q[j],q[j-1]],n[0],n)


def _shell(m, uv, a, b, *, radius=.054, lip=.012, holes=(), color=BLACK):
    """Radiused parting edges with continuous normals into the flat faces."""
    a,b = sorted((a,b))
    lip = min(lip,.46*(b-a))
    contours = [_corners(_profile(uv), radius)]
    phi = np.linspace(0,2*pi,32,endpoint=False)
    for u,v,r in holes:
        contours.append(_profile([(u,v)])+r*np.column_stack((np.cos(phi),np.sin(phi))))
    inset = []
    for i,loop in enumerate(contours):
        h = np.roll(loop,-1,axis=0)
        area = (loop[:,0]*h[:,1]-loop[:,1]*h[:,0]).sum()
        if (area < 0) != (i > 0):
            loop = loop[::-1]
        tangent = _unit(np.roll(loop,-1,axis=0)-loop)
        tangent = _unit(tangent + np.roll(tangent,1,axis=0))
        lateral = np.column_stack((tangent[:,1],-tangent[:,0]))
        outer = _xyz(0,lateral)
        _strip(m,color,_xyz(a+lip,loop),_xyz(b-lip,loop),outer,outer)
        inset.append(loop-lip*lateral)
        for sign,end in [(-1,a),(1,b)]:
            q0 = _xyz(end-sign*lip,loop)
            n0 = outer
            for theta in [pi/6,pi/3,pi/2]:
                q1 = _xyz(end+sign*lip*(sin(theta)-1),loop-lip*(1-cos(theta))*lateral)
                n1 = outer*cos(theta)+np.array([sign*sin(theta),0.,0.])
                _strip(m,color,q0,q1,n0,n1)
                q0,n0 = q1,n1
    _cover(m,color,inset,a,-1)
    _cover(m,color,inset,b,1)


def _round(m, color, path, radii, count=12):
    p = np.array(path,float)
    # Parallel-transport successive section frames so a curved rib never twists.
    t = _unit(np.gradient(p,axis=0))
    ref = np.eye(3)[np.argmin(abs(t[0]))]
    angles = np.linspace(0,2*pi,count,endpoint=False)[:,None]
    rings = []
    for at,d,r in zip(p,t,radii):
        ref = _unit(ref-d*(d@ref))
        n = np.cos(angles)*ref+np.sin(angles)*np.cross(d,ref)
        rings.append(at+n*r)
    rings = np.array(rings)
    n = _unit(np.cross(np.roll(rings,-1,axis=1)-np.roll(rings,1,axis=1), np.gradient(rings,axis=0)))
    for j in range(1,len(rings)):
        _strip(m,color,rings[j-1],rings[j],n[j-1],n[j])
    m.face(color,rings[0],-t[0])
    m.face(color,rings[-1],t[-1])


def _pin(m, color, a, b, radius):
    a,b = np.array(a),np.array(b)
    h = min(.23,(radius*.1)/np.linalg.norm(b-a))
    _round(m,color,[a+(b-a)*d for d in (0,h,1-h,1)],
           [radius*.91,radius,radius,radius*.91],24)


def _head():
    m = Mold()
    # A long blunt snout with a raised nose, a brow and two actual apertures.
    side = [(966,266),(978,237),(1068,233),(1093,201),(1134,199),
            (1164,214),(1211,229),(1347,227),(1367,199),(1404,195),
            (1419,218),(1412,245),(1395,274),(1382,252),(1366,246),
            (1347,251),(1338,276),(1312,256),(1294,266),(1268,263),
            (1239,269),(1193,296),(1162,302),(1132,297),(1108,274),
            (1080,265),(1052,269),(1009,290),(977,291)]
    _shell(m,side,-.219,.219,radius=.038,lip=.007,
           holes=[(1130,241,.043),(1387,221,.024)])
    # Extend the parting line at the bridge, just ahead of the nostril.
    _shell(m,[(976,244),(1058,216),(1101,202),(1134,198),(1127,213),
              (1072,243)],-.21,.21,radius=.025,lip=.004)
    # Raised ridge at the top of the brow.
    _shell(m,[(1079,219),(1116,171),(1156,172),(1187,209),(1226,233),
              (1183,233),(1140,204),(1102,209)],-.077,.077,radius=.029,lip=.008,color=EDGE)
    # Twin fan-shaped crests, swept behind the cheek pivot.
    for s in SIDE:
        base = .218*s
        _shell(m,[(1035,393),(964,361),(845,327),(786,291),(784,273),
                  (813,250),(824,229),(808,196),(818,186),(844,181),
                  (855,169),(846,121),(862,117),(898,135),(924,131),
                  (954,114),(967,123),(946,193),(953,260),(982,325)],
               base,.274*s,lip=.008,radius=.048)
        for line in [[(1020,381),(921,320),(811,282)],
                     [(1020,377),(901,271),(820,194)],
                     [(1016,376),(933,287),(862,127)],
                     [(1015,373),(952,254),(950,126)]]:
            p = _profile(line)
            _round(m,EDGE,_xyz(s*.273,p),[.015,.032,.017])
    _pin(m,BLACK,(-.221,1.742,-1.143),(.221,1.742,-1.143),.054)
    return m


def _jaw():
    m = Mold()
    # Thin forked jaw with the teeth on the underside of the chin.
    side = [(970,284),(1059,301),(1094,326),(1108,364),(1134,379),
            (1174,384),(1212,376),(1246,392),(1261,432),(1291,420),
            (1302,449),(1328,458),(1355,431),(1349,461),(1337,478),
            (1315,481),(1275,507),(1243,518),(1255,477),(1181,490),
            (1198,441),(1145,450),(1150,429),(1066,418),(983,383),(954,328)]
    for s in SIDE:
        _shell(m, side, s*.118,s*.199,radius=.034,lip=.009)
    _shell(m,[(968,314),(1077,341),(1109,385),(1216,411),(1250,433),
              (1301,453),(1334,457),(1352,438),(1342,470),(1302,474),
              (1236,451),(1143,423),(1030,393),(969,357)],
           -.124,.124,lip=.008)
    return m


def _leg(m, s):
    # Single smooth folded thigh, deep undercut at the heel, two splayed toes.
    _shell(m,[(518,683),(538,634),(592,600),(679,580),(779,583),
              (860,616),(920,670),(941,736),(919,793),(883,831),(804,884),
              (776,931),(835,993),(842,1033),(792,1052),(749,1006),
              (691,947),(680,921),(706,893),(742,808),(702,838),
              (620,820),(554,777),(522,731)],.264*s,.554*s,radius=.152,lip=.031)
    toe = [(690,931),(746,905),(814,955),(872,1007),(930,1019),(948,1042),
           (936,1068),(764,1068),(747,1013)]
    for j in [0,1]:
        _shell(m,toe,s*(.268+.167*j),s*(.414+.167*j),radius=.057,lip=.017)
    _shell(m,[(749,989),(795,1022),(808,1068),(685,1068),(705,1042),(757,1036)],
           s*.329,s*.488,radius=.045,lip=.013)


def _arm(m, s):
    # The open end of the hand is a continuous C-shaped clip.
    outline = [(999,675),(1009,647),(1041,633),(1082,643),(1214,699),
               (1273,709),(1308,699),(1379,630),(1423,615),(1462,626),
               (1482,650),(1479,678),(1457,663),(1437,660),(1423,676),
               (1439,691),(1449,702),(1416,710),(1381,708),(1367,721),
               (1363,799),(1330,775),(1320,780),(1296,842),(1281,852),
               (1269,789),(1211,838),(1168,853),(1178,788),(1104,757),
               (1029,722)]
    _pin(m,BLACK,(s*.258,.958,-1.207),(s*.396,.958,-1.207),.092)
    _shell(m,outline,s*.344,s*.462,lip=.011,radius=.030)
    _pin(m,EDGE,(s*.340,.959,-1.21),(s*.474,.959,-1.21),.085)


def wing_pivot(s):
    return (s*.455,.954,-.958)


def _body():
    m = Mold()
    # One continuous breastplate and narrow curved neck. The dark spaces
    # between the raised scales belong to the side wall of this piece.
    torso = [(371,793),(418,760),(460,697),(469,612),(509,610),
             (516,563),(555,561),(562,516),(690,523),(733,558),
             (827,601),(897,607),(958,577),(966,536),(948,496),
             (876,404),(845,373),(866,273),(920,216),(992,202),
             (1036,236),(1014,329),(1002,391),(1057,429),(1115,483),
             (1178,538),(1217,600),(1231,690),(1207,732),(1160,779),
             (1093,818),(1016,841),(938,848),(808,819),(683,804),
             (616,835),(537,900),(483,920),(394,919),(368,894)]
    _shell(m,torso,-.267,.267,radius=.055,lip=.022)
    # Collar and articulated looking scale bands wrap the front edge.
    for poly in [
        [(989,380),(1082,426),(1059,456),(985,412)],
        [(1052,450),(1137,481),(1117,520),(1014,478)],
        [(1115,510),(1193,539),(1171,571),(1053,543)],
        [(1169,566),(1239,597),(1212,639),(1087,584)],
        [(1209,634),(1244,677),(1220,700),(1124,653)],
        [(933,789),(1004,785),(1051,838),(977,858)],
        [(1014,786),(1104,761),(1135,812),(1068,837)],
    ]:
        _shell(m,poly,-.278,.278,radius=.013,lip=.005,color=EDGE)
    # Narrow tip, upswept at the end with a row of rounded black spines.
    _shell(m,[(104,709),(132,697),(180,720),(232,703),(287,719),
              (345,756),(450,770),(466,873),(401,909),(306,872),
              (210,796),(111,765)],-.153,.153,radius=.047,lip=.017)
    for u,v,w in [(125,738,34),(164,739,38),(211,734,45),(255,737,51),
                  (310,759,62),(369,781,69),(425,791,73)]:
        _shell(m,[(u-w*.54,v+11),(u-w*.21,v-w),(u+w*.56,v+6)],
               -.078,.078,radius=.022,lip=.007)
    for u,v,w in [(518,907,45),(554,880,44),(588,854,47),(622,838,43),(658,826,49)]:
        _shell(m,[(u-w*.7,v-15),(u-w*.13,v+18),(u+w*.68,v-48)],
               -.238,.238,radius=.012,lip=.008)
    for s in SIDE:
        _leg(m,s)
        _arm(m,s)
        # The socket's black mounting pin stays on the body as the wing folds.
        x,y,z = wing_pivot(s)
        _pin(m,BLACK,(s*.256,y,z),(s*.482,y,z),.084)
    return m


def _wing(s):
    m = Mold()
    hinge = np.array(wing_pivot(s))
    # A natural rake on the outer fingers preserves the silhouette from in
    # front. Their projected leading edges form the six tips of the fan.
    def point(x, y, z):
        return hinge + (s*x, y, z)
    def fan(u,v):
        return point(.52*u+.51*v+.031,u,v)
    origin = fan(.192,.106)
    tips = np.array([
        fan(.361,.012),
        fan(.955,.286),
        fan(1.070,.943),
        fan(.760,1.269),
        fan(.442,1.116),
        fan(.136,.749),
        fan(.018,.151),
    ])
    # Quadratic scallops on the trailing edge. Each web is a closed shell,
    # with the same curved normal field on opposing sides.
    pulls = (.51,.18,.199,.228,.231,.29)
    normal = _unit(np.array([s,-.52,-.51]))
    for i, (a,b) in enumerate(zip(tips,tips[1:])):
        span = np.linspace(0,1,13)[:,None]
        pull = pulls[i]*2*span*(1-span)
        rim = ((1-span)*a+span*b)*(1-pull)+origin*pull
        _round(m,RIM,rim,[.018]*len(rim),10)
        delta = rim-origin
        u = np.linspace(.034,1.,5)[:,None,None]
        sheet = origin+delta*u+normal*.014*np.sin(pi*span)*u*(1.18-u)
        du = np.gradient(sheet,axis=0)
        dv = np.gradient(sheet,axis=1)
        n = _unit(np.cross(du,dv))
        if n[2,5] @ normal < 0:
            n *= -1
        for sign in SIDE:
            q = sheet + sign*.011*n
            for j in range(len(q)-1):
                for k in range(len(span)-1):
                    ids = ([j,j+1,j+1,j],[k,k,k+1,k+1])
                    m.face(WEB,q[ids],sign*n[j,k],sign*n[ids])
        for j in range(1,len(span)):
            p0,p1 = rim[j-1],rim[j]
            offset = normal*.011
            m.face(WEB,[p0-offset,p1-offset,p1+offset,p0+offset],p0-origin)
    for j,end in enumerate(tips):
        r = .044 if j in (0,1,6) else .034
        _round(m,RIB,[origin,(origin+end)/2,end],[r,.8*r,.023],16)
        _round(m,RIM,[end-.016*normal,end,end+.016*normal],[.014,.022,.014])
    _round(m,RIB,[hinge,origin,tips[0]],[.089,.066,.033],20)
    _pin(m,'ff591b',hinge+(-.014*s,0,0),hinge+(.127*s,0,0),.096)
    _pin(m,'c52a0c',hinge+(.124*s,0,0),hinge+(.133*s,0,0),.051)
    return m


def install(parts):
    """Populate the existing Wyrm, Snout, Jaw and Wing tracks in place."""
    models = {'Wyrm': _body(), 'Snout': _head(), 'Jaw': _jaw()}
    models.update({'Wing'+str(s): _wing(s) for s in SIDE})
    for name, model in models.items():
        rows = []
        for paint,color,verts,indices,identity,texture in model.geometry():
            verts[:,:3] /= PITCH
            assert np.isfinite(verts).all() and indices.max()<len(verts)
            # A narrow curved bevel can twist across the quad diagonal. Keep
            # both triangles facing along their own interpolated normal.
            tri = indices.reshape(-1,3)
            q = verts[tri]
            normal = np.cross(q[:,1,:3]-q[:,0,:3],q[:,2,:3]-q[:,0,:3])
            signed = (q[:,:,3:6].mean(axis=1)*normal).sum(axis=1)
            tri[signed<0] = tri[signed<0,::-1]
            verts,lookup = np.unique(verts,axis=0,return_inverse=True)
            indices = lookup.reshape(-1)[indices].astype('<u4')
            rows.append((paint,color,verts,indices,identity,texture))
        parts['~haunt'+name] = rows

