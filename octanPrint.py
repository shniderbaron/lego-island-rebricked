"""Restore the two original Octan prints in their existing texture coordinates.
The sign and the pump tile have different UV aspect ratios. All outline
landmarks below are in the 128-square original print's coordinates.
"""
from PIL import Image, ImageDraw
from functools import lru_cache
import numpy as np

@lru_cache(None)
def ink(square):
    scale=(14,14) if square else (24,8)
    w,h=[128*x for x in scale]
    paper=(250,250,250,255);black='#131919';red='#cf1021';green='#007739'
    tex=Image.new('RGBA',(w,h),paper)
    pen=ImageDraw.Draw(tex)
    def shape(start,*edges,fill):
        a=np.asarray(start,float)
        v=[a]
        for row in edges:
            b=np.array(row).reshape(-1,2)
            if len(b)==3:
                for t in np.arange(1,49)/48:
                    v.append(a*(1-t)**3+3*b[0]*t*(1-t)**2+3*b[1]*t*t*(1-t)+b[2]*t**3)
            a=b[-1]
            v.append(a)
        pen.polygon([tuple(q) for q in np.asarray(v)*scale],fill=fill)
    # Two leaves separated by the narrow reverse S in the source print.
    for f in [0,1]:
        tint=black if f==0 else red
        def lobe(p,*rows,fill):
            def convert(row):
                a=np.array(row).reshape(-1,2)
                if f:a=128-a
                a=(a-64)*([.736,.518] if square else [.228,.639])+([63,50] if square else [16.75,65])
                return a.reshape(-1)
            shape(convert(p),*(convert(r) for r in rows),fill=fill)
        lobe((12,27),(32,12,62,22,64,64),(66,96,84,108,103,114),(66,145,0,120,0,64),(0,51,4,37,12,27),fill=black)
        lobe((13,30),(34,16,60,28,61,64),(63,95,79,109,97,114),(61,139,3,117,3,64),(3,52,6,39,13,30),fill=green if not f else red)
    def transform(p):
        a=np.array(p).reshape(-1,2)
        if square:a=(a-[38,24])*[1.055,.266]+[17,91]
        return (a*scale).reshape(-1).tolist()
    def oval(rect,c):pen.ellipse(transform(rect),fill=c)
    def letter(p,*rows,fill):
        def orig(a):return (np.array(transform(a)).reshape(-1,2)/scale).reshape(-1)
        shape(orig(p),*(orig(row) for row in rows),fill=fill)
    for rect,c in [((38,23,59.7,106),black),((38.85,25.4,58.85,103.6),red),
                   ((43.9,39.7,53.8,89.3),black),((44.7,42.3,53,86.7),paper)]:oval(rect,c)
    for d,c in ((0,black),(.83,red)):
        letter((74-d,47+d*2),(66,31+4*d,59.4+d,48,59.4+d,73),(59.4+d,99,66,114-4*d,74-d,99-d*2),
               (74-d,80+5*d),(70,93+4*d,65.5-d,87,65.5-d,73),(65.5-d,57,70,52-4*d,74-d,65-5*d),fill=c)
    for d,c in ((0,black),(.82,green)):
        letter((74.9+d,41+3*d),(77+d,41+3*d),(77+d,30+2*d),(83.8-d,23+4*d),(83.8-d,41+3*d),
               (87.5-d,41+3*d),(87.5-d,59-3*d),(83.8-d,59-3*d),(83.8-d,81),
               (83.8-d,87+3*d,85.3,89+3*d,87.6-d,84+4*d),(87.6-d,102-2*d),
               (81,112-4*d,77+d,102,77+d,86),(77+d,59-3*d),(74.9+d,59-3*d),fill=c)
    for d,c in ((0,black),(.8,green)):
        oval((88.2+d,40+2.9*d,104-d,105.7-2.9*d),c)
        pen.rectangle(transform((100.3+d,41+3*d,106.5-d,104-3*d)),fill=c)
    oval((93.3,56.5,101.6,89.4),black);oval((94.1,59.4,100.8,86.6),paper)
    for d,c in ((0,black),(.8,green)):
        letter((108.5+d,41+d*3),(114.4-d,41+d*3),(114.4-d,48+6*d),(118,33+4*d,124.6-d,37,124.6-d,60),
               (124.6-d,104-3*d),(118.8+d,104-3*d),(118.8+d,66),(118.8+d,53-4*d,114.5-d,53-4*d,114.5-d,69),
               (114.5-d,104-3*d),(108.5+d,104-3*d),fill=c)
    img=tex.resize((896,896) if square else (1536,512),Image.Resampling.LANCZOS)
    return (*img.size,img.tobytes())
