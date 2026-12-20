import scenery
from scenery import *
import shutil
def pack():
    slabs=[]
    for (reg,mat,col),l in batches.items():
        vs=np.concatenate(l).reshape(-1,3,3)
        normals=np.cross(vs[:,1]-vs[:,0],vs[:,2]-vs[:,0])
        good=np.linalg.norm(normals,axis=1)>1e-8
        vs=vs[good];normals=normals[good]
        normals/=np.linalg.norm(normals,axis=1,keepdims=True)
        data=np.zeros((len(vs),3,8),dtype='<f4')
        data[:,:,:3]=vs
        data[:,:,3:6]=normals[:,None,:]
        if (reg,mat,col) in grassNormals:
            # Reuse the exact cap-triangle filter applied to the positions.
            smooth=np.concatenate(grassNormals[(reg,mat,col)]).reshape(-1,3,3)
            data[:,:,3:6]=smooth[good]
        if mat in (73,74):
            # One local polar print per dish, with analytic curved normals.
            xz=data[:,:,[0,2]]
            uv=(xz-(xz.min((0,1))+xz.max((0,1)))*.5)/(np.ptp(xz[:,:,0])*.5)
            data[:,:,6:]=uv
            data[:,:,[3,5]]=uv*.46
            data[:,:,4]=1.
            data[:,:,3:6]/=np.linalg.norm(data[:,:,3:6],axis=-1,keepdims=True)
        for j in range(0,len(data),21000):
            block=data[j:j+21000].reshape(-1,8)
            x,z=block[:,[0,2]].mean(0)
            r=np.linalg.norm(block[:,[0,2]]-[x,z],axis=1).max()
            slabs.append(struct.pack('<II4sfff',len(block),mat,bytes.fromhex(col+'ff'),x,z,r)+block.tobytes())
    path=Path('playtest/Engine/Island.bin')
    path.write_bytes(struct.pack('<II',0x49534c45,len(slabs))+shoreline()+b''.join(slabs))
    print(len(slabs),'batches;', sum((len(b)-24)//96 for b in slabs),'triangles;',path.stat().st_size,'bytes')
if __name__=='__main__':pack()

