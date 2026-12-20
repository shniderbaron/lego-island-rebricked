"""Compile the native cast, meshes, animations and original costume prints."""
from snapshot import *
from math import cos,sin,pi,atan2,hypot,sqrt
from PIL import Image,ImageDraw
from terrain import surface
G=load('studio/snapshot.dat')
from inspectscene import g as world
# Restore surfaces omitted by the directional-shadow pass. The UVs for water
# are generated in world space by the lagoon shader.
for key,objects in world.items():
    if key in ['head','body','infohat','infogron'] or key.startswith(('leg-','claw-','arm-')):continue
    for paint,col,pos,ix,transform in objects:
        if col[-2:]=='ff' and 'water' not in paint:continue
        w=pos[ix.reshape(-1,3)]
        normals=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0])
        normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-7)
        v=np.zeros((len(w),3,8))
        v[:,:,:3]=(w-transform[3,:3])@np.linalg.inv(transform[:3,:3])
        v[:,:,3:6]=(normals@transform[:3,:3].T)[:,None]
        if 'water' in paint:
            v[:,:,3:6]=[0,1,0]
            for axis in (0,2):
                far=v[:,:,axis]
                far[abs(far)>300]*=5.
        G[key].append((paint,bytes.fromhex(col),v.reshape(-1,8),np.arange(len(v)*3),transform,(0,0,b'')))
parts=['body','infohat','infogron','head','arm-lft','arm-rt','claw-lft','claw-rt','leg-lft','leg-rt']

def assembled_waist(rows,seat):
    # The hip and shirt share an origin. Their mating plane is the bottom
    # of the shirt, above the crossbar and the central hinge. Both hidden
    # connector posts are separate triangles on the upper side of that plane.
    result=[]
    for paint,col,v,ix,m,img in rows:
        triangles=ix.reshape(-1,3)
        keep=np.max(v[triangles,1],axis=1)<=seat+.001
        if keep.all():
            result.append((paint,col,v,ix,m,img))
        elif keep.any():
            used,indices=np.unique(triangles[keep].reshape(-1),return_inverse=True)
            result.append((paint,col,v[used],indices.astype(ix.dtype),m,img))
    return result

# Filter before any costume or boat crew is cloned. The source mesh in the
# disc files is untouched, including the posts on a detached pair of legs.
for key in list(G):
    if key.startswith('@') and key.endswith('_02') and key[:-2]+'00' in G:
        seat=min(float(row[2][:,1].min()) for row in G[key[:-2]+'00'])
        G[key]=assembled_waist(G[key],seat)

