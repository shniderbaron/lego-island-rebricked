"""Furnish the spaces visible through the original island building windows.

Use each disc mesh's own local coordinates, including the entrance recesses
and stepped rear walls. No quads or backdrops across a window opening. The
cinematic anchors sets to the nearest falling section; native gameplay keeps
each whole interior attached to the building's own transform and visibility.
"""
from collections import defaultdict
import numpy as np
from scenery import cubetris,aim

WHITE='f9f6ea'; CREAM='eadaba'; GREY='8995a7'; INK='182034'; FLOOR='57667a'
BLUE='134caf'; RED='d21927'; YELLOW='ffbe0d'; LIME='8bbc2e'; GREEN='07845c'
BROWN='90402a'; TAN='d58b44'; TURQ='2dabc4'; LIGHT='fff3b0'
U=.3125

class Room:
    def __init__(self):
        self.items=[]
        self.lamps=[]
        self.anchor=None

    def batch(self,*xyz):
        # Keep small assemblies together in the opening, even where they
        # straddle the original wall subdivider's cut through a doorway.
        self.anchor=xyz or None

    def mesh(self,c,xyz,n=None):
        t=np.array(xyz).reshape(-1,3,3)
        if n is None:
            n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
            n=n/np.linalg.norm(n,axis=1)[:,None]
            n=np.repeat(n,3,axis=0)
        self.items.append((self.anchor or tuple(t.mean((0,1))),c,
                           np.column_stack((t.reshape(-1,3),n))))

    def block(self,c,x,y,z,w,h,d):
        self.mesh(c,cubetris*(w,h,d)+(x,y,z))

    def round(self,c,a,b,r,r2=None):
        # Smooth mould with a shallow rounded shoulder and a planar cap,
        # sharp shading break where the stud meets the clutch surface.
        basis=aim(np.subtract(b,a))
        h=np.linalg.norm(np.subtract(b,a))
        if r2 is None:r2=r
        edge=min(.012,r*.15,r2*.15,h*.18)
        slope=(r-r2)/h
        profile=[(0,0,-1),(0,r-edge,-1),(edge,r,slope),
                 (h-edge,r2,slope),(h,r2-edge,1),(h,0,1)]
        theta=np.arange(20)*np.pi/10
        rings=[];normals=[]
        for y,r,ny in profile:
            side=0 if ny in (-1,1) and y in (0,h) else 1
            rings.append(np.column_stack((r*np.cos(theta),theta*0+y,r*np.sin(theta))))
            n=np.column_stack((side*np.cos(theta),theta*0+ny,side*np.sin(theta)))
            normals.append(n/np.linalg.norm(n,axis=1)[:,None])
        def strip(v):
            v=np.array(v)
            return np.stack((v[:-1],v[1:],np.roll(v[1:],-1,1),np.roll(v[:-1],-1,1)),2)[:,:,[0,1,2,0,2,3]].reshape(-1,3,3)
        xyz=strip(rings);n=strip(normals)
        ok=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)>1e-10
        self.mesh(c,xyz[ok]@basis+a,n[ok].reshape(-1,3)@basis)

    def peg(self,c,x,y,z):
        self.round(c,(x,y,z),(x,y+.053,z),.092)

    def deck(self,l,r,f,b,y=0,top=2.25,paint=FLOOR):
        # Lay tiles against the measured perimeter. Only cut the last row.
        self.batch()
        for x in np.arange(l,r-.002,2*U):
            w=min(2*U,r-x)
            for z in np.arange(f,b-.002,2*U):
                d=min(2*U,b-z)
                self.block(paint,x+w/2,y+.041,z+d/2,w-.002,.074,d-.002)
        self.block(CREAM,(r+l)/2,top-.022,(b+f)/2,r-l,.042,b-f)

    def strip(self,x,z,top=2.25):
        self.batch(x,top-.095,z)
        self.block(GREY,x,top-.068,z,1.228,.052,.303)
        self.block(LIGHT,x,top-.116,z,1.108,.044,.207)
        self.lamps.append((x,top-.138,z))

    def threshold(self,x,z,rows=1,y=.062):
        # Two 2x2 tiles across a four-stud door. End the apron on the
        # existing walk, keeping the entire base above the terrain studs.
        self.batch(x,y,z+.31)
        for row in range(rows):
            for side in (-1,1):
                self.block('b7bdc5',x+U*side,y-.0625,z+(2*row+1)*U,.621,.125,.621)

    def partition(self,x,z,width,c=BLUE,bottom=.078,height=1.82):
        # Low two-sided dividers preserve the clerestory and the sight
        # lines at each end of the counter. Trim is visible from both sides.
        self.batch(x,bottom+height*.5,z)
        for y,h,p in [(0,.145,c),(.145,height-.519,CREAM),
                      (height-.374,.115,c),(height-.259,.259,WHITE)]:
            self.block(p,x,bottom+y+h*.5,z,width,h-.001,.122)

    def table(self,x,z,c=RED,y=.078,width=1.25):
        self.batch(x,y+.44,z)
        self.block(INK,x,y+.0625,z,width-.08,.125,.515)
        self.block(c,x,y+.375,z,width-.036,.50,.572)
        self.block(WHITE,x,y+.6875,z,width-.005,.125,.622)

    def register(self,x,z,y=.828):
        self.batch(x,y+.21,z)
        self.block(GREY,x,y+.0625,z,.612,.125,.46)
        self.block(INK,x,y+.222,z+.072,.567,.194,.277)
        for s in (-1,1):
            self.block(GREEN,x,y+.222,z+.072+s*.148,.472,.133,.020)
            for j in range(3):
                self.block('a7ff91',x+.079*j,y+.222,z+.072+s*.16,.051,.078,.005)
        for j in range(4):self.block((WHITE,WHITE,YELLOW,RED)[j],x+.125*(j-1.5),y+.137,z-.131,.097,.024,.101)

    def chair(self,x,z,c=BLUE,y=.078,s=1):
        self.batch(x,y+.455,z)
        self.round(INK,(x,y,z),(x,y+.376,z),.112)
        self.block(c,x,y+.4385,z,.622,.125,.623)
        self.block(c,x,y+.8135,z+s*.253,.622,.625,.116)
        for a in (-1,1):self.peg(c,x+a*U/2,y+.501,z-.134)

    def shelf(self,x,z,y=.078):
        self.batch(x,y+.9,z)
        self.block(BROWN,x,y+.934,z+.178,1.238,1.868,.112)
        for i in (-1,1):self.block(TAN,x+i*.574,y+.934,z-.043,.088,1.868,.329)
        for j in range(4):
            self.block(TAN,x,y+.05+j*.589,z-.041,1.057,.1,.323)
            if j==3:break
            for i,c in enumerate((BLUE,CREAM,RED,INK,GREEN)):
                h=(.42,.46,.343,.413,.39)[(j+i)%5]
                self.block(c,x+(i-2)*.205,y+.1+.589*j+h/2,z-.044,.196,h,.293)

    def render(self,group=None):
        bycolor=defaultdict(list)
        for anchor,c,v in self.items:
            key=group(anchor) if group else None
            bycolor[key,c].append(v)
        output=defaultdict(list)
        for (key,c),items in bycolor.items():
            v=np.vstack(items)
            xyz=v[:,:3]
            # Store local fixture attenuation and a contact term in the
            # unused UV pair. The shader applies changing light and gloss.
            lit=np.zeros(len(v))
            for light in self.lamps:
                d=light-xyz
                d2=np.sum(d*d,axis=1)
                ndl=np.sum(v[:,3:]*d,axis=1)/np.sqrt(d2+.001)
                lit+=(.16+.84*np.maximum(0,ndl))/(1+.36*d2)
            contact=.80+.20*np.clip(xyz[:,1]*2.3,0,1)
            mesh=np.column_stack((v,lit,contact))
            assert np.isfinite(mesh).all() and len(mesh)<65536
            output[key].append(('windowLight' if c==LIGHT else 'windowFitting',bytes.fromhex(c+'ff'),
                                mesh,np.arange(len(mesh)),np.eye(4),(0,0,b'')))
        return output

