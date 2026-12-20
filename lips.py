"""Bake the disc's own phoneme prints into opening-only head tracks."""
from collections import defaultdict
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import re
import struct

import numpy as np
from PIL import Image
import cast
from lipcues import CUES

# Visemes are numbered by the source actor's FLC frame, not the opening.
# The first row includes the whole moving lower face, including Papa's
# moustache, Mama's lip outline and the Brickster's chin.
PRINTS={
    0: (80, {
        'SPZ011PE':dict(A=5, U=13, S=3, M=2, H=21),
        'SPZ004PE':dict(E=1), 'SPZ005PE':dict(O=3)}),
    1: (78, {'SPZ004MA':dict(A=4, E=25, O=17, U=10, S=9, M=3, H=40)}),
    2: (70, {'SPZ004PA':dict(A=74, E=80, O=11, U=69, S=73, M=83, H=82)}),
    6: (76, {'SJA004BR':dict(A=17, E=109, O=7, U=7, S=22, M=2, H=108)}),
}

def phonemes():
    # LocalBuilder stages the bake in a child directory of the installation.
    root=Path(__file__).resolve().parent.parent
    game=root/'GameData'
    source=game/'LEGO'/'Scripts'/'Isle'/'ISLE.SI'
    names={key for _,actor in PRINTS.values() for key in actor}
    data=source.read_bytes()
    ids={}
    for tag in re.finditer(rb'LegoPhonemePresenter\0{5}([A-Za-z0-9]+)_Pho_[0-9]+\0',data,re.I):
        name=tag[1].decode('ascii').upper()
        if name in names:
            ids[struct.unpack_from('<I',data,tag.end())[0]]=name
    if set(ids.values())!=names:
        raise ValueError('Missing island dialogue: '+str(names-set(ids.values())))
    # Each MxCh record contains a dirty-rectangle list, then one FLIC frame.
    # Keep only the first copy; the SI file repeats some packets at seek points.
    payload=defaultdict(bytearray)
    last={}
    for tag in re.finditer(b'MxCh',data):
        size,flags,key,t,n=struct.unpack_from('<IHIiI',data,tag.end())
        if key not in ids or not n or t<=last.get(key,-2):continue
        p=tag.end()+18
        if size!=n+14 or p+n>len(data) or n>131072:
            raise ValueError('Incomplete dialogue record')
        if t<0:
            if n!=128 or struct.unpack_from('<H',data,p+4)[0]!=0xaf12 or struct.unpack_from('<HHH',data,p+8)!=(128,128,8):
                raise ValueError('Unexpected face dimensions')
        else:
            p+=4+16*struct.unpack_from('<I',data,p)[0]
            if p+16>tag.end()+4+size or struct.unpack_from('<H',data,p+4)[0]!=0xf1fa:
                raise ValueError('Bad dialogue frame')
        payload[ids[key]].extend(data[p:tag.end()+4+size])
        last[key]=t
    return payload

@lru_cache(maxsize=1)
def face_names():
    streams=phonemes()
    names={}
    for actor,(row,clips) in PRINTS.items():
        native=f'@{actor:02}_03'
        head=cast.G[native]
        front,=[i for i,p in enumerate(head) if p[-1][0]]
        label,color,verts,indices,local,texture=head[front]
        if texture[:2]!=(128,128):
            raise ValueError('Unexpected face texture for '+native)
        names[actor,'R']=native
        for clip,codes in clips.items():
            with Image.open(BytesIO(streams[clip]),formats=['FLI']) as movie:
                for code,frame in sorted(codes.items(),key=lambda v:v[1]):
                    movie.seek(frame)
                    # DIB rows in the game are bottom-up. Hold the actor's
                    # own brows, eyes and hair independent of other dialogue.
                    rgba=np.asarray(movie.convert('RGBA'))[::-1]
                    pixels=texture[2][:row*512]+rgba[row:].tobytes()
                    # A reserved cast index preserves the native head label,
                    # finish and texture projection in both renderer passes.
                    key=f'@{600+actor*10+"AEOUSMH".index(code)}_03'
                    if key in cast.G:raise ValueError('Cast slot in use: '+key)
                    cast.G[key]=list(head)
                    cast.G[key][front]=(label,color,verts,indices,local,(128,128,pixels))
                    names[actor,code]=key
    return names

def intervals(actor,start,end):
    """Expand groups of poses onto the same clock used by the Fly.cam tracks."""
    cursor=start
    for lo,hi,poses in CUES[actor]:
        if lo>=end or hi<=start:continue
        if not poses or lo>=hi or lo<cursor-1.e-6 and lo>start:
            raise ValueError('Invalid dialogue cue '+str((actor,lo,hi,poses)))
        if lo>cursor:yield cursor,lo,'R'
        times=np.linspace(lo,hi,len(poses)+1)
        for a,b,c in zip(times,times[1:],poses):
            if a<end and b>start:yield max(a,start),min(b,end),c
        cursor=hi
    if cursor<end:yield cursor,end,'R'

def person(i,frames,start,end,mode=2):
    if mode!=2 or i not in CUES or not any(a<end and b>start for a,b,_ in CUES[i]):
        return cast.person(i,frames,start,end,mode)
    mats=np.array(frames)
    mats[:,2]=mats[:,0]
    for part in range(10):
        if part!=3:cast.track(f'@{i:02}_{part:02}',mats[:,part],start,end,mode)

    # Quantize only the choice of face. Linear interpolation on subdivisions
    # of the original rig clock keeps the head and hair perfectly registered
    # even while Pepper flips the board. DrawCast uses [start, end), so the
    # outgoing face stops exactly as its replacement appears.
    steps=len(mats)-1
    if steps<1:raise ValueError('Dialogue requires animated joints')
    stride=max(1,round(200*(end-start)/steps))
    clock=np.linspace(start,end,steps*stride+1)
    keys=face_names()
    runs=[]
    for a,b,code in intervals(i,start,end):
        stop=round((b-start)/(end-start)*(len(clock)-1))
        if runs and runs[-1][0]==code:runs[-1]=(code,stop)
        else:runs.append((code,stop))
    first=0
    for code,stop in runs:
        if stop<=first:continue
        # Preserve exact body sample positions with fewer keys in long rests.
        delta=int(np.gcd(np.gcd(first,stop),stride))
        tick=np.arange(first,stop+1,delta)
        k=np.minimum(tick//stride,steps-1)
        a=((tick-k*stride)/stride)[:,None,None]
        heads=mats[k,3]*(1-a)+mats[k+1,3]*a
        cast.track(keys[i,code],heads,clock[first],clock[stop],mode)
        first=stop
    if first!=len(clock)-1:raise ValueError('Uncovered face interval')

