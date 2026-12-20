"""Small two-prong mast pennant in stud units, bottom of the collar at y."""
from math import pi, sin, cos, sqrt

HEIGHT=1.4


def pennant(m, color, x, y, z, span=3.69):
    # Open bore accepts the .16 radius shaft. Turn every ring independently
    # so the sleeve wall, collar shoulders and circular lips stay distinct.
    profile=[(.184,.0),(.322,.0),(.349,.027),(.349,.34),(.329,.375),
             (.268,.375),(.268,1.372),(.248,HEIGHT),(.189,HEIGHT),
             (.177,1.382),(.177,.016),(.184,.0)]
    ring=[(cos(k*pi/12),sin(k*pi/12)) for k in range(24)]
    for (r,a),(s,b) in zip(profile,profile[1:]):
        span_r=sqrt((b-a)**2+(r-s)**2)
        def normal(u,v):
            return ((b-a)*u/span_r,(r-s)/span_r,(b-a)*v/span_r)
        for k,(u,v) in enumerate(ring):
            h,j=ring[k-1]
            ns=[normal(h,j),normal(h,j),normal(u,v),normal(u,v)]
            m.face(color,[(x+r*h,y+a,z+r*j),(x+s*h,y+b,z+s*j),
                          (x+s*u,y+b,z+s*v),(x+r*u,y+a,z+r*v)],ns[0],ns)

    # Each prong is a thick curved blade. A shared center seam closes the
    # first half, then an eased fork opens towards the two blunt tips.
    run=span-.219
    def section(t,sign):
        bend=3.5*pi*t
        w=.177*sin(bend)
        slope=.177*3.5*pi*cos(bend)/run
        inv=1/sqrt(1+slope*slope)
        fork=max(0.,(t-.462)/.538)
        inner=.372*fork**.57
        outer=.455-.026*fork**2
        # The nose chamfer rounds off the corners on all four sides.
        d=max(0.,(t-.99)*100)*.016
        outer-=d
        inner+=d
        width=.061-.016*t-d
        def place(alt,side):
            return (x+.219+run*t-side*slope*inv*width,
                    y+.871+sign*alt,z+w+side*inv*width)
        return [place(inner,-1),place(outer,-1),place(outer,1),place(inner,1)],(-slope*inv,0,inv)
    for sign in (-1,1):
        steps=[.462*k/16 for k in range(17)]+[.462+.528*k/20 for k in range(1,21)]+[1.]
        a,na=section(0.,sign)
        for t in steps[1:]:
            b,nb=section(t,sign)
            for side,k in ((-1,0),(1,2)):
                ns=[tuple(side*i for i in n) for n in (na,na,nb,nb)]
                m.face(color,[a[k],a[k+1],b[k+1],b[k]],ns[0],ns)
            m.face(color,[a[1],a[2],b[2],b[1]],(0,sign,0))
            if t>.462:m.face(color,[a[0],a[3],b[3],b[0]],(0,-sign,0))
            a,na=b,nb
        m.face(color,a,(1,0,0))


def pair(m,x,y,z,h,pole,top,bottom):
    """Stack the two sleeves and stop the pole just below the upper lip."""
    m.turn(pole,x,z,[(y,.16),(y+h-.14,.16),(y+h-.1,.13)],24)
    pennant(m,top,x,y+h+.16-HEIGHT,z)
    pennant(m,bottom,x,y+h+.16-2*HEIGHT-.012,z)
