"""Information Center lobby. The original presenters own portraits and buttons.

Coordinates shared by INFOMAIN Background_Bitmap (39) and BackgroundRed (45).
The geometry is built in the disc lens so the whole wall map stays clickable.
"""
from math import cos, sin, pi, log1p, expm1


def build(m,background=False):
    box, poly, post = m.block, m.poly, m.post
    line, disc, stud = m.line, m.disc, m.stud
    white, ivory, cool = 'fffef3', 'eeeade', 'dfe5e9'
    black, steel, silver = '111b29', '4e6072', 'a6b8c6'
    red, scarlet, darkred = 'de141c', 'f71f18', '8b1016'
    navy, blue, sky = '04237e', '064ad7', '2189ea'
    amber, yellow = 'df9000', 'ffcb12'

    def ground(y):
        # Reciprocal depth in Kit's projected lens. Keep the roundel on
        # the actual floor plane all the way to the edge of the frame.
        return 680.*log1p(expm1(270./680.)*(y-315.)/165.)

    def floor_pt(x,y,d=0):
        return x,y,ground(y)+d

    # The side walls recede toward the map. Join their lower courses to
    # the steps on each side of the dais and its top to the steel soffit.
    # Closed canopy, beyond the capitals. One ceiling height across the whole plan.
    poly([(100,0,-3),(540,0,-3),(540,320,-3),(100,320,-3)],'677584',mat=4)
    poly([(-280,23,-4),(920,23,-4),(920,23,292),(-280,23,292)],'596776',mat=5)
    # Maintain the continuous floor under both angled wings.
    poly([floor_pt(-224,315),floor_pt(864,315),floor_pt(864,480),
          floor_pt(-224,480)],'616471',mat=3)
    from lobbyMasonry import wing
    for side in (0,1):
        def side_x(x):return 640-x if side else x
        x=side_x
        wing(m,side)
        # 3963. A 1x1 yellow brick with left, right and forward trumpets.
        # Hollow stud on the crown and a short mounting stud on the wall.
        from panelKit import bell
        cx=x(143)
        box(cx-7.5,137.2,cx+7.5,154.4,57,yellow,14,.74)
        # T-arm with a pair of bosses, on one plane all the way back to the pillar.
        from roomSpace import Space
        from math import exp
        k=exp(-57/680)
        horn=Space(m).at(320+(cx-320)*k,196+(137.2-196)*k,680*(1-k))
        horn.block(-7*k,-.15,7*k,4.7,0.1,yellow,29,.65)
        for z in (-6.9,-20.8):horn.post(0,-3.18,0,z,4.25,yellow)
        for sign in [-1,1]:
            bell(m,cx+sign*6.8,145.65,50,(sign,-.08),11,6.3,yellow,'d18105','743504')
        bell(m,cx,145.65,56,(0,-1),10.5,6.4,yellow,'dc8600','452b12')
        # Ceiling downlight, lens inset into a blue ring.
        cx=x(132)
        disc(cx,27,91,15,10,black)
        disc(cx,27,92,13.6,8.7,blue)
        disc(cx,28,93,10.1,6.2,sky)
        disc(cx,28.7,94,7.7,4.2,'9fdafe',mat=1)

    # Seven yellow score panels. Leave the numeric overlay at its original
    # screen location. These are flush facets rather than seven loose studs.
    box(174,44,466,80,14,steel,depth=12)
    for j in range(7):
        x=222.4+28.6*j
        box(x-1,44,x+26,73,19,black,depth=5)
        box(x,45,x+25,71,22,amber,depth=4,r=1.3)
        box(x+1,46,x+24,70,23,yellow,depth=2,r=.8,mat=1)

    # The brass bezels surround the five imported bust meshes.
    box(179,77,461,133,17,'b8c4c8',depth=12)
    for x,w in ((204,40),(253,39),(302,39),(353,39),(399,40)):
        m.key={204:76,253:78,302:80,353:82,399:84}[x]
        box(x-2.5,79,x+w+2.5,129,21,steel,depth=4)
        box(x-1.5,80,x+w+1.5,128,23,amber,depth=2)
        from castPortrait import bust
        bust(m,x,81,w,46,23.5,m.key)

    m.key=0
    # Framed disc map. Sample the original cartography, compass and seven
    # destination keys rather than moving any of their click targets.
    box(179,131,461,287,13,'9aa7b4',depth=9)
    box(181,132,459,285,15,white,depth=3)
    from foyerKit import island_map
    island_map(m,184,133,457,284,15.5)
    for x in (187,453):
        for y in (137,280):
            disc(x,y,16,2,2,steel)
            disc(x,y,16.3,1.1,1.1,silver)

    # A low faceted information counter. Each segment is the same height.
    # Project its final vertices, so the blue pillars cannot intersect the ends.
    dais=Space(m)
    points=[(184,46),(214,59),(255,70),(320,74),(385,70),(426,59),(456,46)]
    for j,((x,z),(a,w)) in enumerate(zip(points,points[1:])):
        dais.poly([(x,290,6),(a,290,6),(a,290,w),(x,290,z)],white)
        dais.poly([(x,290,z),(a,290,w),(a,291,w),(x,291,z)],ivory)
        v=315+.324*z
        b=315+.324*w
        dais.poly([(x,291,z),(a,291,w),(a,b-3,w),(x,v-3,z)],cool)
        dais.poly([(x,v-3,z),(a,b-3,w),(a,b,w),(x,v,z)],silver)
        if j:
            dais.poly([(x-.23,290,z+.29),(x+.23,290,z+.29),
                       (x+.23,v-3,z+.29),(x-.23,v-3,z+.29)],'afb6be')
    for x,z in [points[0],points[-1]]:
        dais.block(x-.4,290,x+.4,315+.324*z,z,cool,z-5,.11)
    from lobbyPortal import build as portal
    portal(m,background)
    # Warm light falling through the inset pane across the threshold.
    for a,b in [(566,585),(589,609)]:
        for j in (0,1):
            u=353+j*14
            poly([floor_pt(x,y,1.8) for x,y in [(a+j*6,u),(b+j*6,u+4),
                 (b+j*6+5,u+15),(a+j*6+5,u+11)]],'7b9faf',6)

    # The radio's grille, dial and knobs follow the asymmetrical RadioOff
    # artwork, including the deeper left cheek and the raised right switch.
    radio=Space(m,87,338,72)
    radio.block(-36,-9.6,36,0,0,navy,47,.9)
    for j in range(3):
        radio.block(-32,-23.6-14*j,32,-9.6-14*j,-2,'405976',44,.82)
    radio.block(-33,-56.4,33,-51.6,0,amber,46,.52)
    radio.block(-34,-61.2,34,-56.4,1,steel,47,.52)
    m.key=56
    walnut, mahogany, brass = '9c461d', '662411', 'bb6807'
    def radio_outline(l,t,r,b,z,radius):
        return [(x+radius*cos(a),y+radius*sin(a),z)
                for i,(x,y) in enumerate(((l+radius,t+radius),(r-radius,t+radius),
                                          (r-radius,b-radius),(l+radius,b-radius)))
                for a in (pi+(i+j/8)*pi/2 for j in range(9))]
    rear=radio_outline(29,230,69,290,62,9)
    front=radio_outline(39,231,81,289,82,8)
    lip=radio_outline(40,232,80,288,83,7)
    for a,b,c in ((rear,front,walnut),(front,lip,'b65929')):
        for j in range(len(a)):
            poly([a[j-1],a[j],b[j],b[j-1]],c)
    poly(lip,walnut)
    poly(radio_outline(46,236,74,271,83.4,4),mahogany)
    poly(radio_outline(47.5,237.5,72.5,270,84,3),black)
    for x,end in ((51,270),(57,261),(64,261),(69,270)):
        box(x-.95,237,x+.95,end,86,walnut,depth=2,r=.5)
    box(56,259.8,65,262,86.5,walnut,depth=3,r=.5)
    for radius,z,c in ((9.4,87,mahogany),(8.5,87.6,brass),(7.7,88.2,yellow),(6.2,89,ivory)):
        disc(61,270,z,radius,radius,c)
    for j in range(-4,5):
        a=j*pi/9
        line(61+4.2*sin(a),270-4.2*cos(a),61+5.5*sin(a),270-5.5*cos(a),89.4,.62,black)
    line(61,270,63.1,265.5,90,.88,red)
    disc(61,270,90.3,1.25,1.25,brass)
    for x,y in ((50,283),(74,281)):
        for r,dx,dy,z,c in ((5.7,-1,1,84,mahogany),(5.4,0,0,85,brass),
                            (4.9,.5,-.5,86,amber),(4.15,.8,-.8,87,yellow)):
            disc(x+dx,y+dy,z,r,r,c)
    m.key=0

    # The desk and tilted blue registration book. The book mask covers
    # x304..342, y287..325 and the flashing Info button starts at (301,328).
    # Rigid 6x4 console and eight-stud book on a hinged reading rest.
    desk=Space(m).at(323,196+(386-196)*exp(-ground(386)/680),680*(1-exp(-ground(386)/680)))
    desk.block(-45,-8,45,0,0,navy,50,1.1)
    desk.block(-40,-13,40,-8,0,red,48,.66)
    for j in range(2):
        desk.block(-36,-30-17*j,36,-13-17*j,-3,white,43,.75)
    desk.block(-44,-55,44,-47,2,white,54,1.1)
    for x in (-36,36):
        for z in (-9,-24,-39):desk.stud(x,-57.7,z,4.45,white)
    desk.block(-22,-62,22,-55,-1,navy,44,.92)
    desk.block(-12,-42,12,-19,4,white,9,.93)
    m.key=58
    def page(u,v,d):
        return u,-62-.42*v-.9075*d,-5-.9075*v+.42*d
    for a,b,c,w in [(0,2,navy,16),(2,8,ivory,15),(8,10,blue,16)]:
        top=[page(x,v,b) for x,v in ((-w,0),(w,0),(w,32),(-w,32))]
        bottom=[page(x,v,a) for x,v in ((-w,0),(w,0),(w,32),(-w,32))]
        desk.poly(top,c);desk.poly(bottom,c)
        for i in range(4):desk.poly([top[i-1],top[i],bottom[i],bottom[i-1]],c)
    for j in range(4):
        for x in (-7.4,7.4):
            def rim(a,d):return page(x+4.26*cos(a),4+j*8+3.32*sin(a),d)
            ring=[rim(i*pi/16,12.5) for i in range(32)]
            desk.poly(ring,blue)
            for i in range(32):
                a,b=(i-1)*pi/16,i*pi/16
                desk.poly([rim(a,10),rim(b,10),ring[i],ring[i-1]],blue)
    if not background:m.anchors[58]=(323,302,21,21)

    m.key=0
    # Curved red brick fence sections and arrow posts in the foreground.
    from railKit import fence
    from math import asin
    for side in (0,1):
        def sx(x):return 643-x if side else x
        def bend(t):
            a=t*pi/2
            rise=1-cos(a)
            return sx(98-192*sin(a)),350+119*rise,382+153*rise
        fence(m,bend,ground,red,True)
        fence(m,lambda t:(sx(98+91*t),350,382),ground,red)
        x,y=(599.5,307) if side else (29,311)
        _,top,foot=bend(asin((98-sx(x))/192)*2/pi)
        z=round(ground(foot))
        post(x,y+1,top-4,z,2.9,white)
        post(x,top-10,top+1,z,7.5,yellow)
        if background:
            # Registration has no active arrows. The book masks the center
            # desk and keeps the two outer posts visible as scenery.
            from panelKit import badge
            badge(m,0,x,y,10.7 if side else 11,'right' if side else 'left',z=z+6)

    # Raised white information medallion in the tiled floor.
    def ellipse(x,y,rx,ry,z,c):
        poly([floor_pt(x+rx*cos(pi*i/58),y+ry*sin(pi*i/58),z) for i in range(116)],c)
    for rx,ry,z,c in ((111,56,.55,white),(102,51,1.15,'454958'),(94,47,1.75,white)):
        ellipse(318,477,rx,ry,z,c)
    ellipse(318,442,24,11.5,2.35,red)
    poly([floor_pt(x,y,2.35) for x,y in ((292,462),(344,462),(347,485),(299,485))],red)
    poly([floor_pt(x,y,2.85) for x,y in ((282,462),(304,462),(304,471),(281,471))],red)
