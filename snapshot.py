from pathlib import Path as P
import numpy as np,struct,collections
from functools import lru_cache
def load(path):
    data=P(path).read_bytes();offset=0;g=collections.defaultdict(list)
    while offset<len(data):
        name,paint,mat,col,n,i=struct.unpack_from('<64s64s64s4sII',data,offset);offset+=204
        m=np.frombuffer(mat,'<f4').reshape(4,4)
        v=np.frombuffer(data,'<f4',n*8,offset).reshape(n,8);offset+=n*32
        ix=np.frombuffer(data,'<u4',i,offset);offset+=i*4
        w,h=struct.unpack_from('<II',data,offset);offset+=8
        img=(w,h,data[offset:offset+w*h*4]);offset+=w*h*4
        if n and i:g[name.split(b'\0')[0].decode('latin1')].append((paint.split(b'\0')[0].decode('latin1'),col,v,ix,m,img))
    return g
if __name__=='__main__':
    g=load('atelier/snapshot.dat')
    print(len(g),len([s for s in g if '@' in s]))
    print(list(g)[:12],list(g)[-15:])
    for k in ['@00_00','@00_03','@48_00','@11_01','@50_01','isle_hi','body']:
        for p,c,v,i,m,img in g[k][:3]:print(k,p,c.hex(),len(v),len(i),m[3],img[:2],v[:,6:].min(0),v[:,6:].max(0))