def molded_leg():
    # Local dimensions and socket spacing from the high-detail leg on the
    # disc. Keep the bind pivot, shoe length and ankle break of the cast.
    left,right=-.12939356,.13808430
    bottom,toe,knee,top=-.44042772,-.3258,-.101385,.1171332
    nose,shin,back=-.18420595,-.0696,.12142033
    centers=(-.2881,.0129)
    cx=.0009
    radius=.0955
    groups=[[],[]]
    def unit(v):
        return np.array(v)/np.linalg.norm(v)
    def patch(q,normal,inside=0,facing=None):
        # A circular aperture reduces to a triangle at its two poles.
        q=np.array(q)
        normals=np.broadcast_to(normal,q.shape)
        for ids in ([0,1,2],[0,2,3]):
            a,b,c=q[ids]
            face=np.cross(b-a,c-a)
            if np.linalg.norm(face)<1e-10:continue
            if np.dot(face,normals[ids].sum(0) if facing is None else facing)<0:ids=ids[::-1]
            groups[inside].extend(np.column_stack((q[ids],normals[ids],np.zeros((3,2)))))
    def rear(y):
        return sqrt(back**2-max(0.,y)**2)
    def backNormal(y):
        return unit((0,max(0.,y),rear(y)))
    def front(y,mid):
        if mid<toe:return nose
        if mid<knee:return shin
        return -sqrt(.1216**2-y*y) if y>knee else shin
    def frontNormal(y,mid):
        return unit((0,y,front(y,mid))) if mid>knee else (0,0,-1)
    # Slice the shell through both apertures. The upper rim actually follows
    # the curved hip, so its edge is thinner near the waist than at the shin.
    cuts=[bottom,toe,knee,0.,top]
    for y in centers:cuts.extend(y+radius*np.cos(np.linspace(0,pi,21)))
    cuts=sorted(set(cuts))
    for a,b in zip(cuts,cuts[1:]):
        m=(a+b)*.5
        za,zb=front(a,m),front(b,m)
        na,nb=frontNormal(a,m),frontNormal(b,m)
        patch([(left,a,za),(right,a,za),(right,b,zb),(left,b,zb)],[na,na,nb,nb])
        for x,s in [(left,-1),(right,1)]:
            side=[(x,a,za),(x,a,rear(a)),(x,b,rear(b)),(x,b,zb)]
            if b==toe:
                patch([side[0],side[3],(x,b,shin),side[0]],(s,0,0))
                side[3]=(x,b,shin)
            patch(side,(s,0,0))
        center=min(centers,key=lambda y:abs(m-y))
        opening=abs(m-center)<radius
        for edge,sign in [(left,-1),(right,1)]:
            def arcx(y):
                if not opening or abs(y-center)>=radius-1e-9:return cx
                return cx+sign*sqrt(radius*radius-(y-center)**2)
            u,v=arcx(a),arcx(b)
            p=(u,a,rear(a));q=(v,b,rear(b))
            patch([(edge,a,rear(a)),p,q,(edge,b,rear(b))],
                  [backNormal(a),backNormal(a),backNormal(b),backNormal(b)])
            if not opening:continue
            # A shallow rounded lead-in, cylindrical clutch wall and closed
            # socket floor. No decal or coplanar surface spans the opening.
            na=unit((cx-u,center-a,0.));nb=unit((cx-v,center-b,0.))
            pa=p+na*.004-[0,0,.005];qb=q+nb*.004-[0,0,.005]
            lip=[unit(n+[0,0,1]) for n in (backNormal(a),backNormal(b),nb,na)]
            patch([p,q,qb,pa],lip,facing=(0,0,1))
            ra=pa.copy();rb=qb.copy();ra[2]=rb[2]=.018
            patch([pa,qb,rb,ra],[na,nb,nb,na],1)
            patch([ra,rb,(cx,rb[1],.018),(cx,ra[1],.018)],(0,0,1),1)
    # Toe ledge and flat crest.
    patch([(left,toe,nose),(left,toe,shin),(right,toe,shin),(right,toe,nose)],(0,1,0))
    def split_rear(a,b,c,d,normal):
        mid=(cx,a[1],a[2])
        patch([mid,b,c,d],normal)
        patch([mid,d,a,mid],normal)
    split_rear((left,top,rear(top)),(right,top,rear(top)),
               (right,top,front(top,top)),(left,top,front(top,top)),(0,1,0))
    # Recess beneath the foot, with clearance below the lower round socket.
    def rect(x0,x1,y,z0,z1):
        return np.array([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)])
    outer=rect(left,right,bottom,nose,back)
    mouth=rect(-.093,.101,bottom,-.134,.070)
    inner=mouth+[0,.049,0]
    for i in range(4):
        j=(i+1)%4
        if i==2:split_rear(outer[i],outer[j],mouth[j],mouth[i],(0,-1,0))
        else:patch([outer[i],outer[j],mouth[j],mouth[i]],(0,-1,0))
        patch([mouth[i],mouth[j],inner[j],inner[i]],[(0,0,1),(-1,0,0),(0,0,-1),(1,0,0)][i],1)
    patch(inner,(0,-1,0),1)
    return [np.unique(np.asarray(rows,dtype='<f4'),axis=0,return_inverse=True) for rows in groups]

leg_shell=molded_leg()
for key in list(G):
    if key.startswith('@') and key.endswith(('_08','_09')) and G[key]:
        paint,col,_,_,joint,img=G[key][0]
        if paint or any(r[0] or r[1]!=col for r in G[key]):continue
        inset=bytes(int(c*.66) for c in col[:3])+col[3:]
        G[key]=[(paint,c,v,ix.reshape(-1).astype('<u4'),joint,img)
                for c,(v,ix) in zip((col,inset),leg_shell)]
clips={}
for line in P('studio/rig.txt').read_text().splitlines():
    a=line.split()
    if not a:continue
    if a[0]=='Anim':
        key=a[1][3:6]+('p' if a[1].endswith('Pa') else '');cur={};clips.setdefault(key,[]).append(cur)
    elif a[0].lower() in parts and len(a)==13:
        ma=np.eye(4);ma[:,:3]=np.array(a[1:],float).reshape(4,3);cur[a[0].lower()]=ma
