"""Moulded 1x4 and quadrant balustrades in the interior camera's lens."""
from bisect import bisect_right
from math import cos,sin,pi,exp,hypot,log


def fence(m,path,ground,red,curved=False):
    """path(t) gives the surveyed (x, crown y, foot y) at 0 <= t <= 1.

    Space posts by *physical* length. Sweep both plates in the floor plane
    so the bottom and both edges stay seated as the camera moves.
    """
    def sample(t):
        x,y,b=path(t)
        d=exp(-ground(b)/680)
        return (x-320)*d,680*d,(b-y)*d
    samples=[sample(j/128) for j in range(129)]
    lengths=[0.]
    for a,b in zip(samples,samples[1:]):
        lengths.append(lengths[-1]+hypot(a[0]-b[0],a[1]-b[1]))
    length=lengths[-1]
    n=5 if curved else 4
    count=max(1,round(length/(n*sum(p[2] for p in samples)/129/2.38)))
    pitch=length/(n*count)
    half=.485*pitch
    def locate(s):
        j=max(0,min(127,bisect_right(lengths,s)-1))
        return sample((j+(s-lengths[j])/(lengths[j+1]-lengths[j]))/128)

    # A plane seen through this lens has y*d linear in camera depth d.
    d0,d1=[exp(-ground(y)/680) for y in (350,440)]
    slope=(154*d0-244*d1)/(680*(d1-d0))
    def project(x,d,h):
        y=-154*d0+(d-680*d0)*slope+h
        return 320+680*x/d,196-680*y/d,-680*log(d/680)
    bevel=.037*pitch
    def section(s,upper):
        x,d,H=locate(s)
        a,b=locate(max(0,s-.5)),locate(min(length,s+.5))
        dx,dz=b[0]-a[0],b[1]-a[1]
        w=hypot(dx,dz)
        left,right=(H-.18*pitch,H) if upper else (-.1,.32*pitch)
        def corner(q,t):return project(x+q*dz/w,d-q*dx/w,t)
        return [corner(q,h) for q,h in
            ((-half+bevel,left),(half-bevel,left),(half,left+bevel),(half,right-bevel),
             (half-bevel,right),(-half+bevel,right),(-half,right-bevel),(-half,left+bevel))]
    angles=[(cos(j*pi/10),sin(j*pi/10)) for j in range(20)]
    def lathe(x,d,profile):
        # The final return ring is inside the hollow stud. Use independent
        # radial normals at the mould seam to keep the top lip sharp.
        old=None
        for r,h in profile:
            new=[project(x+pitch*r*c,d+pitch*r*s,h) for c,s in angles]
            if old:
                dr,dh=pitch*(r-pr),h-ph
                w=hypot(dr,dh)
                ns=[(dh*c/w,-dr/w,dh*s/w) for c,s in angles]
                for j in range(len(angles)):
                    m.poly([old[j-1],old[j],new[j],new[j-1]],red,0,
                           [ns[j-1],ns[j],ns[j],ns[j-1]])
            old,pr,ph=new,r,h
    for k in range(count):
        for upper in (False,True):
            steps=n*6 if curved else n
            for j in range(steps+1):
                s=(k*n+.012+(n-.024)*j/steps)*pitch
                new=section(s,upper)
                if j==0 or j==steps:m.poly(new,red)
                if j:
                    for i in range(8):m.poly([old[i-1],old[i],new[i],new[i-1]],red)
                old=new
        for j in range(n):
            x,d,h=locate((k*n+j+.5)*pitch)
            lathe(x,d,[(.29,.29*pitch),(.29,.45*pitch),(.26,.49*pitch),
                       (.206,.49*pitch),(.19,.51*pitch),(.19,h-.105*pitch)])
            through=j in (0,n-1) or (curved and j==2)
            height=(.208 if through else .035)*pitch
            lathe(x,d,[(.30 if through else .224,h-.095*pitch),
                       (.30 if through else .224,h+height-.017*pitch),
                       (.282 if through else .207,h+height),(.18,h+height),
                       (.166,h+height-.015*pitch),(.166,h-.07*pitch)])
            # Dark red floor of the moulding, visible only through the bore.
            m.poly([project(x+.165*pitch*c,d+.165*pitch*s,h+.012*pitch)
                    for c,s in angles],'710f16')