def post(r):
    # A 14-stud sorting office with the original yellow letter box and
    # entry left clear. Front, rear and side openings all see this one set.
    r.deck(-2.17,2.106,-.604,1.23)
    r.threshold(-.938,-1.229)
    r.strip(-1,.18); r.strip(1.24,.18)
    r.partition(.031,1.028,3.536,BLUE,height=2.045)
    # Slotted pigeonholes on the back wall, visible past the till.
    for j in range(3):
        for k in range(3):
            x=-1.233+.329*k; y=1.044+.201*j
            r.block(GREY,x,y,.924,.311,.183,.083)
            r.block(INK,x,y+.023,.872,.238,.044,.023)
            if (j+k)%3==0:r.block(WHITE,x,y+.019,.844,.205,.021,.04)
    for j in range(3):
        x=.188+j*.377
        r.block(RED,x,1.331,.893,.342,.426,.116)
        r.block(WHITE,x,1.331,.829,.254,.284,.017)
    r.table(-.938,.425,BLUE)
    r.register(-1.173,.407)
    r.batch(-.62,1,.39)
    for j,c in enumerate((WHITE,RED,WHITE)):
        r.block(c,-.619,.849+.042*j,.394,.421,.042,.278)
    r.round(RED,(-.622,.954,.394),(-.622,1.023,.394),.099)
    r.round(INK,(-.622,1.023,.394),(-.622,1.176,.394),.059,.079)
    # Open sorting bins. Stagger the letters and leave some slots empty.
    x=.123
    r.batch(x,1.06,.367)
    r.block(BLUE,x,.21,.367,.912,.264,.478)
    for y in range(5):
        r.block(YELLOW,x,.382+.408*y,.367,.928,.08,.487)
        if y==4:continue
        for k in (-1,0,1):
            r.block(BLUE,x+.43*k,.586+.408*y,.367,.059,.328,.467)
        for k in (-1,1):
            for j in range((y*2+k+1)%5):
                r.block(CREAM if j==1 else WHITE,x+.215*k,.448+.408*y+.052*j,.349-.02*j,.336,.052,.398)
    # Two tied parcels on the window counter. Parcel bands turn down
    # both faces so the rear pavement view reads just as clearly.
    r.table(1.249,.48,RED)
    for k,paint in ((-1,TAN),(1,CREAM)):
        x=1.249+k*U
        h=.375 if k<0 else .5
        r.batch(x,1,.48)
        r.block(paint,x,.828+h*.5,.48,.584,h,.533)
        r.block(BROWN,x,.828+h*.5,.48,.057,h+.013,.546)
        r.block(BROWN,x,.828+h*.5,.48,.599,h+.017,.053)
        for s in (-1,1):r.block(WHITE,x-.134,.832+h*.60,.48+s*.271,.171,.111,.011)

