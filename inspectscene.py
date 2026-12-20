import numpy as np
import sys,re,collections
from pathlib import Path
p=Path('playtest/world-27000.txt')
f=p.open(encoding='latin1')
cam=np.fromstring(next(f),sep=' ').reshape(4,4)
g={}
for row in f:
    name,tex,col,mat,vertices,index=row.split('|')
    M=np.fromstring(mat,sep=' ').reshape(4,4)
    v=np.fromstring(vertices,sep=' ').reshape(-1,3)
    ix=np.fromstring(index,sep=' ',dtype=int)
    w=v@M[:3,:3]+M[3,:3]
    g.setdefault(name,[]).append((tex,col,w,ix,M))
def b(x):return ' '.join(f'{y:.2f}' for y in x)
def bound(v):return b(v.min(0))+' to '+b(v.max(0))
if __name__=='__main__':
    print('camera',cam)
    if len(sys.argv)==1:
        print(' '.join(sorted(g.keys())))
        print('textures',' '.join(sorted({tex for a in g.values() for tex,*rest in a})))
    else:
        for n,a in g.items():
            if re.search(sys.argv[1],n,re.I):
                print(n,len(a),bound(np.vstack([r[2] for r in a])),','.join(sorted(set(r[0] for r in a if r[0]))))
                if len(sys.argv)>2:
                    for tex,col,w,ix,M in a: print(tex or col,len(w),bound(w))