def pose(clip,t):
    frames=clips[clip];idx=t%1*len(frames);l=int(idx)%len(frames);r=(l+1)%len(frames)
    a=frames[l];b=frames[r]
    return np.stack([a.get(p,rest[j])*(1-idx%1)+b.get(p,rest[j])*(idx%1) for j,p in enumerate(parts)])
rest=np.stack([G[f'@00_{i:02}'][0][4] for i in range(10)]).astype(float)
TEX={};MESH=[];TRACK=[];INDEX={}
# Original graphics on the native front UVs. Seven two- and three-ink club shirts.
def printshirt(n):
    navy='#152640';red='#d61722';teal='#00938d';gold='#ffcc19';blue='#1752a7';white='#fffdf1'
    img=Image.new('RGBA',(512,512),white);d=ImageDraw.Draw(img)
    poly=lambda c,*p:d.polygon(p,fill=c)
    box=lambda c,*p:d.rectangle(p,fill=c)
    dot=lambda c,x,y,r:d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    line=lambda c,w,*p:d.line(p,fill=c,width=w,joint='curve')
    if n in (0,2,4):
        accent=[red,blue,teal][n//2]
        box(accent,0,116,512,177);box(accent,0,191,512,207)
        box(navy,0,440,512,512);box(accent,5,448,509,468)
        for s in [-1,1]:
            poly(navy,(256,115),(256+s*96,149),(256+s*79,9),(256,4))
            poly(accent,(256,98),(256+s*81,130),(256+s*65,14),(256,11))
        box(navy,244,99,267,460);box('#a9b1bf',251,105,260,463)
        box(navy,254,127,277,164)
        for k in range(2):
            for j in range(4):
                if (k+j)%2==0:box(navy,302+j*26,250+k*26,328+j*26,276+k*26)
        line(navy,9,(99,243),(207,243),(207,346),(154,375),(99,346),(99,243))
        line(navy,8,(99,272),(207,272))
        if n==4:
            for i in range(3):dot(gold,331+28*i,336,10)
    elif n in (1,5):
        dot(navy,256,270,146);dot(teal,256,270,135)
        box(white,0,302,512,512)
        dot(gold,304,217,49)
        poly(white,(152,291),(241,174),(270,291));poly(red,(280,292),(251,152),(360,292))
        for j,col in enumerate([navy,blue,teal]):
            line(col,18,*[(x,309+32*j+int(11*sin(x*.038))) for x in range(116,399)])
        if n==5:
            box(red,0,438,512,476);box(navy,0,484,512,510)
    else:
        for i,c in enumerate([navy,red if n==3 else teal,gold]):
            y=125+59*i
            poly(c,(0,y+106),(512,y-94),(512,y-45),(0,y+155))
        dot(navy,305,294,76);dot(white,305,294,64)
        line(navy,23,(271,262),(336,262),(300,340))
        box(navy,0,429,512,482)
    poly(navy,(155,0),(256,111),(357,0));poly(gold,(180,0),(256,86),(332,0))
    return (256,256,img.resize((256,256),Image.Resampling.LANCZOS).tobytes())
shirts=[printshirt(n) for n in range(7)]
def geom(name):
    if name in INDEX:return INDEX[name]
    start=len(MESH)
    for paint,c,v,i,m,img in G[name]:
        label=name
        if name.startswith('@'):
            index,part=map(int,name[1:].split('_'));label=parts[part]
            if index>=48 and part==0 and paint:img=shirts[index-48];paint='club%d'%index
        if paint in ('octan01.gif','octsq01.gif') and img[:2]==(128,128):
            from octanPrint import ink
            img=ink(paint.startswith('octsq'))
        tid=TEX.setdefault(img,len(TEX)+1) if img[0] else 0
        MESH.append(struct.pack('<III4s32s48s',len(v),len(i),tid,c,label.encode(),paint.encode())+v.astype('<f4').tobytes()+i.astype('<u4').tobytes())
    INDEX[name]=(start,len(MESH)-start);return INDEX[name]
def track(name,poses,start=0,end=100,mode=2):
    first,n=geom(name)
    if not n:return
    poses=np.asarray(poses).reshape(-1,4,4)
    assert np.isfinite(poses).all() and end>start
    TRACK.append(struct.pack('<IIIIff',mode,first,n,len(poses),start,end)+poses[:,:,:3].astype('<f4').tobytes())
def person(i,frames,start,end,mode=2):
    frames=np.array(frames)
    # Bend at the hip axle, not between the waist band and the shirt.
    # The two leg pivots remain independent during sitting and walking.
    frames[:,2]=frames[:,0]
    for j in range(10):track(f'@{i:02}_{j:02}',frames[:,j],start,end,mode)
def matrix(x=0,y=0,z=0,yaw=0,rx=0,rz=0,s=1):
    a,b=cos(yaw),sin(yaw);u,v=cos(rx),sin(rx);l,r=cos(rz),sin(rz)
    m=np.eye(4);m[:3,:3]=np.array([[1,0,0],[0,u,v],[0,-v,u]])@[[l,r,0],[-r,l,0],[0,0,1]]@np.array([[a,0,b],[0,1,0],[-b,0,a]])*s
    m[3,:3]=(x,y,z)
    return m
def rotate(p,js,pivot,**angles):
    point=p[pivot,3,:3].copy() if isinstance(pivot,int) else np.array(pivot)
    p[js]=p[js]@matrix(*-point)@matrix(*point,**angles)
def sit(p,angle=1.56):
    for i in (8,9):rotate(p,[i],i,rx=angle)
def wave(p,side,a):
    rotate(p,[4+side,6+side],4+side,rx=a)
def look(p,a,tilt=0):rotate(p,[1,3],3,yaw=a,rx=tilt)
# The animation manager may have a moving rider in view at snapshot time.
# Do not freeze those vehicles into the permanent island or opening.
roaming_vehicles={'bikebd','bikepg','bikerd','bikesy','motoni','motola','board'}
def stage():
    for name,z in G.items():
        if name in parts or not name or name.startswith(('@','~')) or name in roaming_vehicles or name in ['skate','bike','motobk']:continue
        track(name,z[0][4])
def crowd():
    import random
    from stands import audience_seats
    rng=random.Random(9709)
    players=[12,15,16,35,41,42,43,44,46,9,11,48,49,50,51,52,53,54]
    rng.shuffle(players)
    for x,y,z,paired in audience_seats():
        i=players.pop()
        # Seated leg soles are .310 above the native figure origin.
        # Preserve the full-size rig and keep the feet over the front edge.
        yaw=rng.uniform(-1,1)*(.014 if paired else .061)
        root=matrix(x,y-.309,z+rng.uniform(-.009,.009),yaw)
        freq=rng.randint(3,5);off=rng.random();cycle=rng.uniform(6.6,10.5)
        arm=rng.randrange(2);style=rng.randrange(4);seq=[]
        for t in np.linspace(0,1,181):
            a=(t+off)*2*pi;f=freq*a
            p=rest.copy()
            sit(p)
            strength=(.5+.5*sin(a+1))**1.4
            for side in [0,1]:
                cheer=.56+.16*sin(f*2+side)
                if side==arm or style==2:cheer+=strength*(1.55+.57*sin(f*2+side*.74))
                elif style==3:cheer+=.5+.36*cos(f*2)
                wave(p,side,cheer)
            look(p,.29*sin(a*2)+.1*cos(f),-.07+.08*cos(2*f))
            # Lean the middle row toward the action so high hats clear the
            # arc of the hands behind them throughout the cheering cycle.
            pitch=(-.055+.052*cos(f)*strength) if y==1. else .06+.085*cos(f)*strength
            rotate(p,[0,1,3,4,5,6,7],0,rx=pitch,rz=(.011 if paired else .066)*sin(f))
            seq.append(p@root)
        person(i,seq,0,cycle,1)
def beach():
    from shoreSlopes import CHAIRS
    for j,(x,z,a,s) in enumerate(CHAIRS):
        # Seat top .321, underside of the scaled seated legs .239.
        center=matrix(.52*s*(-1 if j%2 else 1),.082*s,.16*s)@matrix(x,surface(x,z)[0],z,a)
        seq=[]
        for u in np.linspace(0,2*pi,91):
            p=rest.copy();sit(p)
            wave(p,0,1.17+.09*sin(u*2+j));wave(p,1,1.1+.09*cos(u*2+j))
            rotate(p,[0,1,3,4,5,6,7],0,rx=-.52+.04*sin(u*2))
            look(p,.2*sin(u+j),.23)
            seq.append(p@matrix(s=.77*s)@center)
        person([45,49,53,43,9,44,42,10][j],seq,0,5+j*.41,1)
def pedestrians():
    # Gently rounded loops, sampled on the actual terrain triangles.
    routes=[(-12,-50.5,3.9,.66),(3,-49.98,4.7,.59),(18,-50.2,3,.4),(-26.55,-51.15,2.1,.39),
            (-32,-43,2.5,.52),(-12,-34,3,.72),(7,-19,.64,3),(21,-4,.68,2.7),
            (87,25,.55,3.8),(86,-9,.63,2.7),(72.05,-82.09,1.87,.38),(-43,-58,2.5,.72),
            (-68,-34,2.8,.69),(-26,11,.56,2.0),(17,-34,3.5,.67),(43,-47,2.5,.6),
            (-11,-20,3.5,.7),(31.4,14.8,.55,2.25),(43,7,3,.83),(-71,-12,.72,2.9),
            (-31,-31,.61,2.99),(10,26,3.11,.68),(13,-24,1.92,.63),(37,-24.26,2.93,.52)]
    for j,(x,z,w,d) in enumerate(routes):
        i=[49,42,35,53,14,41,48,52,18,13,20,40,50,11,16,51,44,47,36,12,54,43,37,15][j]
        a=np.linspace(0,2*pi,360)+j*1.75
        path=np.stack([x+w*np.cos(a),z+d*np.sin(a)],axis=1)
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        dur=dist[-1]/(1.04+.12*(j%4)); seq=[]
        for u in np.linspace(0,1,round(dur*17)+1):
            b=np.interp(u*dist[-1],dist,a)
            xx=x+w*cos(b);zz=z+d*sin(b);yy,tex=surface(xx,zz)
            yaw=atan2(-w*sin(b),-d*cos(b))
            p=pose('002' if j%3==0 else '001',u*round(dist[-1]/2.05)+j*.175)
            seq.append(p@matrix(xx,yy+.012,zz,yaw,s=.97))
        person(i,seq,0,dur,0)
    # Each street crossing has a dedicated clock shared by all ten bones.
    for j,(i,x,z,dx,dz) in enumerate([(50,21.2,-29,10,0),(12,-7,-43.3,0,-8.05),
                                       (41,1,-24.0,9,0),(46,25.1,22.63,7,0)]):
        seq=[];half=10.5+j*.43
        for tick in range(461):
            t=tick/460*2;side=int(t)%2;v=t%1
            u=min(1,max(0,(v-.21)/.68));w=1-u if side else u
            a=atan2(dx,-dz)+pi*(side+max(0,(v-.89)/.11))
            p=pose('001',u*4+.105)
            blend=easeclip((v-.21)*13)*easeclip((.89-v)*13)
            p=rest*(1-blend)+p*blend
            if v<.21:look(p,.89*sin(2*pi*v/.21))
            xx=x+w*dx;zz=z+w*dz
            seq.append(p@matrix(xx,surface(xx,zz)[0]+.015,zz,a))
        person(i,seq,0,2*half,4+j)
    # Short conversations away from the interactive storefronts.
    for j,(x,z) in enumerate([(-14.4,-40.62),(84.4,27.2),(31.8,-44.65),(-34.7,-52.36)]):
        for k in range(2):
            # Leave space for the full lean in the native talking clips,
            # even when the two independent cycles reach it together.
            seq=[];xx=x+.81*(2*k-1)
            for u in np.linspace(0,1,121):
                p=pose(['008','009','010'][(j+k)%3],u*2+.35*j)
                look(p,.21*sin(2*pi*u*3+j))
                wave(p,k,.53+.53*sin(u*4*pi+k))
                seq.append(p@matrix(xx,surface(xx,z)[0],z,pi*(.5-k)))
            person([35,11,17,42,15,40,45,52][2*j+k],seq,0,5+.43*j+.55*k,0)
def easeclip(t):
    u=min(1,max(0,t));return u*u*(3-2*u)
def save():
    absent=sorted(str(name) for name,(_,count) in INDEX.items() if not count)
    print('Geometry lookup:',len(INDEX),'unique names,',len(absent),'empty groups',*absent,flush=True)
    q=P('playtest/Engine/Cast.bin')
    q.write_bytes(struct.pack('<4I',0x41435452,len(TEX),len(MESH),len(TRACK))+b''.join(struct.pack('<II',x,y)+data for x,y,data in TEX)+b''.join(MESH)+b''.join(TRACK))
    print(len(TEX),len(MESH),len(TRACK),q.stat().st_size)
if __name__=='__main__':
    stage();crowd();beach();pedestrians();save()
