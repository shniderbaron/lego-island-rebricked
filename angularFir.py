"""Square-crowned fir with staggered, square-ended slope bricks."""
from math import pi
import numpy as np


def model():
    """Unindexed triangles. The base is at the origin and the stud ends at 2.56."""
    pieces = []

    def shell(rings):
        # In plan, increasing angle follows X toward Z. This keeps the broad
        # panels flat while giving every exposed corner a narrow mould bevel.
        rings = np.array(rings)
        n = len(rings[0])
        faces = []
        for a, b in zip(rings, rings[1:]):
            c, d = np.roll(b,-1,axis=0), np.roll(a,-1,axis=0)
            faces.extend([np.stack((a,b,c),1), np.stack((a,c,d),1)])
        for cap in (rings[0], rings[-1,::-1]):
            faces.append(np.stack((np.repeat(cap[None,0], n-2, 0),cap[1:-1],cap[2:]),1))
        pieces.append(np.concatenate(faces).reshape(-1,3))

    def ring(x0, x1, z0, z1, y, rad=.007, grade=0.):
        xz = [(x0+rad,z0), (x1-rad,z0), (x1,z0+rad), (x1,z1-rad),
              (x1-rad,z1), (x0+rad,z1), (x0,z1-rad), (x0,z0+rad)]
        return [(x,y+grade*(z1-z),z) for x,z in xz]

    def square(w,y):
        return ring(-w,w,-w,w,y)

    shell([square(.224,0),square(.230,.006),square(.230,1.858),square(.224,1.864)])

    # Each row wraps the trunk in a pinwheel. Moving the next row to the
    # neighbouring stud exposes the independent tips from every direction.
    for j,(reach,tip) in enumerate(((.413,1.61),(.459,1.603),(.513,1.306),
                                    (.564,1.052),(.608,.790),(.640,.560),
                                    (.659,.346),(.681,.150))):
        left, right = (.002,.229) if j%2==1 else (-.229,-.002)
        def layer(inset,h,slope):
            return ring(left+inset,right-inset,.196+inset,reach-inset,
                        tip+h+slope*inset,.006,slope)
        under = (.0,.0,.02,.03,.064,.131,.196,.242)[j]
        shell([layer(.005,0.,under),layer(0.,.005,under),
               layer(0.,.063,.76),layer(.005,.068,.76)])
        blade = pieces[-1]
        for a in (pi/2,pi,3*pi/2):
            c,s = np.cos(a),np.sin(a)
            pieces.append(blade @ np.array([[c,0,-s],[0,1,0],[s,0,c]]))

    # A short straight skirt terminates the crown before the tapered panels.
    shell([square(.224,1.863),square(.232,1.871),square(.232,1.936),
           square(.114,2.499),square(.108,2.504)])
    theta = np.arange(28)*2*pi/28
    shell([np.column_stack((r*np.cos(theta),np.full_like(theta,h),r*np.sin(theta)))
           for h,r in ((2.501,.073),(2.552,.073),(2.558,.070),(2.560,.065))])
    return np.concatenate(pieces)