def store(r):
    r.deck(-3.227,4.226,-1.79,1.79)
    r.threshold(-2,-2.415)
    for x in (-2,.16,1.75,3.312):r.strip(x,0)
    r.partition(-1.943,1.451,2.398,RED,height=2.067)
    r.table(-2,.09,RED, width=1.875)
    r.register(-2.35,.063)
    r.chair(-2.32,.901)
    # A double-sided grocery aisle full of round tubs, bottles and boxes.
    for j,x in enumerate((.185,1.75,3.315)):
        r.batch(x,.786,0)
        r.block(BLUE,x,.923,0,1.539,1.69,.132)
        for h in range(3):
            y=.14+.5625*h
            r.block(RED if h==0 else WHITE,x,y,0,1.245,.124,1.073)
            for s in (-1,1):
                z=.314*s
                for k in range(4):
                    u=x+(k-1.5)*U
                    c=(RED,GREEN,YELLOW,TURQ,WHITE)[(j+h+(k//2)+s)%5]
                    if j==1 or h==1:
                        r.block(c,u,y+.233,z,.279,.342,.303)
                        r.block(CREAM,u,y+.421,z,.231,.034,.288)
                        r.block(WHITE,u,y+.225,z+s*.158,.197,.104,.014)
                    else:
                        r.round(c,(u,y+.062,z),(u,y+.309,z),.125)
                        r.round(WHITE,(u,y+.309,z),(u,y+.369,z),.127 if h==0 else .078)
        r.block(YELLOW,x,1.73,0,1.245,.083,.343)
        for k in range(4):r.peg(YELLOW,x+(k-1.5)*U,1.7715,0)

def garden_leaf(item):
    """Detach just the original planar front door from the opening's house.

    Keep the source kit, adjacent window, lantern and the playable mesh intact.
    The door is the one four-stud opening in the front wall below the lintel.
    """
    paint,c,v,ix,m,img=item
    if paint or c.hex() not in ('455bffff','828282ff'):return item
    tri=ix.reshape(-1,3)
    a=v[tri,:3]
    leaf=np.all((a>=(-2.19,.06,-1.88))&(a<=(-.935,1.88,-1.81)),axis=(1,2))
    return paint,c,v,tri[~leaf].reshape(-1),m,img

def garden_door():
    # Build both faces of the clear door, whose back is seen as it opens.
    # The rim is inset into the 1.25 wide opening, with a raised pivot
    # proud of the outer edge so the latch clears the jamb.
    r=Room()
    x,z=-1.5625,-1.818
    for s in (-1,1):
        r.block(GREY,x+s*.55,.98,z,.112,1.772,.096)
        r.block(GREY,x,.98+s*.828,z,.988,.116,.096)
        r.round(INK,(x+.474,.91,z+s*.048),(x+.474,.91,z+s*.108),.066)
        r.round(YELLOW,(x+.474,.91,z+s*.108),(x+.474,.91,z+s*.165),.09)
        r.round(GREY,(-2.126,.87+s*.598,-1.87),(-2.126,1.09+s*.598,-1.87),.059)
    r.block('74d9ff',x,.98,z,.988,1.54,.025)
    return [ ('' if c.hex()=='74d9ffff' else paint,c,v,ix,m,img)
             for paint,c,v,ix,m,img in r.render()[None] ]

def home(r,number):
    if number==1:
        # The roof steps inward over the little bay at the left. Start
        # its ceiling behind the sloping skylight, not through the pane.
        r.deck(-4.05,-2.78,-.863,.545)
        r.deck(-2.78,.976,-1.78,.545)
        r.deck(.976,4.351,-.916,1.534)
        r.threshold(-1.5625,-2.405,y=.022)
        r.strip(-1,-.684);r.strip(2.813,.088)
        r.partition(-.215,.465,1.575,BLUE)
        r.partition(2.716,1.446,2.705,BLUE)
        r.shelf(-1.68,.29)
        r.table(-3.441,-.384,TAN)
        r.chair(-3.441,.272,RED)
        x,z=2.817,.938
    elif number==2:
        r.deck(-4.81,4.816,-.32,1.51)
        r.threshold(1.217,-.945)
        # Interior floor of the glass-roofed bay, below the lower slope.
        r.block(FLOOR,-1.727,.041,-1.287,2.428,.074,1.929)
        r.strip(-3.945,.63);r.strip(1.038,.53);r.strip(3.924,.53)
        r.partition(1.121,1.44,2.77,GREEN)
        r.shelf(-1.645,.989)
        r.shelf(3.901,1.201)
        r.shelf(-3.975,1.482)
        x,z=1.196,.934
    else:
        r.deck(-2.539,2.091,.018,1.786)
        r.deck(-.038,2.091,-1.596,.018)
        r.threshold(-1.314,-.607)
        r.strip(-1.222,.92);r.strip(1.043,-.414)
        r.partition(.92,.425,1.857,RED)
        r.shelf(-.984,1.352)
        x,z=1.025,.974
    c=(BLUE,GREEN,RED)[number-1]
    r.batch(x,.54,z)
    r.block(BROWN,x,.203,z,1.79,.25,.764)
    r.block(c,x,.448,z,1.864,.24,.849)
    r.block(c,x,.872,z+.32,1.864,.608,.209)
    for s in (-1,1):r.block(c,x+s*.807,.717,z-.101,.25,.298,.625)
    # A low coffee table and a turned, tapered reading lamp.
    z-=.935
    r.batch(x,.345,z)
    r.round(BROWN,(x,.078,z),(x,.46,z),.132)
    r.block(TAN,x,.5225,z,1.247,.125,.586)
    x+=.347
    r.round(INK,(x,.585,z),(x,.671,z),.173)
    r.round(GREY,(x,.671,z),(x,1.216,z),.049)
    r.round(LIGHT,(x,1.216,z),(x,1.566,z),.25,.135)
    r.lamps.append((x,1.201,z))

def bank(r):
    # The left wing has a separate dark-blue window group on the disc.
    r.deck(-4.65,-1.80,-2.469,.601)
    r.strip(-3.277,-1.716)
    r.partition(-3.23,.308,2.715,BLUE,height=2.064)
    r.table(-3.17,-.932,BLUE,width=1.88)
    r.register(-3.564,-1.009)
    for j in range(2):
        x=-2.522-j*.326
        for k in range(3+j):
            y=.828+.075*k
            r.round(YELLOW,(x,y,-.94),(x,y+.072,-.94),.142)
    r.deck(-1.80,1.80,-1.846,-.159)
    r.deck(1.80,4.65,-2.469,.601)
    r.deck(-1.80,1.80,-1.846,-.159,2.33,4.63)
    for y in (0,2.33):
        r.strip(0,-1,2.25 if not y else 4.63)
        r.partition(.057,-.261,2.721,BLUE,.078+y)
        r.table(0,-1.353,BLUE,y+.078,1.875)
        r.register(.374,-1.348,y+.828)
        r.chair(.387,-.664,INK,y+.078)
    # Steel safe in the right wing. The locking wheel is visible from
    # the street through the glass with a stack of gold bars alongside.
    x,z=2.867,-.735
    r.strip(x,-1.688)
    r.partition(3.232,.481,2.731,BLUE,height=2.064)
    r.batch(x,1.04,z)
    r.block(FLOOR,x,1.016,z,1.856,1.876,1.221)
    for s in (-1,1):
        r.block(GREY,x,1.016,z+s*.668,1.748,1.734,.118)
        r.round(INK,(x,1.016,z+s*.728),(x,1.016,z+s*.782),.703)
        r.round(FLOOR,(x,1.016,z+s*.782),(x,1.016,z+s*.849),.641)
        for w,h in ((.13,.927),(.927,.13)):
            r.block(GREY,x,1.016,z+s*.897,w,h,.096)
        r.round(YELLOW,(x,1.016,z+s*.945),(x,1.016,z+s*1.013),.135)
    for j in range(3):
        for k in range(3-j):r.block(YELLOW,4.167,.14+.125*j,-.986+U*(k+.5*j),.613,.122,.303)

def medical(r):
    r.deck(-6.598,-1.154,-.788,1.66,top=2.66)
    r.deck(-1.154,2.23,-1.335,1.094,top=2.66)
    r.deck(-1.152,2.042,-1.342,1.104,2.825,5.194)
    for x in (-5.31,-2.938,.26):r.strip(x,.048,2.66)
    r.strip(.56,.022,5.194)
    r.partition(-3.884,1.232,5.274,TURQ,height=2.482)
    r.partition(.433,.982,3.042,TURQ,2.903,2.195)
    r.partition(.495,1.033,3.312,TURQ,height=2.477)
    r.table(.437,-.08,BLUE,width=1.871)
    r.register(.865,-.08)
    r.chair(.875,.622,TURQ)
    # The disc has an unlit, open-bottomed black recess behind MEDOOR.
    # Line the actual reveal, well behind the moving door and its hinge.
    x=2.875
    r.threshold(x,-1.409,3,.059)
    r.batch(x,1,.106)
    r.block(CREAM,x,1.824,-.344,1.237,.075,1.637)
    r.block(LIGHT,x,1.766,-.383,.777,.041,.178)
    r.lamps.append((x,1.731,-.383))
    for s in (-1,1):
        for y,h,c in ((.307,.496,BLUE),(.607,.104,TURQ),(1.221,1.124,WHITE)):
            r.block(c,x+s*.596,y,-.305,.051,h-.002,1.557)
    r.block(GREY,x,.917,.401,1.134,1.716,.107)
    for s in (-1,1):
        u=x+s*.265
        r.block(WHITE,u,.904,.319,.519,1.648,.056)
        r.block(BLUE,u,1.266,.276,.399,.545,.031)
        r.block(TURQ,u,1.266,.249,.333,.48,.024)
        r.block(GREY,u-s*.168,.802,.248,.053,.217,.087)
        r.block(BLUE,u,.198,.283,.517,.151,.021)
    for x in (-5.312,-4.534,-3.756,-2.978):r.chair(x,.647,TURQ)
    # Wall-height equipment cabinet and the red first aid case.
    for x,y in ((-1.95,.078),(.125,2.903)):
        r.table(x,.128,WHITE,y)
        for j in range(2):r.block(BLUE,x,y+.255+j*.242,-.175,.384,.065,.052)
        r.block(RED,x,y+1.067,.128,.956,.634,.412)
        for s in (-1,1):
            for w,h in ((.126,.454),(.454,.126)):
                r.block(WHITE,x,y+1.067,.128+s*.213,w,h,.014)
        r.block(RED,x,y+1.45,.128,.359,.132,.118)

def police(r):
    r.deck(-4.527,-1.795,-2.652,2.395)
    r.deck(-1.7,1.216,-.837,2.305)
    r.deck(-1.7,1.216,-.837,2.305,2.34,4.67)
    for y in (0,2.34):
        r.strip(-.31,.444,2.25 if not y else 4.67)
        r.partition(-.332,1.661,2.412,BLUE,.078+y)
        r.table(-.25,.334,BLUE,y+.078,1.874)
        r.register(-.456,.334,y+.828)
        r.chair(-.456,1.085,INK,y+.078)
        r.block(RED,.247,y+.889,.334,.57,.122,.403)
        r.block(WHITE,.247,y+.962,.334,.518,.024,.373)
    for s in (-1,1):
        r.strip(-3.201,s*1.626)
        r.chair(-2.987,s*1.158,BLUE,s=-s)
    r.block(FLOOR,-3.38,1.089,-.143,1.921,2.022,.799)
    for s in (-1,1):
        for row in range(3):
            for j in (-1,0,1):
                r.block(GREY,-3.38+j*.62,.469+row*.614,-.143+s*.444,.592,.591,.089)
                r.block(INK,-3.38+j*.62,.581+row*.614,-.143+s*.505,.344,.067,.041)

def tower(r):
    r.deck(-3.71,3.71,-.884,2.747)
    r.deck(-1.809,1.809,-2.769,-.884)
    r.deck(-3.71,3.71,-.9,2.747,2.477,4.687)
    r.deck(-1.821,1.821,-2.752,-.9,2.477,4.687)
    for y in (0,2.477):
        r.strip(0,-1.448,2.25 if not y else 4.687)
        r.partition(0,1.515,2.686,RED,.078+y)
        r.table(0,-.15,WHITE,y+.078,1.875)
        r.register(0,-.15,y+.828)
        for s in (-1,1):
            r.strip(s*2.6,.95,2.25 if not y else 4.687)
            r.block(BLUE,s*1.645,y+1.136,1.513,.604,2.116,.604)
            for k in range(3):r.chair(s*(2.104+.625*k),.299,RED,y+.078)
    # The same palette covers the round lift column and the octagonal
    # lookout. Leave sightlines open through the wraparound glazing.
    r.round(GREY,(0,4.76,.937),(0,9.42,.937),.256)
    for j in range(2):
        r.round(RED,(0,6.294+1.627*j,.937),(0,6.472+1.627*j,.937),.453)
    r.deck(-1.818,1.818,-.891,2.76,9.413,11.675)
    r.strip(0,.954,11.675)
    r.round(BLUE,(0,9.491,.937),(0,10.312,.937),.668)
    r.round(WHITE,(0,10.312,.937),(0,10.438,.937),.834)
    for s in (-1,1):r.chair(s*1.22,.907,RED,9.491)

def wall_returns(rows,bank_wing=False):
    # Disc buildings often have just one outward face on their walls.
    # Reverse the solid jambs and wall faces using the *same* edge vertices,
    # keeping windows and doors cut out. Backface culling sees one side only.
    faces=[]
    for paint,c,v,ix,*_ in rows:
        if paint or c.hex() not in ('fafafaff','00548cff','212121ff','828282ff'):continue
        if bank_wing and c.hex()=='00548cff' and len(v)==48 and len(ix)==72:continue
        tri=v[ix.reshape(-1,3),:3].astype(float)
        normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        area=np.linalg.norm(normal,axis=1)
        mask=(np.abs(normal[:,1])<.012*area)&(area>1e-8)
        if not mask.any():continue
        xyz=tri[mask,::-1].reshape(-1,3)
        direction=-np.repeat(normal[mask]/area[mask,None],3,axis=0)
        faces.append(np.column_stack((xyz,direction,np.full(len(xyz),.434),np.full(len(xyz),.914))))
    if not faces:return []
    v=np.vstack(faces)
    return [('windowFitting',bytes.fromhex(CREAM+'ff'),v,np.arange(len(v)),np.eye(4),(0,0,b''))]

def register(G,track,matrix):
    # Each live kit is built once. Static buildings in the opening reuse
    # its GPU buffers; the three assembling houses also need section meshes.
    builders={'post':post,'store':store,'haus1':lambda r:home(r,1),
              'haus2':lambda r:home(r,2),'haus3':lambda r:home(r,3),
              'bank':bank,'medical':medical,'ps-main':police,'infocen':tower}
    moving={}
    for mode,(name,build) in enumerate(builders.items(),190):
        if not G.get(name):continue
        room=Room()
        build(room)
        key='~inside_'+name
        G[key]=room.render()[None]+wall_returns(G[name],name=='bank')
        track(key,matrix(),0,1,mode)
        if name in ('post','store','haus1'):moving[name]=room
        else:track(key,G[name][0][4])
    return moving

def attached(room,keys):
    if room is None:return {}
    centers=(np.asarray(keys)+.5)*(1.64,.82,1.64)-(.12,.01,.25)
    def nearest(xyz):
        return keys[np.argmin(np.sum((centers-xyz)**2,axis=1))]
    return room.render(nearest)
