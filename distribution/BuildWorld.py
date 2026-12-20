"""Generate remaster packs from this installation's own game streams."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os,struct,subprocess,sys,shutil,hashlib
here=Path(__file__).resolve().parent
tools=here/'LocalBuilder'
out=here/'Engine'
def start(cmd,cwd,env=None):
    subprocess.run(cmd,cwd=cwd,env=env,check=True,stdout=sys.stdout,stderr=sys.stderr,creationflags=subprocess.CREATE_NO_WINDOW,timeout=900)
def compile_local():
    start([str(here/'Setup.exe'),'--check'],here)
    names=['Island.bin','Cast.bin','Fly.cam']
    with TemporaryDirectory(prefix='.local-build-',dir=here) as temp:
        d=Path(temp)
        for folder in ['LightingTest','Screenshots','playtest/Engine','studio','Engine']:
            (d/folder).mkdir(parents=True)
        for n in ['qa.exe','lego1.dll','SDL3.dll']:
            shutil.copyfile(tools/n,d/'Engine'/n)
        for n in ['cast','lineup','octanPrint','towncars','townpark','grove','angularFir','town','lanes','lips','lipcues','stunts','shopWindows','flotilla','harbor','cockpits','walkingRig','rideModels','motorcycle','motorPanel','roadCockpits','race_console','throws','classicPie','dinerJuke','crownKit','castleEdges','castleKit','hauntedCast','batLord','dragonMold','horseMold','spiritMold','skeletonMold','raceShell','raceMaterials','shoreSlopes','buildKit','panelKit','bookKit','scoreKit','serviceEntryKit','stationKit','jukeboxKit','roundBrick','roomKit','roomSpace','lobbyMasonry','lobbyPortal','slope3039','castPortrait','mapKit','policeRoom','policeEntry','policeFixtures','policeNotices','policeDoor','railKit','windowKit','roomSurfaces','skateMold','batPiece','firePiece','flagPiece','batShield','hospitalKit','garageKit','garageBuggy','infoKit','skyKit','foyerKit','roadRescue','policecanopy','circuitSurvey','snapshot','opening','inspectscene','palm','terrain','scenery','pack','stands']:
            shutil.copyfile(tools/(n+'.py'),d/(n+'.py'))
        # A single throwaway name ('TEST') in the engine's seven-letter format.
        (d/'LightingTest/Players.gsi').write_bytes(struct.pack('<8h',1,19,4,18,19,-1,-1,-1))
        text=(here/'Windowed.ini').read_text().replace('./GameData','../GameData').replace('./Saves','./LightingTest')
        (d/'Local.ini').write_text(text)
        (d/'measure.txt').write_text('0 2 0 0 2 1 1.5 0\n'*6)
        env={k:v for k,v in os.environ.items() if k.upper() not in
            ('ISLAND_CANOE','ISLE_VERIFY_ENGINE','LIVE','DEST','TAKE','BONUS','PREVIEW','BEGIN','END','ROUTE')}
        env.update(OPENBLAS_NUM_THREADS='1',ISLAND_SOURCE=str(here/'GameData'),ROUTE='measure.txt',SDL_GPU_DRIVER='direct3d12',SDL_AUDIO_DRIVER='dummy')
        print('Reading local island and character data',flush=True)
        start([str(d/'Engine/qa.exe'),'--ini','Local.ini'],d,env)
        for n in ['rig.txt','snapshot.dat','world-27000.txt']:
            p=d/n
            if not p.is_file() or p.stat().st_size<1024: raise RuntimeError('Local capture incomplete: '+n)
            p.replace(d/('playtest' if n.startswith('world') else 'studio')/n)
        print('Building brickwork, the audience, pedestrians and opening',flush=True)
        env.pop('ROUTE',None)
        env['PHOTO_LENS']=str(tools/'PortraitLens')
        # The embedded interpreter intentionally excludes the user site and CWD.
        # Add only the private folder populated from this package.
        for n in ('pack','lineup','opening'):
            print("Preparing",n,flush=True)
            start([sys.executable,'-I','-B','-c',
                   "import sys,runpy;sys.path.insert(0,sys.argv[1]);runpy.run_path(sys.argv[2],run_name='__main__')",
                   str(d),n+'.py'],d,env)
        results=d/'playtest/Engine'
        for name,magic in zip(names,[0x49534c45,0x41435452,None]):
            data=(results/name).read_bytes()
            if magic:
                if len(data)<1000000 or struct.unpack_from('<I',data)[0]!=magic:raise ValueError('Bad '+name)
            elif len(data)!=4950*52:raise ValueError('Bad camera')
            print(name,len(data),hashlib.sha256(data).hexdigest(),flush=True)
        out.mkdir(exist_ok=True)
        if any((out/name).exists() for name in names):raise FileExistsError('Keep existing packs. Please extract into a new folder.')
        for name in names:(results/name).replace(out/name)
if __name__=='__main__':compile_local()

