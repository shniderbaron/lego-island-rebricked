"""Jukebox, with six switchable relief scenes and five sprung keys."""
from math import cos, sin, pi, sqrt


def sleeves(m):
    from buildKit import axle,boss,panel
    from bookKit import lettering
    ink='121425'; white='fffae5'; red='d81127'; gold='ffc909'
    purple='5420a2';pink='ff187a';green='45d036';blue='1164c9';ice='6ad9fa'
    def block(x,y,w,h,z,c,d=4,r=1.4):m.block(147+x,20+y,147+x+w,20+y+h,z,c,d,r)
    def oval(x,y,r,h,z,c):boss(m,147+x,20+y,z,r,h,c)
    def bar(x,y,u,v,z,r,c):axle(m,147+x,20+y,147+u,20+v,z,r,c,9)
    def slab(pts,z,c):panel(m,[(147+x,20+y,z) for x,y in pts],c,3)
    def title(s,x,y,w,h,c):
        lettering(m,s,x+149,y+23,w,h,176,ink)
        lettering(m,s,x+147,y+20,w,h,179,c)
    def guitar(x,y,k,c,angle):
        def g(u,v):return x+k*(u*cos(angle)-v*sin(angle)),y+k*(u*sin(angle)+v*cos(angle))
        for u,v,r in ((0,0,30),(26,0,24)):
            oval(*g(u,v),r*k,r*k,155+u*.1,c)
        bar(*g(16,0),*g(135,0),160,k*7,ink)
        bar(*g(128,0),*g(151,0),162,k*10,c)
        oval(*g(8,0),12*k,12*k,163,ink)
        for j in (-4,0,4):bar(*g(-13,j),*g(148,j),168,.75,white)
        for j in range(6):
            a=128+(j//2)*9
            oval(*g(a,(-1)**j*10),2.57*k,2.57*k,167,white)
        for i in range(7):
            a=50+10*i
            bar(*g(a,-6),*g(a,6),169,.8,'c8cad2')

    def person(x,y,k,actor,yaw,lean=0):
        # Mount a miniature of the actual cast member on the selected sleeve.
        # The whole model turns together. Preserve the original face and torso UVs.
        from cast import G, matrix
        import numpy as np
        rot=matrix(yaw=yaw,rz=lean)[:3,:3]
        figures=[]
        for j in range(10):
            for _,c,v,idx,t,img in G[f'@{actor:02}_{j:02}']:
                pts=(v[:,:3]@t[:3,:3]+t[3,:3])@rot
                normal=v[:,3:6]@t[:3,:3]@rot
                col=c[:3].hex()
                tag=16*m.key
                if img[0]:
                    col=f'{255-actor:02x}{255-j:02x}ff'
                    tag+=14
                    m.portraitTextures[col,tag]=img
                figures.append((col,tag,pts,normal,v[:,6:8],idx.reshape(-1,3)))
        allv=np.concatenate([g[2] for g in figures])
        lo,hi=allv.min(axis=0),allv.max(axis=0)
        # Seat each relief wholly in front of the modeled studio backdrop.
        d=680*np.exp(-148./680)
        face=np.array([147+x-320,196-20-y,680])*d/680
        scale=163*k*d/(680*(hi[1]-lo[1]))
        for col,tag,pts,normals,uv,idx in figures:
            local=(pts-[0,1.3,0])*scale
            local[:,2]*=.52
            local[:,:2]+=local[:,2:3]*(face[:2]/face[2])
            tris=np.column_stack([local+face,normals,uv])[idx]
            m.batch[col,tag].extend(tris)

    def pizza(x,y,r,z,tilt,turn=0.):
        # The actual delivery pizza's injection-molded edge and classic print.
        from cast import matrix
        from classicPie import mold
        import numpy as np
        d=np.exp(-z/680)
        origin=np.array([147+x-320.,196-20-y,680.])*d
        basis=matrix(rx=tilt-pi/2,yaw=turn)[:3,:3]
        for _,col,points,idx,_,tex in mold():
            if not tex[0] and col[:3].hex()=='efac0c':continue
            rel=(points[:,:3]-[0,.046,0])@basis*(4*r*d)
            rel[:,:2]+=rel[:,2:3]*origin[:2]/origin[2]
            verts=np.column_stack((rel+origin,points[:,3:6]@basis,points[:,6:8]))
            tag=16*m.key
            key=col[:3].hex()
            if tex[0]:
                tag+=14
                m.portraitTextures[key,tag]=tex
            m.batch[key,tag].extend(verts[idx.reshape(-1,3)])
    for i,c in enumerate(('f4b319','ffd9bc','40127a','172059','670b12','18429f')):
        m.key=355+i
        block(0,0,332,332,115,c)
        if i==0:
            # Pizzeria entrance and two rows of tiles from the original W6 cover.
            block(0,0,332,62,116,'5caff6')
            block(14,66,304,124,117,'fff3ce')
            block(122,106,88,88,118,'653037')
            for j in range(28):
                a=j*pi/28;b=a+pi/28
                slab([(166,108),(166+44*cos(a),108-28*sin(a)),(166+44*cos(b),108-28*sin(b))],119,'653037')
            for j in range(13):block(13+j*23.5,58,23.4,19,121,red if j%2==0 else white)
            for j in range(6):
                block(1+55*j,191,55,138,118,'a83719' if j%2 else 'd35515')
            for j in range(8):pizza(22+j*41,264,19,134,1.00)
            for j in range(7):pizza(37+j*43,223,18,127,1.14)
            person(99,136,1.06,1,.18,.19)
            person(205,117,.94,2,-.16,-.14)
            pizza(277,140,45,184,.11,-.74)
            pizza(52,249,40,205,.06,.90)
            for j,ch in enumerate('MAMAPAPA'):
                title(ch,16+j*36+12*(j>=4),12+1.65*(j-3.5)**2,31,30,purple)
            title('MONICA PASQUELL',24,300,284,16,white)
        elif i==1:
            block(9,9,314,259,117,ink)
            block(14,14,304,249,119,'f7946b')
            oval(265,66,40,40,120,'ffdb65')
            block(14,178,304,85,122,'919097')
            block(25,124,129,64,127,blue)
            block(25,153,129,16,128,red)
            slab([(49,124),(73,64),(135,64),(149,124)],128,ice)
            for x in (50,125):
                oval(x,185,24,24,130,ink);oval(x,185,12,12,131,white)
            person(188,116,.98,29,-.19)
            guitar(161,208,1.03,'ed9009',-.55)
            title('KATHLEEN N. RIGHT',13,285,305,23,'69243a')
        elif i==2:
            for j in range(4):oval(49+j*78,43,28,27,118,'250e52')
            person(163,66,.76,41,.09)
            oval(163,171,30,28,132,blue)
            for d in (-1,1):bar(163+d*20,130,163+d*53,95,152,2,white)
            person(90,131,.92,42,.22)
            person(248,125,.85,35,-.15)
            guitar(37,204,1.1,pink,-1.54)
            guitar(216,188,.73,white,-.63)
            for j,ch in enumerate('DECAL'):
                title(ch,61+j*43,274-5*j,40,38,(gold,ice,pink,green,white)[j])
        elif i==3:
            for j in range(8):
                block(4+15*j,7,14,130-j*10,122,'29296d' if j%2 else purple)
            block(0,273,332,59,124,ice)
            for j in range(11):oval(16+30*j,282+(j%2)*16,13,6,126,white)
            person(224,99,1.7,12,-.24)
            bar(160,139,145,75,160,6,'667794')
            bar(128,72,170,57,163,11,'a9c2d9')
            title('ANNIE',12,160,125,31,pink)
            title('WALLIS',11,210,138,31,pink)
        elif i==4:
            block(194,0,138,332,118,'0b2360')
            block(194,49,138,283,120,gold)
            oval(96,256,91,32,117,'ac1220')
            person(97,56,1.59,13,.15)
            bar(28,176,15,73,164,2,white)
            for j,word in enumerate(('LORIN','NELSON','ORCHESTRA')):
                title(word,199,73+82*j,119,43,red)
        else:
            block(0,0,332,81,118,'ec7354')
            oval(259,46,31,31,120,'ffda6e')
            for j in range(5):
                bar(16,80+j*29,316,139+j*29,121+j,5,ice if j%2 else blue)
            person(72,66,.68,10,.21)
            bar(26,146,117,162,155,10,red)
            for x in (135,187):
                block(x,120,47,94,139,'f7cd0d',16,4)
                for y in (143,181):oval(x+22,y,14,14,145,'b98a05')
            block(135,210,99,17,151,white)
            guitar(285,223,.78,ink,-1.98)
            block(0,262,332,70,132,'080e2a')
            title('TORPEDOS',15,280,302,36,red)
    m.key=0


def build(m):
    from buildKit import buttons,axle,panel
    B,D,P,C=m.block,buttons(m),m.poly,m.post
    def L(x,y,u,v,z,w,c):axle(m,x,y,u,v,z,w*.5,c,10)
    scarlet='ee1b1b';red='c6111c';wine='731523';mahogany='592519'
    navy='081a49';blue='0b469b';azure='206bdf';black='161622';ink='32171c'
    gold='de9133';brass='af6423';yellow='ffd032';champagne='ffd378'
    steel='576883';chrome='afcadd';ice='91dcff';white='fff1cf'

    # A turned surround. Each band carries its own normal and remains sharp
    # at the step where two mouldings meet.
    def torus(cx,cy,r,z,profile):
        for j in range(72):
            a=j*pi/36;b=a+pi/36
            def point(t,d,h):return cx+(r+d)*cos(t),cy+(r+d)*sin(t),z+h
            for (d,h,c),(u,v,_) in zip(profile,profile[1:]):
                def n(t):return ((v-h)*cos(t),-(v-h)*sin(t),d-u)
                P([point(a,d,h),point(b,d,h),point(b,u,v),point(a,u,v)],c,0,
                  [n(a),n(b),n(b),n(a)])
    def trumpet(x,y,z,r):
        D(x,y,z,r+5,r+5,ink,6)
        D(x,y,z+1,r,r,black,6)
        torus(x,y,r,z+1,[(0,0,brass),(-1,2,gold),(-4,2,champagne),(-6,0,ink)])
        torus(x,y,r-7,z,[(0,2,steel),(-3,5,navy),(-7,4,black),(-9,2,ink)])
        D(x,y,z+3,r*.40,r*.40,mahogany)
        D(x,y,z+4,r*.31,r*.31,gold)
        D(x,y,z+5,r*.22,r*.22,brass)
        # Crossed grille over the speaker, clipped to the circular aperture.
        for side in (-1,1):
            for j in range(-2,3):
                off=j*r*.30
                a=sqrt((r-7)**2-off**2)
                d=.70710678
                L(x+d*(off-a),y+side*d*(off+a),x+d*(off+a),y+side*d*(off-a),
                  z+7+side*.7,3.9,gold)
    B(-235,-45,875,517,-3,mahogany,9)
    B(-222,-20,862,364,4,wine,7)
    B(-220,-8,860,12,11,brass,10)
    B(-220,0,860,9,13,yellow,3)
    for side in (0,1):
        def x(u):return 640-u if side else u
        # Warm red outer cabinet, one grille and a run of narrow vents per
        # side, contrasting with the blue-white fluorescent uprights.
        B(x(-219),9,x(65),354,11,red,10)
        B(x(-98),27,x(34),340,18,wine,10,2.7)
        B(x(-93),31,x(29),336,21,mahogany,6)
        for j in range(4):
            for y in (49+j*12,272+j*12):
                B(x(-75),y,x(12),y+8,25,ink,5,1.3)
                B(x(-72),y+1,x(9),y+4,27,brass,3)
        trumpet(x(-32),178,26,52)
        for j in range(5):
            D(x(-64+16*j),250,24,5.4,5.4,ink)
            D(x(-64+16*j),250,25,3.5,3.5,('70dea2','70dea2',yellow,yellow,scarlet)[j],1)
        for j in (0,1):
            B(x(-168+26*j),32,x(-149+26*j),335,19,scarlet,11,2)
        # Centre columns. Glazed tubes have a thin white inner bar and two
        # clips with separate collars, rather than a striped bitmap.
        u=548 if side else 100
        C(u,5,358,52,26,blue)
        C(u,9,355,56,21,azure)
        C(u,10,354,68,16,ice,mat=1)
        C(u,11,354,80,7,'d8f8ff',mat=1)
        for y,h in [(0,11),(74,16),(263,16),(350,12)]:
            r=55 if y in (0,350) else 45
            # Short rounded chrome rings. Keep their front edges tight to
            # the opening so the new record sleeve can never cover a clip.
            for v,t,c,radius in ((0,2,steel,r),(2,h-2,chrome,r-1),(h-2,h,blue,r)):
                # Elliptical sleeve with a 25-unit crown. Round in depth
                # but held behind the edge of the printed record sleeve.
                def collar(k,b):
                    a=k*pi/24
                    return (u+radius*cos(a),b,92+25*sin(a)),(25*cos(a)/radius,0,-sin(a))
                for k in range(48):
                    pts,norms=zip(collar(k,y+v),collar(k+1,y+v),collar(k+1,y+t),collar(k,y+t))
                    P(pts,c,0,norms)
                if v==0 or t==h:
                    b=y+(0 if v==0 else h)
                    P([collar(k,b)[0] for k in range(48)],c)
        for y in (114,218):
            B(x(43),y,x(56),y+42,21,ink,8)
            for j in range(3):
                D(x(49),y+8+j*13,23,3.8,3.8,champagne,1)
    # Each relief slots into the same chrome bezel.
    for inset,c,d in [(9,ink,101),(6,brass,106),(4,champagne,109),(2,navy,112)]:
        B(147-inset,20-inset,479+inset,352+inset,d,c,5,.7)
    sleeves(m)
    # Control deck in dark red with a rolled gold lip. The two speaker
    # flanks carry small exposed studs, keeping the active area quiet.
    B(-225,362,865,492,127,wine,19)
    B(-220,403,860,490,132,red,8)
    B(-220,404,860,408,135,scarlet,5)
    for y,h,c,d in [(363,5,brass,133),(368,5,champagne,138),(373,18,yellow,141),
                    (391,6,gold,138),(397,5,brass,133),(402,2,ink,134)]:
        B(-224,y,864,y+h,d,c,9,1.2)
    # Studded gold plates at the lower lip, narrow red side trim.
    for i in range(33):
        x=-80+25*i
        m.stud(x,358.4,127,7.5,gold)
        B(x-12.45,363,x+12.45,369,136,brass,19,.61)
    for side in (0,1):
        for j in range(11):
            x=723 if side else -97
            B(x,27+j*28.8,x+14,55.8+j*28.8,29,red,19,.8)
        for u in range(5):
            x=690+u*32 if side else -50-u*32
            for y in [426,458]:
                D(x,y+1,138,11.6,11.6,wine)
                D(x,y,140,11,11,scarlet)
                D(x,y+1,141,9,9,red)
    # Sloped rims and separate moving inserts in the exact disc key shapes.
    def key(key_id,x,y,points):
        m.key=0
        def ring(z,s,offset=0):return [(x+u*s,y+v*s+offset,z) for u,v in points]
        def band(p,q,c):
            for j in range(len(p)):P([p[j-1],p[j],q[j],q[j-1]],c)
        P(ring(140,1.22,2),wine)
        P(ring(141,1.16),ink)
        band(ring(141,1.155),ring(146,1.085),chrome)
        P(ring(146,1.085),navy)
        m.key=key_id
        scale=1.038 if key_id in (12,14) else 1.
        band(ring(146,scale),ring(151,scale-.014),navy)
        band(ring(151,scale-.014),ring(153,.933),azure)
        P(ring(153,.933),blue)
    for key_id,x,y,s in [(12,54,440,1),(14,580,444,-1)]:
        key(key_id,x,y,[(u,s*v) for u,v in [(-21,-19),(-10,-26),(10,-26),(21,-19),(1,26),(-1,26)]])
        # Embossed speaker cone and three concentric sound-wave ridges.
        B(x-3,y-s*20,x+3,y-s*15,155,yellow,2,.6)
        panel(m,[(x+u,y+s*v,155) for u,v in [(-2,-16),(2,-16),(8,-10),(-8,-10)]],yellow)
        for r in (9,13,17):
            for i in range(18):
                a=pi*.29+i*pi*.42/18
                b=a+pi*.42/18
                P([(x+q*cos(t),y+s*(q*sin(t)-8),155) for q,t in
                   [(r-.85,a),(r-.85,b),(r+.85,b),(r+.85,a)]],champagne,1)
        m.key=0
    for key_id,x,s in [(16,198,-1),(18,430,1)]:
        key(key_id,x,442.5,[(s*u,v) for u,v in [(-39,-9),(-29,-20.5),(39,0),(-29,20.5),(-39,9)]])
        panel(m,[(x+s*u,442.5+v,155) for u,v in [(-22,-10),(15,0),(-22,10)]],yellow)
        m.key=0
    key(20,313,443,[(-43,-12),(-32,-23),(32,-23),(43,-12),(43,12),(32,23),(-32,23),(-43,12)])
    D(299,452,154,12,6,brass)
    D(299,451,155,12,5.7,yellow)
    L(308,453,335,425,156,5,yellow)
    panel(m,[(332,423,157),(342,424,157),(345,428,157),(329,430,157)],yellow)
    m.key=0
