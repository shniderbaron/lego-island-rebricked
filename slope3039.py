"""2 x 2 slope with a one-stud rear shelf. Dimensions in stud pitches.
The print paths and the hit centre use the same tangent plane on the ABS."""
from math import sin,cos,pi,sqrt
RED='d21a20';DARK='10243b';WHITE='faf8ed';BLUE='073795';YELLOW='ffcb08'

def slope(s,x,y,z,pitch,style,color=WHITE,key=0):
    if key:s.key=key
    p=pitch
    # Side profile. Twenty LDUs pitch, twenty-four high, four at the toe.
    outline=[(0,-1),(-1.2,-1),(-1.2,0),(-.2,1),(0,1)]
    def edge(side,scale):
        return [(x+p*side,y+p*(-.55+(h+.55)*scale),z+p*v*scale) for h,v in outline]
    rows=[edge(u,w) for u,w in [(-.996,.973),(-.979,1),(.979,1),(.996,.973)]]
    for row in (rows[0],rows[-1]):s.poly(row,color)
    for a,b in zip(rows,rows[1:]):
        for j in range(5):s.poly([a[j-1],a[j],b[j],b[j-1]],color)
    for side in (-1,1):s.post(x+p*side*.5,y-p*1.38,y-p*1.2,z-p*.50,.30*p,color)
    # u,v measured in stud pitches on the actual face. No generated texture.
    def pt(u,v,h=0):
        return x+u*p,y+p*(-.7+(v-h-.008)/sqrt(2)),z+p*(.5+(v+h+.008)/sqrt(2))
    def shape(pts,c,h=0,mat=0):
        s.poly([pt(u,v,h) for u,v in pts],c,mat)
    def quad(a,b,c,d,col,h=.0,mat=0):shape([(a,b),(c,b),(c,d),(a,d)],col,h,mat)
    def dot(u,v,r,c,h=.01,mat=0):
        shape([(u+r*cos(i*pi/16),v+r*sin(i*pi/16)) for i in range(32)],c,h,mat)
    if key:
        # Bracket the projected face rather than inheriting the old square mask.
        a,b,_=s.proj(*pt(0,0))
        q=[s.proj(*pt(u,v)) for u in (-.95,.95) for v in (-.66,.66)]
        kit=s
        while hasattr(kit,'kit'):kit=kit.kit
        kit.anchors[key]=(a,b,max(abs(l-a) for l,t,d in q),max(abs(t-b) for l,t,d in q))
    if style=='screen':
        quad(-.91,-.61,.55,.61,DARK)
        quad(-.83,-.52,.47,.52,'5acf85',.007)
        quad(-.79,-.48,.43,.48,'125744',.012)
        for j,line in enumerate(['11011101101','101010111','11100111101','101101','11101111001']):
            for k,b in enumerate(line):
                if b=='1':
                    u,v=-.73+k*.10,-.38+j*.168
                    quad(u,v,u+.079,v+.085,'b3fcad',.022,1)
        for j,c in enumerate((RED,YELLOW,'18452f')):
            v=-.377+j*.377
            dot(.747,v,.152,DARK)
            dot(.747,v,.116,c,.017)
    elif style=='plane':
        quad(-.86,-.61,.86,.61,DARK)
        quad(-.8,-.55,.8,.55,RED,.01)
        shape([(-.71,.03),(.68,-.46),(.03,.4)],WHITE,.02)
        shape([(-.33,.19),(.68,-.46),(-.29,.47)],'96c8ed',.025)
        shape([(-.33,.19),(.68,-.46),(.04,.4)],'d7ecff',.029)
    elif style=='mix':
        colors=['e82419','ff9a16','ffda14','6ec01c','00b48b','07b6ff','0d53cc','6b34b9']
        quad(-.94,-.62,.94,.62,BLUE)
        for j,c in enumerate(colors):quad(-.87+.2175*j,-.55,-.87+.2175*(j+1),.55,c,.012)
        for j in range(3):
            u=-.55+.55*j;v=.27-.27*j
            quad(u-.04,-.48,u+.04,.48,DARK,.022)
            quad(u-.158,v-.115,u+.158,v+.115,DARK,.028)
            quad(u-.13,v-.036,u+.13,v+.02,WHITE,.037)
    elif style=='sun':
        dot(0,0,.61,BLUE)
        dot(0,0,.265,YELLOW,.02,1)
        for i in range(10):
            a=i*pi/5
            shape([(r*cos(a)-t*sin(a),r*sin(a)+t*cos(a)) for r,t in
                   ((.34,-.041),(.53,-.044),(.53,.044),(.34,.041))],YELLOW,.018,1)
    elif style=='moon':
        dot(0,0,.61,BLUE)
        dot(0,0,.54,WHITE,.02)
        dot(.04,-.02,.4,BLUE,.03)
        dot(-.1,-.12,.389,WHITE,.04)
    elif style=='info':
        # One ink plane. Adjacent edges, no stacked disks fighting for depth.
        def rim(i,r):
            return (r*cos(i*pi/16),r*sin(i*pi/16))
        for i in range(32):
            shape([rim(i,.635),rim(i+1,.635),rim(i+1,.58),rim(i,.58)],DARK,.01)
        dot(0,0,.58,WHITE,.01)
        dot(0,-.331,.116,RED,.03)
        quad(-.18,-.127,.109,.018,RED,.03)
        quad(-.082,-.081,.109,.36,RED,.04)
        quad(-.17,.264,.183,.38,RED,.05)
    if key:s.key=0
