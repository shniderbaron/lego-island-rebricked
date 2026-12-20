"""Four-stud jukebox built in the local frame of the original interactive prop."""
from collections import defaultdict
from math import pi, cos, sin, sqrt
import numpy as np


def register():
    from cast import G, matrix

    # In this frame Y is up, and the front of the original jfrnt panel is -Z.
    # Store analytical normals on curves, keeping a hard edge at part boundaries.
    groups = defaultdict(list)
    red, deep = 'e2101b', '99111d'
    wood, black, ink = '663423', '171821', '201518'
    brass, champagne, chrome = 'db9338', 'ffd373', 'b5c2ca'
    step = .3125

    def sheet(color, pos, normal):
        p = np.asarray(pos, float)
        n = np.broadcast_to(normal, p.shape)
        h, w, _ = p.shape
        grid = np.arange(h*w).reshape(h, w)[:-1, :-1]
        ids = (grid[..., None] + [0, 1, w+1, 0, w+1, w]).reshape(-1, 3)
        vertices = np.c_[p.reshape(-1, 3), n.reshape(-1, 3), np.zeros((w*h, 2))]
        a, b, c = vertices[ids].transpose(1, 0, 2)
        faces = np.cross((b-a)[:, :3], (c-a)[:, :3])
        sign = (faces*(a+b+c)[:, 3:6]).sum(1)
        ids[sign < 0] = ids[sign < 0, ::-1]
        groups[color].append((vertices, ids[np.abs(sign) > 1e-10]))

    def brick(c, x, y, w, h, front, back, radius=.012, bevel=.004,
              angle=0, corners=None, detail=3):
        """Flat tile or quarter-round block. Independently radiused corners."""
        ring, norm = [], []
        radii = corners or [radius]*4
        for k, (sx, sy) in enumerate([(1,1), (-1,1), (-1,-1), (1,-1)]):
            r = radii[k]
            for a in np.linspace(k*pi/2, (k+1)*pi/2, detail+1):
                norm.append([cos(a), sin(a), 0])
                ring.append([sx*(w*.5-r)+r*cos(a), sy*(h*.5-r)+r*sin(a), 0])
        tr = np.array([[cos(angle), sin(angle), 0], [-sin(angle), cos(angle), 0], [0,0,1]])
        pts = np.array(ring + ring[:1]) @ tr + [x,y,0]
        n = np.array(norm + norm[:1]) @ tr
        sheet(c, [pts+[0,0,front+bevel], pts+[0,0,back-bevel]], n)
        for z, s in [(front,-1), (back,1)]:
            face = pts-bevel*n + [0,0,z]
            axis = np.broadcast_to([0,0,s], face.shape)
            if bevel:
                sheet(c, [face, pts+[0,0,z-s*bevel]], [axis,n])
            sheet(c, [face, np.full_like(face,[x,y,z])], axis)

    def round_part(c, x, y, z, r, length, vertical=False, bevel=.005):
        sides = 20 if r<.10 else 32
        a = np.linspace(0, 2*pi, sides+1)
        n = np.stack([np.cos(a), np.sin(a), a*0], 1)
        axis = np.broadcast_to([0,0,1], n.shape)
        if vertical:
            n, axis = n[:, [0,2,1]], axis[:, [0,2,1]]
        center = np.array([x,y,z])
        ends = [center+r*n+s*(length/2-bevel)*axis for s in (-1,1)]
        sheet(c, ends, n)
        for side, s in zip(ends, (-1,1)):
            hub = center+s*length/2*axis
            lip = hub+(r-bevel)*n
            if bevel:
                sheet(c, [side,lip], [n,s*axis])
            sheet(c, [lip,hub], s*axis)

    def arch(c, y, r, width, front, back, start=0, end=pi):
        """A beveled arched strip, concentric with the cabinet or speaker."""
        a = np.linspace(start, end, 1+(12 if r<.1 else 32))
        n = np.stack([np.cos(a), np.sin(a), a*0], 1)
        axis = np.broadcast_to([0,0,1], n.shape)
        pts = n*r+[0,y,0]
        b = min(.009, width*.19, (back-front)*.21)
        for z, s in [(front,-1),(back,1)]:
            sheet(c, [pts+z*axis+t*n*(width/2-b) for t in [-1,1]], s*axis)
            for t in [-1,1]:
                edge = pts+z*axis+t*n*width/2
                sheet(c, [edge-s*b*axis,edge-t*b*n], [t*n,s*axis])
        for t in [-1,1]:
            sheet(c, [pts+t*n*width/2+z*axis for z in [front+b, back-b]], t*n)

    # Plinth, inset rear shell and the three separate tiles on the crown.
    for x in [-.47,.47]:
        for z in [-.179,.151]:
            round_part(black,x,.028,z,.091,.056,True)
    brick(black,0,.095,1.248,.105,-.337,.279)
    brick(red,0,.799,1.241,1.302,-.053,.283)
    brick(wood,0,.82,.702,1.341,-.191,-.048)
    brick(ink,0,1.514,.658,.396,-.194,-.029)
    # Recessed speaker vents on the back, visible on the reverse orbit.
    brick(deep,0,.83,.977,1.065,.277,.291)
    for j in range(9):
        brick(ink,0,.449+.095*j,.776,.029,.289,.295,.013,.002,detail=2)
    brick(deep,0,1.628,1.203,.406,-.184,.266,corners=(.284,.284,.018,.018),detail=10)
    brick(red,0,1.697,.618,.527,-.203,.286,.013,.007)
    for sign in (-1,1):
        x = sign*1.5*step
        corner = (.302,.009,.009,.009) if sign>0 else (.009,.302,.009,.009)
        brick(red,x,1.697,.308,.526,-.199,.284,corners=corner,detail=16)
        brick(red,x,.208,.309,.121,-.331,-.032)
        brick(deep,x,.7,.302,1.03,-.177,-.032)
        # Stacked red round bricks separated from the socket by chrome collars.
        for c, lo, hi, r in [(ink,.265,.292,.14), (chrome,.287,.366,.142),
                             (red,.361,.992,.153), (ink,.991,1.003,.134),
                             (chrome,1.003,1.069,.144), (red,1.067,1.226,.153)]:
            round_part(c,x,(lo+hi)*.5,-.184,r,hi-lo,True,min(.007,(hi-lo)*.24))
        brick(red,x,1.257,.309,.358,-.176,-.022)
        brick(red,sign*.542,1.137,.162,.163,-.343,-.16)
        brick(deep,sign*.385,1.236,.127,.321,-.209,-.146)
    # Two curved red fascia bricks separated at the keystone.
    for a in [0,pi/2]:
        arch(red,1.213,.542,.164,-.343,-.133,a+.003,a+pi/2-.003)

    # Oxblood speaker housing, with a recessed black cone and individually
    # clipped diagonal bars. The two rows are offset in depth at intersections.
    brick(wood,0,.560,.620,.808,-.232,-.181,corners=(.01,.01,.309,.309),detail=12)
    brick(ink,0,.551,.511,.714,-.240,-.224,corners=(.01,.01,.255,.255),detail=10)
    radius, cy = .234, .462
    for slope in (-1,1):
        for j in range(-2,4):
            y0 = cy+j*.210
            # Express each diagonal as x=t*slope, y=y0+t.
            if y0+radius < cy:
                continue
            lo = -radius
            if y0+lo < cy:
                d = y0-cy
                lo = (-d-sqrt(2*radius**2-d*d))/2
            hi = min(radius,.875-y0)
            if hi <= lo:
                continue
            t = (lo+hi)*.5
            brick(brass,slope*t,y0+t,sqrt(2)*(hi-lo),.035,-.275+.004*slope,
                  -.241,.006,.004,slope*pi/4,detail=2)
    arch(brass,cy,.237,.042,-.295,-.232,pi,2*pi)
    for x in [-.237,.237]:
        brick(brass,x,.668,.042,.422,-.295,-.232,.007)

    # Button banks sit proud of their black surround, with an inset level meter.
    brick(black,0,.976,.624,.335,-.289,-.188,.016,.008)
    brick(wood,0,.970,.594,.278,-.301,-.28)
    brick(black,0,1.018,.319,.173,-.312,-.293)
    for side in [-1,1]:
        for j in range(5):
            x, y = side*.231, .873+j*.049
            brick(black,x,y,.142,.047,-.316,-.298,.012,.003,detail=2)
            brick('cb8059',x,y,.116,.030,-.322,-.313,.010,.002,detail=2)
            brick(champagne,x-side*.043,y,.013,.014,-.325,-.321,.006,.001,detail=1)
        for j in [0,1]:
            x, y = side*.076,.87+.042*j
            brick(black,x,y,.147,.041,-.315,-.296,.009,.003,detail=2)
            brick('cb8059',x,y,.113,.027,-.32,-.31,.011,.002,detail=2)
    for j, peak in enumerate([4,5,4,3,3,2,4,3,4,3,2,5,4]):
        for k in range(peak):
            c = ('33a538','33a538','78ac12','d99d04','e95a08')[k]
            # Small LED windows printed into the selection tile.
            x,y = (j-6)*.020,.966+k*.023
            sheet('+'+c, [[(x+u,y+v,-.313) for u in (-.008,.008)]
                          for v in (-.009,.009)], [0,0,-1])

    # Record on its spindle, with a coloured spiral eighth note in the centre.
    hub = 1.321
    for c,r,z in [(ink,.176,-.246),(brass,.151,-.272),(black,.141,-.283),
                  (chrome,.130,-.296),(black,.111,-.306)]:
        round_part(c,0,hub,z+.034,r,.068)
    for c, start in [('+ce484e',-pi/2),('+4dab8c',0),('+c4a926',pi/2),('+5584dc',pi)]:
        arch(c,hub,.088,.015,-.309,-.305,start,start+pi/2)
    round_part('+32a866',0,hub-.018,-.307,.038,.01,bevel=.002)
    brick('+32a866',.030,hub+.028,.016,.094,-.312,-.305,.004,.001)
    brick('+32a866',.045,hub+.061,.042,.016,-.313,-.305,.004,.001,angle=-.57)

    # Merge like colours into one draw per plastic finish. dialGlow identifies
    # only the tiny illuminated portions, never the cabinet or the front trim.
    model = []
    for key, pieces in groups.items():
        paint = 'dialGlow' if key.startswith('+') else ''
        vertices, indices, offset = [], [], 0
        for v, f in pieces:
            vertices.append(v)
            indices.append(f.ravel()+offset)
            offset += len(v)
        v = np.concatenate(vertices).astype('<f4')
        idx = np.concatenate(indices).astype('<u4')
        v, remap = np.unique(v,axis=0,return_inverse=True)
        model.append((paint,bytes.fromhex(key.lstrip('+')+'ff'),v,
                      remap.ravel()[idx].astype('<u4'),matrix(),(0,0,b'')))
    G['~dinerJuke'] = model
