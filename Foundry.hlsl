// Hardware PCF in a three-projector atlas. Inset taps and fade the cone
// before its edge so no light ever reads a neighbouring projector.
float poolVisibility(float3 p,float3 n,int j){
    if(crypt.y<.5)return 1.;
    float4 clip=mul(sources[j],float4(p+.019*n,1.));
    if(clip.w<=.12)return 1.;
    float3 q=clip.xyz/clip.w;
    float edge=max(abs(q.x),abs(q.y));
    if(edge>=.991||q.z<=0.||q.z>=1.)return 1.;
    float2 uv=.25+.25*q.xy*float2(1.,-1.)+.5*float2(j%2,j/2);
    float d=q.z+.00004+.00045/clip.w;
    float vis=0.;
    [unroll]for(int a=-1;a<=1;a++)[unroll]for(int b=-1;b<=1;b++)
        vis+=Occlusion.SampleCmpLevelZero(Shade,uv+float2(a,b)*.00062,d);
    return lerp(1.,vis/9.,1.-smoothstep(.76,.99,edge));
}
float ember(float3 p){
    float seed=p.x*.49+p.z*.61+p.y*.3;
    float t=params.y;
    return saturate(.51+.24*sin(5.7*t+seed)+.145*sin(11.3*t-seed*1.79)
                      +.11*sin(16.9*t+2.*seed)+.065*sin(23.1*t+seed));
}
float3 fireTint(float heat){
    return lerp(float3(1.,.245,.033),float3(1.,.805,.206),heat);
}
float3 nightBeam(float3 p,float3 n){
    if(crypt.x<.001||crypt.w<.5)return 0.;
    float3 ray=mul(p-float3(camera[0].w,camera[1].w,camera[2].w),(float3x3)camera);
    float t=ray.z;
    if(t<0.||t>36.)return 0.;
    float2 q=float2(abs(ray.x)-(.66+.056*t),ray.y+.34+t*.108);
    q/=float2(.72+.33*t,.69+.177*t);
    float beam=(1.-smoothstep(.18,1.36,length(q)))*(1.-smoothstep(6.,34.,t));
    return float3(.273,.308,.327)*beam*crypt.x*(.095+.905*poolVisibility(p,n,0));
}
float windowTint(float3 pos){
    return smoothstep(.42,.59,sin(pos.x*.85+pos.z*.77)*.5+.5);
}
// Soft circular contact and occlusion proxies for the freestanding props.
// Trace only toward the dominant torch. Other lamps provide flickering fill.
float3 firelight(float3 p,float3 n,float3 v,inout float3 body){
    if(skyTime.w<.5)return 0.;
    float3 warm=0.,axis=0.;
    float strongest=0.;
    [loop]for(int j=0;j<8;j++){
        float4 lamp=flames[j];
        if(lamp.w<=0.)break;
        float3 d=lamp.xyz-p;
        float dd=dot(d,d);
        float3 w=d*rsqrt(.001+dd);
        if(dd>=169.)continue;
        float heat=ember(lamp.xyz);
        float att=lamp.w*(.68+.62*heat)*saturate(1.-dd/169.)/(1.+dd*.20);
        if(j<2)att*=.13+.87*poolVisibility(p,n,j+1);
        if(att>strongest){strongest=att;axis=d;}
        float hot=pow(saturate(dot(n,unit(w+v))),32.);
        warm+=att*(.15+1.17*saturate(dot(n,w))+.44*hot)*fireTint(heat);
        float3 delta=d-v*clamp(dot(d,v),0.,length(float3(camera[0].w,camera[1].w,camera[2].w)-p));
        warm+=.22*lamp.w*fireTint(heat)*exp2(-3.7*dot(delta,delta))*smoothstep(-.23,.19,dot(n,d));
    }
    // Match the phosphorescent plastic. The light centre follows the hood,
    // with a small forward-scattering halo terminating at the visible surface.
    [loop]for(int j=0;j<8;j++){
        float4 win=windows[j];
        if(win.w<=0.)break;
        float3 d=win.xyz-p;
        float dd=dot(d,d);
        float red=windowTint(win.xyz);
        float3 tint=lerp(float3(1.,.473,.063),float3(1.,.029,.009),red);
        float pulse=1.04+.21*sin(params.y*2.3+win.x*.7+win.z*.8);
        float lambert=saturate(dot(n,d)*rsqrt(.001+dd));
        warm+=tint*win.w*pulse*(.39+.55*lambert)*saturate(1.-dd/12.)/(1.+dd*1.16);
    }
    [loop]for(int g=0;g<18;g++){
        float4 spirit=spirits[g];
        if(spirit.w<=0.)break;
        float3 d=spirit.xyz-p;
        float dd=dot(d,d);
        float3 w=d*rsqrt(.005+dd);
        float energy=spirit.w*saturate(1.-dd/72.)/(1.+dd*.43);
        float gleam=pow(saturate(dot(n,unit(w+v))),24.);
        // A diving spirit disappears below the road. Do not light its upper face from below.
        if(n.y>.62 && d.y<0.)energy*=smoothstep(-.66,0.,d.y);
        float3 mint=float3(.29,1.,.475);
        warm+=mint*energy*(.26+1.13*saturate(dot(n,w))+.4*gleam);
        float along=clamp(dot(d,v),0.,length(float3(camera[0].w,camera[1].w,camera[2].w)-p));
        float3 off=d-v*along;
        warm+=mint*spirit.w*.23*smoothstep(-.72,.05,dot(n,d))*exp2(-2.3*dot(off,off));
    }
    float contact=1.,light=1.;
    if(n.y>.2){
        [loop]for(int b=0;b<8;b++){
            float4 prop=blockers[b];
            if(prop.w<=0.)break;
            float3 delta=prop.xyz-p;
            float radius=prop.w;
            float onFloor=1.-smoothstep(.05,.32+radius*.42,abs(delta.y));
            contact*=1.-.43*onFloor*(1.-smoothstep(.07,radius*1.66,length(delta.xz)));
            float u=saturate(dot(delta.xz,axis.xz)/max(.01,dot(axis.xz,axis.xz)));
            float thickness=length(delta.xz-axis.xz*u);
            float cut=(1.-smoothstep(radius*.52,radius*1.15+.44*u,thickness));
            cut*=1.-smoothstep(1.19,1.58,axis.y*u-delta.y-radius);
            light*=1.-.81*cut*onFloor;
        }
    }
    body*=contact;
    return warm*light*contact;
}
float3 keepPlastic(float3 p,float3 n,float3 v,float3 base,int id,float t){
    float3 d=unit(float3(-.37,.73,-.39)+v*.57);
    float rim=pow(1.-saturate(dot(n,v)),3.);
    float3 cold=float3(.62,.69,.88)*(.72+.27*n.y)+.49*saturate(dot(n,d));
    float glint=pow(saturate(dot(n,unit(d+v))),55.);
    float3 fill=firelight(p,n,v,base);
    float3 lit=base*cold*lerp(1.,float3(.56,.62,.79),crypt.x)+float3(.061,.092,.14)*rim+.143*glint+fill*(base+.32);
    lit+=nightBeam(p,n)*(.33+.58*base);
    if(id==68||id==71){
        float heat=ember(p);
        float core=saturate((base.g-.40)*2.2);
        lit=fireTint(heat)*float3(1.34,1.04,.87)+core*float3(.18,.34,.098)+(.044+.13*rim);
    }
    if(id==69){
        float best=3.,red=0.;
        [loop]for(int j=0;j<8;j++){
            if(windows[j].w<=0.)break;
            float3 d=windows[j].xyz-p;
            float dd=dot(d,d);
            if(dd<best){best=dd;red=windowTint(windows[j].xyz)*smoothstep(0.,.6,windows[j].w);}
        }
        lit=lerp(float3(1.,.78,.218),float3(1.,.128,.043),red)*(.94+.06*sin(2.3*t+p.x*.7+p.z*.8));
    }
    if(id==70){
        float light=.95+.045*sin(2.6*t+p.z*.47);
        float sheet=smoothstep(.22,.69,base.g);
        float3 milk=lerp(float3(.30,1.05,.50),float3(.86,1.12,.85),.34+.21*n.y+.43*rim);
        // Native luminous shroud over separate molded white gloves and feet.
        float3 shroud=milk*light*(.86+.15*saturate(dot(n,d)))+.087*glint+.092*rim;
        lit=base.r>.91?lerp(lit,base*float3(.75,.96,.89),.46):lerp(base*.32+.018*glint,shroud,sheet);
    }
    if(id==78){
        // Reflected bounce from the gallery lights keeps the figures readable
        // across dark wall spans. Preserve the silhouettes and black ink.
        float3 bounce=float3(.25,.189,.133)*(.55+.45*saturate(dot(n,d)));
        lit+=base*bounce+.045*pow(1.-saturate(dot(n,v)),2.)+.085*glint;
    }
    if(id==77 && base.r>.86){
        // The orange wing film picks up the fire along its thicker ribs.
        lit=base*(.89+.18*abs(dot(d,n)))+.13*rim+.11*glint+.30*fill;
    }
    return lit;
}
float3 earthBricks(float2 q,float3 u,float3 w,inout float3 n){
    // Every four-stud cluster has its own bond. Quantize cuts to 1, 2,
    // or 4 studs and derive the shade from the complete brick's origin.
    float2 s=q*float2(3.2,2.6666667);
    float row=floor(s.y);
    float x=s.x+2.*frac(row*.5);
    float group=floor(x*.25);
    float r=hash(float2(group,row));
    float len=r<.51?4.:r<.84?2.:1.;
    float2 part=float2(floor(x/len)*len,row);
    float a=hash(part+float2(29.7,63.1));
    float3 ink=a<.08?float3(.416,.227,.126):a<.32?float3(.553,.311,.188):
               a<.68?float3(.623,.382,.234):a<.95?float3(.721,.474,.306):float3(.817,.618,.415);
    float2 aa=max(fwidth(s),.00001);
    float2 dist=float2(len*(frac(x/len+.5)-.5),frac(s.y+.5)-.5);
    float2 edge=(1.-smoothstep(.009,.041+.55*aa,abs(dist)))*(1.-smoothstep(.23,.88,aa));
    ink=lerp(ink,float3(.61,.379,.234),smoothstep(.22,1.12,max(aa.x,aa.y)));
    n=unit(n-.50*(u*sign(dist.x)*edge.x+w*sign(dist.y)*edge.y));
    return ink*(1.-.29*max(edge.x,edge.y));
}
// The unobstructed, front-facing sticker on the right of the two loose
// pieces is the sharpest print in the supplied photograph. Read the original
// pixels directly. The basis levels the tilted sticker in the side elevation.
float3 canoePrint(float2 uv){
    float2 q=float2(2.25*uv.x,.97-uv.y);
    float2 basis=float2(.942,.335);
    float2 delta=(q-float2(1.864,.193))*224.;
    float2 src=float2(516.,231.)+basis*delta.x+float2(basis.y,-basis.x)*delta.y;
    float3 ink=Albedo.Sample(Film,src/float2(960.,449.)).rgb;
    float2 z=float2(delta.x,delta.y-24.);
    float2 st=float2(q.x,q.y);
    float3 red=float3(.859,.082,.129);
    float3 gold=float3(1.,.82,.163);
    float3 blue=float3(.067,.264,.586);
    float aa=clamp(length(fwidth(q)),.001,.026);
    const float2 path[6]={float2(.51,.036),float2(.895,.202),float2(1.129,.11),
                         float2(1.356,.206),float2(1.556,.14),float2(1.763,.388)};
    float stripeDist=8.;
    [unroll]for(int j=0;j<5;++j){
        float2 axis=path[j+1]-path[j];
        float2 pos=st-path[j];
        stripeDist=min(stripeDist,length(pos-axis*saturate(dot(axis,pos)/dot(axis,axis))));
    }
    float tip=smoothstep(.50,.865,st.x);
    float3 paint=lerp(red,gold,1.-smoothstep(.044*tip,.044*tip+aa,stripeDist));
    paint=lerp(paint,blue,1.-smoothstep(.020*tip,.020*tip+aa,stripeDist));
    const float2 dots[5]={float2(.895,.067),float2(1.125,.25),float2(1.345,.075),float2(1.546,.276),float2(1.666,.127)};
    [unroll]for(int k=0;k<5;++k)
        paint=lerp(paint,gold,1.-smoothstep(.023,.030+aa,length(st-dots[k])));
    float inside=1.-smoothstep(52.,54.,length(float2(z.x,z.y*.72)));
    // Exclude reflections off the backing card along the paper edge.
    float brow=length((delta-float2(2.6,44.))*float2(.02136,.0288));
    float jaw=length((delta-float2(.1,.5))*float2(.0253,.027));
    inside*=1.-smoothstep(1.,1.034,min(brow,jaw));
    float top=153.3+.011*(src.x-526.)*(src.x-526.);
    inside*=smoothstep(top,top+1.,src.y)*smoothstep(477.,479.,src.x)*(1.-smoothstep(578.5,580.,src.x));
    inside*=1.-smoothstep(261.8,263.,src.y);
    inside*=smoothstep(153.5,155.,src.y);
    float pigment=smoothstep(-.14,.04,max(ink.b,ink.g)-.72*ink.r);
    return lerp(paint,ink,inside*pigment);
}

float3 canopy(float2 xy,float3 paint,bool petals){
    float r=length(xy);
    float count=petals?24.:12.;
    float sector=(atan2(xy.x,xy.y)*.159154943+.5)*count;
    float edge=abs(frac(sector)-.5);
    float alt=step(.5,frac(sector*.5));
    float aa=clamp(length(fwidth(xy))*count*.17/max(.12,r),.002,.49);
    float3 cream=float3(1.,.986,.917);
    if(petals){
        float3 dye=lerp(float3(.874,.044,.061),float3(.014,.523,.268),alt);
        float2 tip=float2(edge*r*6.28318/count,max(0.,r-.83));
        float dist=length(tip)-(.372*r*6.28318/count);
        return lerp(dye,cream,smoothstep(-aa*.10,.002+aa*.10,dist));
    }
    float3 stripe=lerp(paint,cream,alt);
    stripe=lerp(stripe,float3(.02,.191,.39),1.-smoothstep(.033,.036+aa,edge));
    return lerp(stripe,cream,smoothstep(.95-aa*.33,.957+aa*.33,r));
}
