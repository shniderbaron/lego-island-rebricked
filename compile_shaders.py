import subprocess,os
from pathlib import Path as P
os.chdir(P(__file__).resolve().parent)
r=P('isle-portable/miniwin/src/d3drm/backends/sdl3gpu')
dxc=sorted(P('C:/Program Files (x86)/Windows Kits/10/bin').glob('*/x64/dxc.exe'))[-1]
for suffix,target,options in [('VS','vs_6_0',['-DVERTEX=1']),('PS','ps_6_0',[])]:
    name='Signal'+suffix
    out=P(name+'.dxil')
    subprocess.run([dxc,'-E','main','-T',target,*options,'-O3','-Fo',out,'Signal.hlsl'],check=True)
    buf=out.read_bytes()
    vals='\n'.join(','.join(map(str,buf[i:i+24]))+',' for i in range(0,len(buf),24))
    gen=r/(name+'.h')
    data='static const Uint8 '+name+'[] = {\n'+vals+'\n};\n'
    if not gen.exists() or gen.read_text()!=data: gen.write_text(data,newline='\n')
    print(name,len(buf))
for name,stage,profile in [('Sun','frag','ps_6_0'),('SolidColor','frag','ps_6_0')]:
    src=P(name+'.hlsl')
    out=P(name+'.dxil')
    subprocess.run([dxc,'-I',r/'shaders/src','-E','main','-T',profile,'-O3','-Fo',out,src],check=True)
    buf=out.read_bytes()
    vals='\n'.join(','.join(map(str,buf[i:i+24]))+',' for i in range(0,len(buf),24))
    if name=='Sun':
        gen=r/'SunPS.h'
        data='static const Uint8 SunPS[] = {\n'+vals+'\n};\n'
    else:
        gen=r/'shaders/generated/SolidColor.frag.h'
        data=gen.read_text()
        start=data.index('static const Uint8 SolidColor_frag_dxil[')
        end=data.index('};',start)+2
        data=data[:start]+'static const Uint8 SolidColor_frag_dxil[] = {\n'+vals+'\n};'+data[end:]
    if not gen.exists() or gen.read_text()!=data:gen.write_text(data,newline='\n')
    print(name,len(buf))

