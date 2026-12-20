from inspectscene import *
from math import *
tri=[]
for tex,col,v,ix,_ in g['isle_hi']:
    if tex=='water2x.gif':continue
    for a in v[ix.reshape(-1,3)]:
        mat=(a[1:]-a[0])[:,[0,2]]
        if abs(np.linalg.det(mat))>.00001:
            tri.append((a,np.linalg.inv(mat),tex or col))
T=np.stack([x[0] for x in tri])
orig=T[:,0]
inv=np.stack([x[1] for x in tri])
def surface(x,z):
    uv=np.einsum('ij,ijk->ik',[x,z]-orig[:,[0,2]],inv)
    ok=(uv[:,0]>=-1e-5)&(uv[:,1]>=-1e-5)&(uv.sum(axis=1)<=1.0001)
    if not ok.any():return -1.875,'water'
    h=orig[:,1]+np.sum(uv*(T[:,1:,1]-orig[:,1,None]),axis=1)
    i=np.argmax(np.where(ok,h,-1000))
    return h[i],tri[i][2]
def shoreline():
    sea=-1.875
    d=np.full((1024,1024),14.,dtype='f')
    for a,_,_ in tri:
        if a[:,1].min()>sea or a[:,1].max()<sea:continue
        pts=[]
        for p,q in zip(a,np.roll(a,1,0)):
            if (p[1]>sea)!=(q[1]>sea): pts.append((p+(q-p)*((sea-p[1])/(q[1]-p[1])))[[0,2]])
        if len(pts)!=2:continue
        x,z=pts[0];dx,dz=pts[1]-pts[0]
        i,j=np.maximum(0,((np.min(pts,0)+128-14)*4).astype(int))
        u,w=np.minimum(1024,((np.max(pts,0)+128+14)*4).astype(int)+1)
        zz,xx=np.ogrid[j:w,i:u]
        a=xx/4.-127.875-x;b=zz/4.-127.875-z
        t=np.clip((a*dx+b*dz)/(dx*dx+dz*dz+1e-8),0,1)
        d[j:w,i:u]=np.minimum(d[j:w,i:u],np.hypot(a-t*dx,b-t*dz))
    # Green is a second, independent point-sampled grid. Choose the colour
    # of each entire 5/16-unit square from its centre on the original ground.
    # Only reassign the three shared terrain finishes. Never repaint a road.
    ids={'sandredx.gif':2,'grassx.gif':3,'946b00ff':10}
    labels=np.zeros(d.shape,dtype='uint8')
    top=np.full(d.shape,-np.inf)
    for (a,invmat,finish) in tri:
        if finish not in ids:continue
        q=a[:,[0,2]]*3.2+511.5
        x,z=np.maximum(0,np.floor(q.min(0)).astype(int))
        x1,z1=np.minimum(1024,np.ceil(q.max(0)).astype(int)+1)
        if x1<=x or z1<=z:continue
        j,i=np.mgrid[z:z1,x:x1]
        u,v=((np.stack([i,j],-1)-q[0])/3.2@invmat).transpose(2,0,1)
        h=a[0,1]+(a[1,1]-a[0,1])*u+(a[2,1]-a[0,1])*v
        part=np.s_[z:z1,x:x1]
        mask=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)&(h>top[part])
        top[part][mask]=h[mask]
        labels[part][mask]=ids[finish]
    print('terrain cells',[(k,int((labels==k).sum())) for k in ids.values()])
    return np.stack([d/14*255,labels,d*0,d*0+255],2).astype('uint8').tobytes()
if __name__=='__main__':
    for z in [-38,-41,-44,-48,-50,-52,-54,-56,-58,-60,-62,-64]:
        print(z,' '.join('%s:%s%.1f'%(x,surface(x,z)[1][:1],surface(x,z)[0]) for x in [-30,-26,-22,-19,-16,-14,-12,-9,-6,0,6,12,20]))

