"""Stage a Windows kit from project builds. Never include a local installation."""
from pathlib import Path
import zipfile,sys,shutil,hashlib,subprocess,os,urllib.request,argparse
root=Path(__file__).resolve().parent.parent
dependencies={
 'python.zip':('https://www.python.org/ftp/python/3.13.17/python-3.13.17-embed-amd64.zip','9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38'),
 'numpy-2.5.5-cp313-cp313-win_amd64.whl':('https://files.pythonhosted.org/packages/45/74/bb9161943fb65caf24e4bb04c788f5c7815e6cb78ac595e7f46781033c82/numpy-2.5.5-cp313-cp313-win_amd64.whl','e0608d1585557b68dcb6a70a41654f7536567960afad79d91752d2863b242b68'),
 'pillow-13.0.0-cp313-cp313-win_amd64.whl':('https://files.pythonhosted.org/packages/d7/ed/1b16fb66a37e1b9e41370b93b2c614c7da761a5b2a41dc333f7af4639962/pillow-13.0.0-cp313-cp313-win_amd64.whl','9dda0788a9932776a75d8bcc020076edc308ce2508b51f6739a45e3158b3fc42')
}
def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()
def runtime(dest,cache):
    cache.mkdir(exist_ok=True,parents=True)
    for name,(url,sha) in dependencies.items():
        path=cache/name
        if not path.is_file(): urllib.request.urlretrieve(url,path)
        if digest(path)!=sha: raise RuntimeError(f'Dependency checksum mismatch: {name}')
        with zipfile.ZipFile(path) as z:z.extractall(dest)
    (dest/'python313._pth').write_text("python313.zip\n.\n",encoding='ascii')
    subprocess.run([str(dest/'python.exe'),'-I','-B','-c','import numpy,PIL.Image,PIL.ImageFont;print(numpy.__version__,PIL.__version__)'],check=True)
def stage(dest,engine,helpers,cache):
    dest.mkdir(parents=True,exist_ok=False)
    def put(src,rel):
        d=dest/rel
        d.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(src,d)
    csc=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    subprocess.run([str(csc),'/nologo','/target:winexe','/platform:x64','/optimize+','/codepage:65001','/resource:Files.txt,Files.txt',
                    '/out:'+str(dest/'Setup.exe'),'/reference:System.Windows.Forms.dll','/reference:System.Drawing.dll','Import.cs','Launcher.cs'],check=True,cwd=root)
    for name in ['Windowed.ini','Remastered.ini']:put(root/'distribution/Profiles'/name,name)
    for name in ['Controller.md','LICENSE']:put(root/name,name)
    put(root/'Wayfinder.txt','Start here.txt')
    put(root/'distribution/BuildWorld.py','BuildWorld.py')
    for name in ['isle.exe','SDL3.dll','lego1.dll']:put(engine/name,'Engine/'+name)
    for subdir in ['', 'PortraitLens/']:
        for name in ['qa.exe','SDL3.dll','lego1.dll']:
            put(helpers/subdir/name,'LocalBuilder/'+subdir+name)
    for name in (root/'distribution/builder-files.txt').read_text().splitlines():
        if Path(name).name!=name or not name.endswith('.py'):raise ValueError(name)
        put(root/name,'LocalBuilder/'+name)
    for name in ('THIRD_PARTY.md','README.md'):
        if (root/name).exists():put(root/name,name)
    for name in ('isle-portable/LICENSE','libweaver/LICENSE','SDL/LICENSE.txt','iniparser/LICENSE','isle-portable/3rdparty/miniaudio/LICENSE','isle-portable/3rdparty/libsmacker/COPYING'):
        put(root/name,'Licenses/'+Path(name).parent.name+'.txt')
    runtime(dest/'Runtime',cache)
    return dest
def makezip(dest,zipfile_path):
    if (dest/'GameData').exists():raise ValueError('An installed copy cannot be distributed')
    with zipfile.ZipFile(zipfile_path,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        rows=[]
        for p in sorted(dest.rglob('*')):
            if not p.is_file():continue
            path=p.relative_to(dest).as_posix()
            if p.suffix.lower() in ('.si','.wdb','.gsi','.dta','.iso','.avi','.mkv','.smk','.cam','.wav','.mp3','.flac','.ogg','.mp4','.exe.config') or p.name in ('Island.bin','Cast.bin'):
                raise ValueError(path)
            z.write(p,path)
            rows.append(digest(p)+'  '+path+'\n')
        z.writestr('SHA256SUMS.txt',''.join(rows))
    with zipfile.ZipFile(zipfile_path) as z:
        if z.testzip():raise RuntimeError('Archive CRC error')
    print(zipfile_path,digest(zipfile_path))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=root/'out')
    p.add_argument('--cache',type=Path,default=root/'downloads')
    p.add_argument('--engine',type=Path,default=root/'release')
    p.add_argument('--helpers',type=Path,default=root/'distribution/LocalBuilder')
    a=p.parse_args()
    stage(a.out.resolve()/'Windows',a.engine.resolve(),a.helpers.resolve(),a.cache.resolve())
    makezip(a.out.resolve()/'Windows',a.out.resolve()/'Re-Bricked-Windows-x64.zip')
