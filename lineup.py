"""Photograph local player meshes with the game renderer in a scratch stage.
The builder imports the actors and their prints from the player's own disc.
Only the finished paper prints are embedded in the generated Cast.bin.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np, shutil, os, subprocess, struct
from cast import G,rest,matrix,person,track,MESH,TRACK,TEX
from math import pi

def stage(folder):
    assert not MESH and not TRACK
    # Height chart on a solid back wall. Place the figures side by side,
    # sufficiently far apart that their shadows do not overlap.
    from opening import parts3
    def wall(box,*args):
        box('91bbd2',(0,1,.88),(80,3,.16))
        for i in range(7):box('476981',(0,.56+.201*i,.787),(78,.014,.021))
    parts3('chart',wall)
    track('~chart',matrix(0,46,0))
    angles=(0,1.18)
    cams=[]
    for i,actor in enumerate((6,8,13,12,14,16,7)):
        for j,a in enumerate(angles):
            x=(i*2+j-6.5)*4
            p=rest.copy()@matrix(x,46,0,yaw=a)
            person(actor,[p],0,60)
            center,lens=(47.346,5.8) if actor==16 else (47.316,6.4)
            cams.append(f'{x} {center} -3.2 {x} {center} 0 {lens} 10 11')
    (folder/'lineup.txt').write_text('\n'.join(cams)+'\n')
    (folder/'Cast.bin').write_bytes(struct.pack('<4I',0x41435452,len(TEX),len(MESH),len(TRACK))+b''.join(struct.pack('<II',x,y)+data for x,y,data in TEX)+b''.join(MESH)+b''.join(TRACK))

def capture():
    engine=Path(os.environ.get('PHOTO_LENS','wideStudy/FinishLens')).resolve()
    root=Path(os.environ.get('ISLAND_SOURCE','../GameData')).resolve()
    with TemporaryDirectory(dir=Path.cwd(),prefix='lineup-') as d:
        d=Path(d)
        for f in ('qa.exe','SDL3.dll','lego1.dll'):shutil.copyfile(engine/f,d/f)
        shutil.copyfile('playtest/Engine/Island.bin',d/'Island.bin')
        shutil.copytree('playtest/LightingTest' if Path('playtest/LightingTest').is_dir() else 'LightingTest',d/'LightingTest')
        ini=Path('playtest/Enhanced.ini') if Path('playtest/Enhanced.ini').is_file() else Path('Local.ini')
        (d/'Shot.ini').write_text('\n'.join(f'{k.split("=")[0]}= {root.as_posix()}' if k.split('=')[0].strip().lower() in ('diskpath','cdpath','mediapath') else k for k in ini.read_text().splitlines()))
        stage(d)
        stream=d/'capture.raw'
        env=dict(os.environ,SDL_GPU_DRIVER='direct3d12',SDL_AUDIO_DRIVER='dummy',ROUTE=str(d/'lineup.txt'),BONUS='1',PREVIEW='1',CAST_ANGLE='1',TAKE=str(stream))
        for k in ('LIVE','DEST','TURNTEST','BEGIN','END','ROOM_PAN'):env.pop(k,None)
        with open('studio/lineup.log','wb') as log:
            subprocess.run([str(d/'qa.exe'),'--ini','Shot.ini'],cwd=d,env=env,stdout=log,stderr=log,timeout=120,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        frames=np.fromfile(stream,'u1').reshape(14,720,1280,4)
        # A straight cut from the actual BGRA framebuffer, same lens for both views.
        from PIL import Image
        for i,frame in enumerate(frames):
            photo=Image.fromarray(frame[:,384:896,[2,1,0]])
            photo.resize((256,360),Image.Resampling.LANCZOS).save(f'studio/police{i:02}.png')
if __name__=='__main__':capture()
