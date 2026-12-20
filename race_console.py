"""Cockpit-mounted progress board, folding course map and three rider markers."""
import io, re, struct
from pathlib import Path
from PIL import Image
import numpy as np
from cast import G,track,matrix

def map_texture(name,index):
    # Read the two map paintings directly from the installed race streams.
    roots=[Path('../GameData'),Path('playtest/GameData')]
    source=next(p for root in roots if (p:=root/'LEGO/Scripts/Race'/(name+'.SI')).is_file())
    data=source.read_bytes()
    bitmap=bytearray()
    for m in re.finditer(b'MxCh',data):
        pos=m.start()+4
        if pos+18>len(data):continue
        length,_,key,_,_=struct.unpack_from('<IHiiI',data,pos)
        if key==index:bitmap+=data[pos+18:pos+length+4]
    img=Image.open(io.BytesIO(bitmap)).convert('RGBA')
    assert img.size==((172,134) if index==5 else (150,118))
    return (*img.size,img.tobytes())

def module(item,cyl):
    from scenery import box,bar
    blue='163248'; black='07121c'; red='dc1721'; silver='c1d2db'; white='eef7fe'; dark='44566a'
    mint='56ffd0';yellow='ffef60';amber='ffc321'
    def dot(c,x,y,z,r):
        cyl(c,(x,y,z+.009),(x,y,z),r,r*.91,N=18)
    def housing():
        box(red,(0,.016,.074),(.712,.190,.105))
        box(dark,(0,.010,.019),(.682,.175,.064))
        box(silver,(0,0,-.009),(.659,.163,.019))
        box(black,(0,-.032,-.020),(.633,.084,.013))
        for y in (-.018,-.048):
            box('243644',(0,y,-.027),(.565,.004,.003))
        # Checkered finish tile. The silver switch shares the instrument's molded lip.
        for a in range(2):
            for b in range(4):
                if (a+b)%2==0:box(white,(.292+a*.012,-.002-b*.017,-.028),(.012,.017,.006))
        for i in range(14):box('485e69',(-.261+.040*i,-.066,-.029),(.024,.005,.004))
        box(blue,(0,.047,-.022),(.647,.062,.026))
        box('a7b8c8',(0,.047,-.038),(.611,.050,.013))
        box(white,(0,.068,-.046),(.601,.005,.003))
        for s in (-1,1):
            cyl(dark,(s*.29,.077,.005),(s*.20,.077,.005),.025,N=18)
            dot(blue,s*.264,.045,-.049,.011)
        # Small three-panel folded map glyph and a tactile groove each side.
        for j,h in enumerate((.034,.025,.034)):
            box(blue,((j-1)*.027,.046,-.049),(.022,h,.006))
        for s in (-1,1):
            for j in range(3):
                box('687e90',(s*(.133+.013*j),.046,-.048),(.006,.025,.005))
    item(160,housing)
    def marker(c,r):
        dot('43280a',0,0,.003,r+.004);dot(c,0,0,-.004,r)
        dot(white,-.003,.004,-.005,r*.29)
    item(161,lambda:marker(yellow,.0125))
    item(162,lambda:marker(amber,.013))
    item(163,lambda:marker(mint,.016))
    item(164,lambda:box(mint,(-.5,0,0),(1,.009,.004)))
    def bezel():
        box(blue,(0,.224,.027),(.578,.462,.052))
        box('c6d7df',(0,.226,.000),(.561,.448,.009))
        box(black,(0,.226,-.006),(.546,.428,.008))
        for side in (-1,1):
            cyl(silver,(side*.196,.01,.006),(side*.283,.01,.006),.021,N=20)
    item(165,bezel)
    for tag,stream,idx in ((166,'JETRACE',5),(167,'CARRACE',16)):
        w,h,raw=map_texture(stream,idx)
        # Map texture has a perspective bezel. UVs below follow the inner four corners.
        window=[(13,9),(161,15),(154,120),(8,107)] if idx==5 else [(7,6),(143,12),(138,111),(5,100)]
        v=np.array([(x,y,-.012,0,0,-1,u/w,b/h) for (x,y),(u,b) in zip(
            [(-.265,.432),(.265,.432),(.265,.020),(-.265,.020)],window)])
        key='~course%d'%tag
        G[key].append(('',bytes([255]*4),v,np.array([0,1,2,0,2,3,2,1,0,3,2,0]),matrix(),(w,h,raw)))
        track(key,matrix(),0,1,tag)

