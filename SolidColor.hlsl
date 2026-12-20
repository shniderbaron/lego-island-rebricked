#include "Common.hlsl"
struct FS_Output { float4 Color : SV_Target0; };
cbuffer FragmentShadingData : register(b0, space3)
{
    SceneLight lights[3];
    int lightCount;
    float Shininess;
    uint ColorRaw;
    int UseTexture;
    float4x4 view;
    float4 sky;
    float4x4 sun;
    float4 params;
    float4 lens;
    float4x4 camera;
    float4 sunlight;
    float4 skyTime;
    float4 vehicleBeams[14];
    float4 flames[8], blockers[8], spirits[18], windows[8], crypt;
    float4x4 sources[3];
};
Texture2D<float4> Albedo : register(t0, space2);
SamplerState Film : register(s0, space2);
Texture2D<float> Occlusion : register(t1, space2);
SamplerComparisonState Shade : register(s1, space2);
float3 unit(float3 v){return v*rsqrt(max(dot(v,v),1.e-9));}
// The vertex shader passes eye-space positions. Take derivatives before
// adding the camera translation, so small pixel footprints keep their precision.
// This cross product scales with the area of a pixel on the surface. The
// ordinary direction epsilon would make close floors look like vertical walls.
float3 geometricFace(float3 eyePosition){
    float3 area=mul(cross(ddx(eyePosition),ddy(eyePosition)),(float3x3)view);
    return area*rsqrt(max(dot(area,area),1.e-30));
}
#define L (sunlight.xyz)
#define DAY smoothstep(-.168,.39,skyTime.x)
#define AMBER (1.-smoothstep(.015,.375,abs(skyTime.x)))
#define NIGHT (1.-smoothstep(-.14,.15,skyTime.x))
#include "isle-portable/miniwin/src/d3drm/backends/sdl3gpu/StreetLights.inl"
float3 pools(float3 p,float3 n,float3 v){
    float3 power=0;
    [branch] if(skyTime.x<.28){
        // A lamp belongs to the visible surface, regardless of the position
        // of the viewer. Skip only clusters whose entire influence misses p.
        float3 specRay=reflect(-v,n);
        [loop]for(int cell=0;cell<townClusterCount;cell++){
            float3 offset=townSphere[cell].xyz-p;
            [branch]if(dot(offset,offset)<townSphere[cell].w){
                [unroll]for(int j=0;j<4;j++){
                    float4 lamp=townLamp[4*cell+j];
                    float3 d=lamp.xyz-p;
                    float d2=dot(d,d);float3 ray=d*rsqrt(d2+.002);
                    float light=lamp.w*(1.-smoothstep(5.,45.,d2))/(.75+.31*d2);
                    float3 tint=lerp(float3(1.,.533,.225),float3(1.,.718,.382),saturate(d.y*.8));
                    power+=tint*light*(.27+1.17*saturate(dot(ray,n))+.46*pow(saturate(dot(ray,specRay)),14.));
                }
            }
        }
        // Stable world-space cones. Test the physical reach of each
        // beam at the receiving point before evaluating its angular spread.
        [loop] for(int car=0;car<14;car++){
            float4 emitter=vehicleBeams[car];
            if(emitter.w==0.) continue;
            float3 from=p-emitter.xyz;
            float d2=dot(from,from);
            [branch] if(d2<121.){
                float s,c;
                sincos(emitter.w-4.,s,c);
                float aim=dot(from.xz,float2(c,s))*rsqrt(d2+.0001);
                power+=float3(1.,.885,.593)*smoothstep(.68,.96,aim)*(1.-smoothstep(2.,11.,sqrt(d2)))*1.24;
            }
        }
        float3 local=mul(p-float3(camera[0].w,camera[1].w,camera[2].w),(float3x3)camera);
        float ahead=smoothstep(1.,3.15,local.z)*(1.-smoothstep(6.,18.,local.z));
        float cone=1.-smoothstep(.21+.08*local.z,1.3+.18*local.z,abs(abs(local.x)-.83));
        float falloff=1.-smoothstep(.04,1.68,local.y+.052*local.z);
        float beam=skyTime.z*cone*ahead*falloff;
        power+=float3(1.,.914,.702)*beam*(.69+.44*saturate(n.y));
    }
    return min(power,1.67)*(1.-smoothstep(-.08,.28,skyTime.x));
}
float hash(float2 p){
    float3 t=frac(p.xyx*float3(.1031,.1030,.0973));
    t+=dot(t,t.yzx+33.33);
    return frac((t.x+t.y)*t.z);
}
float noise(float2 p){
    float2 a=floor(p), f=frac(p); f=f*f*(3.-2.*f);
    return lerp(lerp(hash(a),hash(a+float2(1,0)),f.x),lerp(hash(a+float2(0,1)),hash(a+1),f.x),f.y);
}
float clouds(float2 uv){
    float2 u=uv*float2(6.0,4.2);
    return .57*noise(u)+.26*noise(u*2.15+11)+.12*noise(u*4.7)+.05*noise(u*9.2);
}
float3 skyColor(float2 pix) {
    float2 uv=pix/lens.xy;
    float2 q=float2((uv.x-.5)*lens.x/lens.y,.5-uv.y);
    float3 ray=unit(mul((float3x3)camera,float3(2*q.x/max(.3,lens.w),2*q.y/max(.3,lens.w),1)));
    float h=saturate(ray.y*1.84);
    float3 c=lerp(float3(.91,.961,.976),float3(.18,.686,.972),smoothstep(-.04,.52,h));
    // Continue the ocean optically at grazing angles beyond the far plane.
    c=lerp(c,float3(.477,.765,.931),smoothstep(0.,.035,-ray.y));
    c=lerp(c,float3(.085,.416,.862),smoothstep(.32,1.25,h));
    float2 p=ray.xz/(max(.0,ray.y)+.31)*.52+params.y*float2(.004,.0016);
    float density=clouds(p)*.79+.21*noise(p*1.3)-.08*smoothstep(.42,.94,h);
    float shape=smoothstep(.496,.565,density)*smoothstep(.034,.164,h);
    float rim=clouds(p+.018*float2(1,-1));
    float3 cotton=lerp(float3(.71,.836,.96),float3(1.,.994,.953),saturate(1.05-(rim-.45)*3.2+.36*h));
    float3 dusk=lerp(float3(1.,.543,.243),float3(.332,.19,.468),smoothstep(-.04,.63,h));
    float3 deep=lerp(float3(.118,.174,.34),float3(.011,.029,.103),smoothstep(-.04,.78,h));
    float2 space=ray.xz/(max(.0,ray.y)+.54)*99.;
    float sparkle=hash(floor(space));
    deep+=smoothstep(.969,.999,sparkle)*(1.-smoothstep(.025,.168,length(frac(space)-.5)))*smoothstep(.04,.29,h)*.9;
    c=lerp(deep,c,DAY);
    c=lerp(c,dusk,AMBER*(.35+.65*smoothstep(-.205,.04,skyTime.x)));
    cotton=lerp(float3(.134,.191,.313),cotton,DAY);
    cotton=lerp(cotton,float3(.965,.389,.202)+.2*rim,AMBER*.81);
    c=lerp(c,cotton,shape*lerp(.41,.94,DAY));
    float3 sr=unit(float3(skyTime.y,skyTime.x*.92,-.415));
    float disc=dot(ray,sr);
    float moon=dot(ray,-sr);
    c+=float3(.79,.84,1.)*NIGHT*(smoothstep(.99919,.99936,moon)*.94+.146*pow(saturate(moon),55.));
    c+=float3(1.,.626,.255)*(smoothstep(.99856,.99881,disc)*1.5+.287*pow(saturate(disc),16.));
    float glint=saturate(dot(ray,L));
    return c+DAY*float3(1,.74,.44)*(.27*pow(glint,22)+.68*pow(glint,150));
}
float visibility(float3 p,float3 n){
    float ndl=saturate(dot(n,L));
    float4 s=mul(sun,float4(p+n*(.013+.014*(1-ndl)),1));
    float edge=max(abs(s.x),abs(s.y));
    float z=s.z+.000095+.00024*(1.-ndl);
    // Beyond the light volume, even cleared texels fail the reversed depth comparison.
    if(params.w==0. || edge>=1. || z<=0. || z>=1.)return 1.;
    float2 loc=s.xy*float2(.5,-.5)+.5;
    float a=0.;
    [unroll]for(int k=-1;k<=1;k++)[unroll]for(int j=-1;j<=1;j++)
        a+=Occlusion.SampleCmpLevelZero(Shade,loc+float2(j,k)*.000605,z);
    float weight=(1.-smoothstep(.82,1.,edge))*smoothstep(0.,.07,min(z,1.-z));
    return lerp(1.,a/9.,weight);
}
float3 lagoon(float3 p,float3 v,float time,float shadow) {
    float2 xy=p.xz;
    float2 uv=(xy+128.)/256.;
    float dist=(all(abs(xy)<127.)?Albedo.SampleLevel(Film,uv,0).r:1.)*14.;
    float n=noise(xy*float2(.62,1.3)-time*.3);
    float t=time*1.2;
    float waves=sin(dot(xy,float2(1.7,3.7))+t+n*3.)+.48*sin(dot(xy,float2(-3.1,5.3))-t*1.36);
    float near=saturate(dist*.175+.09*waves);
    float3 col=lerp(float3(.15,.925,.833),float3(.02,.60,.80),near);
    col=lerp(col,float3(.028,.325,.704),smoothstep(4.,14.,dist+.4*waves));
    float3 normal=unit(float3(.095*waves,1.,(noise(xy*float2(.78,3.6)+t*.27)-.5)*.55));
    float f=pow(1.-saturate(dot(v,normal)),4.);
    col+=float3(.035,.105,.093)*waves*.44;
    col=lerp(col,float3(.68,.86,.98),.42*f);
    float phase=dist+.27*n-.23*cos(.95*time+.73*xy.x);
    float foam=1.-smoothstep(.17,.73,phase);
    foam+=.64*(1.-smoothstep(.03,.15,abs(phase-1.-sin(xy.x*.87+t*.76)*.28)))*smoothstep(.32,.6,n);
    float glints=smoothstep(.63,.8,noise(xy*float2(2.,6.)+float2(.3,-.9)*t)) * smoothstep(.34,.69,n);
    glints*=smoothstep(.021,.27,v.y);
    float sparkle=pow(saturate(dot(reflect(-v,normal),L)),62);
    col=lerp(col,float3(.96,1.,1.),saturate(foam+.68*glints+sparkle));
    // A very low relief of circular caps. Fade the pattern before subpixel detail shimmers.
    float2 studs=xy*3.2+float2(.016*sin(time+xy.y),.013*cos(time*.9+xy.x));
    float2 cell=frac(studs)-.5;
    float radius=length(cell);
    float footprint=max(length(ddx(studs)),length(ddy(studs)));
    float rim=(1.-smoothstep(.008,.043+footprint*.32,abs(radius-.297)))*(1.-smoothstep(.12,.49,footprint));
    float cap=(1.-smoothstep(.245,.318,radius))*(1.-smoothstep(.14,.43,footprint));
    col+=rim*(.045+dot(cell,float2(-.27,.44)))+cap*.036;
    col*=lerp(float3(.55,.73,.86),1.,shadow);
    float trail=pow(saturate(dot(unit(reflect(-v,normal)),L)),13.);
    col=col*lerp(float3(.162,.295,.532),1.,DAY)+trail*AMBER*float3(.97,.384,.128);
    col+=pools(p,normal,v)*.45;
    return col;
}
void plate(float2 pt, float3 tx,float3 ty, inout float3 n, inout float3 c,float strength){
    float2 d=frac(pt)-.5;
    float r=length(d);
    float pix=clamp(max(length(ddx(pt)),length(ddy(pt))),.002,.50);
    float cover=(1.-smoothstep(.18,.53,pix))*strength;
    float2 dir=d/max(.003,r);
    float cap=1.-smoothstep(.252-pix*.5,.262+pix*.5,r);
    float rim=1.-smoothstep(.017,.054+pix*.55,abs(r-.25));
    float ao=1.-smoothstep(.0,.095+pix*.55,abs(r-.306));
    float cast=(1.-smoothstep(.239,.321+pix,length(d+float2(.064,-.04))))*(1.-cap);
    c*=1.+cover*(.035*cap-.17*ao-.22*cast+.09*rim);
    n=unit(n+cover*rim*(tx*dir.x+ty*dir.y)*.93);
}
void grout(float2 pos,float3 tx,float3 ty,inout float3 n,inout float3 c,float width,float strength,bool interlock){
    float2 px=max(fwidth(pos),.0005);
    float2 q=pos;
    if(interlock)q.x+=.5*(floor(pos.y)-2.*floor(.5*pos.y));
    float2 offset=frac(q+.5)-.5;
    float2 seam=1.-smoothstep(width*.32,width*1.4+px*.5,abs(offset));
    seam*=strength*(1.-smoothstep(.09,.4,px));
    c*=1.-.26*max(seam.x,seam.y);
    c*=1.+.044*strength*(hash(floor(q))-.5)*(1.-smoothstep(.09,.48,max(px.x,px.y)));
    n=unit(n-(tx*sign(offset.x)*seam.x+ty*sign(offset.y)*seam.y)*.61);
}
// One 2 x 2 smooth tile per .625 world units, phase-locked to the
// 3.2 studs/unit baseplates. Integrate the groove by pixel footprint.
void pavement(float2 xz,float3 u,float3 w,inout float3 n,inout float3 c){
    float2 q=xz*1.6;
    float2 cell=frac(q)-.5;
    float2 px=max(fwidth(q),.00005);
    float2 b=abs(cell)-.474;
    float d=.026-(length(max(b,0.))+min(max(b.x,b.y),0.));
    float2 h=max(b,0.)+.00001;
    float2 axis=(b.x<0.&&b.y<0.)?(b.x>b.y?float2(1,0):float2(0,1)):normalize(h);
    float footprint=dot(px,axis);
    float edge=1.-smoothstep(.006,.027+footprint*.35,d);
    float close=1.-smoothstep(.022,.19,footprint);
    float2 dist=.5-abs(cell);
    float2 gap=saturate((min(dist+.5*px,.007)-max(dist-.5*px,-.007))/px);
    float joint=1.-(1.-gap.x)*(1.-gap.y);
    float view=1.-smoothstep(.16,.59,max(px.x,px.y));
    c*=1.-.39*joint*view+.029*edge*close+.035*(hash(floor(q))-.5)*view;
    float2 slope=axis*sign(cell)*edge*close;
    n=unit(n+.53*(slope.x*u+slope.y*w));
}
// The disc's unpainted #636363 mesh is shared by pedestrian tiles and
// the outdoor course. Follow both ends of the tunnel, the elevated return
// and the hairpin. Keep the high parapets, stands and nearby terrace tiled.
bool raceDeck(float3 p){
    bool straight=p.x>-58.8 && p.x<1.26 && p.z>2.36 && p.z<8.01 && abs(p.y)<.03;
    bool bend=p.x>=1.24 && p.x<9.64 && p.z>-8.26 && p.z<8.52 && abs(p.y)<.03;
    bool downhill=p.x>=-18.77 && p.x<1.26 && p.z>-8.26 && p.z< -2.11 &&
                  abs(p.y-clamp((-.4*p.x)-3.5,0.,4.))<.035;
    bool viaduct=p.x>-28.90 && p.x< -18.73 && p.z>-37.96 && p.z< -2.11 && abs(p.y-4.)<.035;
    bool ramp=p.x>-58. && p.x< -28.86 && p.z>-37.96 && p.z< -32.29 &&
              abs(p.y-clamp((p.x+37.375)*4./8.5,0.,4.))<.035;
    return straight || bend || downhill || viaduct || ramp;
}
// Fine matte grain locked to the road. Fade the detail before distant
// texels alias and leave the original white and green prints untouched.
float3 asphalt(float2 xz){
    float span=max(length(ddx(xz)),length(ddy(xz)));
    float grain=(noise(xz*38.)-.5)*.049*(1.-smoothstep(.009,.034,span));
    float wear=(noise(xz*3.2)-.5)*.021*(1.-smoothstep(.10,.38,span));
    return float3(.236,.249,.273)+grain+wear;
}
// Vector road prints. Coordinates are measured in original plate texels,
// including the UV margins cropped off by the road meshes. Integrate each
// bar over the screen pixel so fine crossings settle to their true coverage.
float bandInk(float d,float radius,float px){
    px=max(px,.0001);
    return saturate((min(d+.5*px,radius)-max(d-.5*px,-radius))/px);
}
float dashArea(float t,float duty){
    return floor(t)*duty+min(frac(t),duty);
}
float crosswalk(float2 v,float pitch,float bars,float depth){
    float2 px=max(fwidth(v),.0001);
    float x=v.x/pitch+bars*.5;
    float dx=px.x/pitch;
    float a=clamp(x-.5*dx,0.,bars)-.24;
    float b=clamp(x+.5*dx,0.,bars)-.24;
    float coverage=(dashArea(b,.52)-dashArea(a,.52))/dx;
    return saturate(coverage)*bandInk(v.y,depth*.5,px.y);
}
float lineDist(float2 p,float2 a,float2 b){
    float2 edge=b-a;
    return length(p-a-edge*saturate(dot(p-a,edge)/dot(edge,edge)));
}
float elbow(float2 p,float2 a,float2 b,float2 c){
    return min(lineDist(p,a,b),lineDist(p,b,c));
}
// Smooth 8 x 8 road plates. Keep the playable face stud-free and let the
// seams fade below a pixel, including through the banked return to town.
float3 trackSurface(float2 p,inout float3 normal){
    float3 c=asphalt(p);
    grout(p*.4,float3(1,0,0),float3(0,0,1),normal,c,.006,.54,false);
    return c;
}
float stripeCoverage(float t){
    float w=max(.0001,fwidth(t));
    return saturate((dashArea(t+.5*w,.5)-dashArea(t-.5*w,.5))/w);
}
// Follow the actual polygon edges of the ISLE_HI course. The curb inserts
// stop before the raised slopes by the grid. Do not paint the adjacent town.
float3 trackPrint(float2 p,float3 c){
    float edge,along;
    bool curb=false;
    if(p.x>1.25){
        float2 q=float2(p.x-1.25,abs(p.y-.125));
        edge=lineDist(q,float2(0,2.25),float2(2.25,0));
        along=(q.x-q.y)*.707107;
        curb=true;
    }else if(p.y>0.){
        edge=abs(abs(p.y-5.1875)-2.8125);
        along=p.x;
    }else if(p.x>=-18.75){
        edge=abs(abs(p.y+4.9375)-2.8125);
        along=p.x;
    }else if(p.x<=-28.875){
        edge=abs(abs(p.y+35.125)-2.8125);
        along=p.x;
    }else if(p.y< -30.0625){
        edge=lineDist(p,float2(-28.875,-32.3125),float2(-26.625,-30.0625));
        along=(p.x+p.y)*.707107;
        curb=true;
    }else if(p.y> -10.){
        edge=elbow(p,float2(-21,-10),float2(-20.29,-8.46),float2(-18.75,-7.75));
        along=(p.x+p.y)*.707107;
        curb=true;
    }else{
        edge=abs(abs(p.x+23.8125)-2.8125);
        along=p.y;
    }
    float px=fwidth(edge);
    float3 white=float3(.944,.938,.888);
    float3 red=float3(.86,.094,.054);
    float run=1.-smoothstep(37.25,38.25,-p.x);
    float edgeMark=bandInk(edge-.375,.038,px);
    if(curb){
        float3 kerb=lerp(red,white,stripeCoverage(along*.8));
        c=lerp(c,kerb,bandInk(edge-.151,.15,px));
    }
    // Two rows of one-stud squares directly below the Octan gantry.
    float2 uv=(p-float2(-6.6875,5.1875))*3.2;
    float2 footprint=fwidth(uv);
    float checker=.5+.5*(2.*stripeCoverage(uv.x*.5)-1.)*(2.*stripeCoverage(uv.y*.5)-1.);
    float crossing=bandInk(uv.x,1.,footprint.x)*bandInk(uv.y,6.5,footprint.y);
    c=lerp(c,white,edgeMark*run);
    return lerp(c,lerp(float3(.083,.093,.112),white,checker),crossing);
}
// Curbs follow the original angular baseplate outlines. The green print
// runs just inside each white edging.
float2 roadInk(int id,float2 uv){
    float size=(id>=50&&id<=53)?128.:64.;
    float2 p=uv*size;
    float2 px=max(fwidth(p),.0001);
    float white=0.,green=0.,edge=1000.,centre=1000.,spacing=4.;
    float width=.51;
    [branch]if(id<=44){
        float y=abs(frac(uv.y)*64.-32.);
        white=bandInk(y-17.5,.5,px.y);
        green=bandInk(y-13.5,.5,px.y);
        if(id==43){
            float x=uv.x*10.+.32,dx=px.x/6.4;
            white=max(white,bandInk(y,.51,px.y)*saturate((dashArea(x+.5*dx,.64)-dashArea(x-.5*dx,.64))/dx));
        }
        return float2(white,green);
    }
    [branch]if(id<=48){
        // Most junctions only use texels 13..51. Inset the zebra bars
        // so their ends are square on both the full and cropped tiles.
        if(id==45)p-=64.;
        white=crosswalk(p-float2(32.,47.45),2.,12.,4.8);
        if(id!=46)white=max(white,crosswalk(p.yx-float2(32.,16.55),2.,12.,4.8));
        if(id==48)white=max(white,crosswalk(p-float2(32.,16.55),2.,12.,4.8));
        float2 q=abs(p-32.);
        float2 corner=17.5-q;
        if(id==45){
            white=max(white,bandInk(p.y-14.5,.5,px.y));
            green=bandInk(p.y-18.5,.5,px.y);
        }
        if(id!=48){
            white=max(white,bandInk(p.x-49.5,.5,px.x)*bandInk(p.y-32.,12.75,px.y));
            if(p.y<32.)corner=1000.;
        }
        if(id==46&&p.x<32.){
            corner=float2(p.x-14.5,31.5-p.y);
        }
        if(id==48&&p.x>32.){
            corner=float2(49.5-p.x,8.5-q.y);
        }
        edge=length(max(corner,0.))+min(max(corner.x,corner.y),0.);
        // Short approach dashes on the one extended T-junction.
        if(id==45){
            white=max(white,bandInk(q.x-26.,2.,px.x)*bandInk(q.y,.5,px.y));
            white=max(white,bandInk(q.x,.5,px.x)*bandInk(p.y-58.,2.,px.y));
        }
    }else if(id==49){
        float2 median=p-float2(28.5,31.);
        float d=length(float2(median.x,max(abs(median.y)-6.5,0.)));
        white=max(crosswalk(p-float2(21.,32.),2.,4.,7.5),crosswalk(p-float2(36.5,32.),2.,4.,7.5));
        white=max(white,bandInk(d-3.,.5,fwidth(d)));
        green=bandInk(d,2.5,fwidth(d));
        edge=abs(abs(p.x-30.)-18.5);
    }else if(id==50){
        // Pizzeria. One orthonormal frame for all eight bars across
        // the diagonal. The interrupted centre line stops at both ends.
        float2 rel=p-float2(111.,30.85);
        float2 axis=float2(.55046,.83486);
        white=crosswalk(float2(dot(rel,axis),dot(rel,float2(-axis.y,axis.x))),4.,8.,11.);
        edge=min(elbow(p,float2(44,84),float2(61.5,74),float2(78.5,31)),
                 elbow(p,float2(44,127),float2(90,102),float2(111,55)));
        edge=min(edge,min(lineDist(p,float2(78.5,31),float2(93,21)),lineDist(p,float2(111,55),float2(128,44.5))));
        edge=min(edge,lineDist(p,float2(112,9),float2(128,1)));
        centre=min(elbow(p,float2(44,106),float2(74.5,89),float2(94,43)),
                   lineDist(p,float2(94,43),float2(102,37.5)));
        centre=min(centre,lineDist(p,float2(122,25),float2(128,21.5)));
        width=.72;
    }else if(id==51||id==52){
        bool north=id==51;
        if(!north)p.y=128.-p.y;
        edge=min(elbow(p,float2(72,1),float2(34.5,18.5),float2(17.5,56)),
                 elbow(p,float2(17.5,56),float2(34.5,93),float2(73,111)));
        edge=min(edge,lineDist(p,float2(73,111),float2(89.5,128)));
        float2 tip=north?float2(54,56):float2(62,62);
        float2 bend=north?float2(118,101):float2(110,91);
        edge=min(edge,elbow(p,float2(72,38),tip,bend));
        edge=min(edge,lineDist(p,bend,float2(126,128)));
        centre=min(elbow(p,float2(72,20),float2(49,34),float2(35,56)),
                   elbow(p,float2(35,56),float2(47,77),float2(101,113)));
        centre=min(centre,lineDist(p,float2(101,113),float2(108,128)));
        spacing=3.6;
        width=.66;
    }else if(id==53){
        edge=min(lineDist(p,float2(1.5,0),float2(35,67)),lineDist(p,float2(126.5,0),float2(80,67)));
        edge=min(edge,elbow(p,float2(44,0),float2(64,20.5),float2(84,0)));
        centre=elbow(p,float2(22.5,0),float2(57.5,53),float2(105,0));
        spacing=4.75;
        width=.82;
    }else{
        edge=min(lineDist(p,float2(0,40.5),float2(23.5,64)),elbow(p,float2(0,2),float2(44.2,20),float2(62,64)));
        spacing=3.6;
    }
    float nearest=min(centre,abs(edge));
    white=max(white,bandInk(nearest,width,fwidth(nearest)));
    green=max(green,bandInk(edge-spacing,width,fwidth(edge)));
    return float2(white,green);
}
// Share the lamp grid between TUNNEL02's modeled roof and the open shafts.
float3 shaftCeiling(float2 xz,float h){
    float2 cell=xz*.8;
    float2 st=frac(cell);
    float2 edge=min(st,1.-st);
    float2 aa=clamp(fwidth(cell),.002,.16);
    float2 lines=1.-smoothstep(.008,.022+aa,edge);
    float3 panel=lerp(float3(.101,.128,.179),float3(.176,.204,.258),hash(floor(cell)));
    panel*=1.-.46*max(lines.x,lines.y);
    float2 socket=frac(cell*4.)-.5;
    float width=max(aa.x,aa.y);
    float ring=(1.-smoothstep(.015,.046+width,abs(length(socket)-.302)))*(1.-smoothstep(.035,.12,width));
    panel+=ring*(.014+.157*socket.y);
    float2 bulb=(frac((cell+.5)/5.)-.5)*5.;
    float2 b=max(abs(bulb)-float2(.23,.115),0.);
    float r=length(b);
    float softness=clamp(max(aa.x,aa.y),.01,.16);
    panel*=lerp(1.,float3(.4,.49,.62),crypt.x);
    panel+=float3(.37,.23,.077)*exp(-r*3.);
    panel=lerp(panel,float3(.99,.84,.5),1.-smoothstep(.045,.045+softness,r));
    // Broad ribs, amber sconces and cool edge lights stay visible across
    // the full width of both large underground chambers.
    float2 course=abs(frac((xz+3.125)*.04)-.5)*25.;
    float rib=min(course.x,course.y);
    panel=lerp(panel,float3(.045,.062,.114),1.-smoothstep(.30,.44+softness,rib));
    panel+=float3(.084,.255,.464)*exp(-10.*abs(rib-.27));
    float node=length(max(course-.53,0.));
    panel+=float3(.52,.32,.12)*exp(-node*1.55);
    panel+=float3(1.,.79,.39)*(1.-smoothstep(.03,.12+softness,node));
    return lerp(panel,float3(.069,.082,.130),smoothstep(10.,120.,h)*.78);
}
#include "Foundry.hlsl"
#include "RaceStone.hlsl"
#include "JetCockpit.hlsl"
#include "RoomLight.hlsl"
FS_Output main(FS_Input i){
    FS_Output o;
    if(UseTexture==5){
        float2 pixel=i.TexCoord*float2(640.+2.*Shininess,196.)-float2(Shininess,0.);
        o.Color=jetCockpit(pixel);
        return o;
    }
    if(UseTexture==3){
        o.Color=float4(skyColor(i.Position.xy),1.);
        return o;
    }
    float4 base=float4(ColorRaw&255,(ColorRaw>>8)&255,(ColorRaw>>16)&255,ColorRaw>>24)/255.;
    if(UseTexture==8 || UseTexture==9){
        // Never derive a seam or contact shadow from SV_Position. Each working
        // surface has its own moving basis, including the pull-down shelves.
        float2 local=mul(view,float4(i.WorldPosition,1.)).xy;
        float aspect=clamp(view[2][1]/max(.00001,view[2][0]),.32,4.);
        float cols=view[2][2]==14.?5.:6.;
        float2 u=local*float2(cols,round(cols*aspect));
        if(UseTexture==9)u=float2(local.x*8.,.5);
        float2 aa=max(fwidth(u),.00004);
        float2 edge=.5-abs(frac(u)-.5);
        float2 d=edge/aa;
        float distance=min(d.x,d.y);
        float width=clamp(.007/min(aa.x,aa.y),.42,1.6);
        float groove=1.-smoothstep(width-.37,width+.52,distance);
        float bevel=smoothstep(width-.08,width+.62,distance)*(1.-smoothstep(width+.65,width+1.72,distance));
        float3 col=base.rgb;
        if(UseTexture==8){
            float2 center=local-float2(.50,.51);
            float contact=exp(-dot(center*float2(3.5,6.3),center*float2(3.5,6.3)));
            float side=smoothstep(.0,.045,min(local.x,1.-local.x));
            float pool=exp(-11.*dot(center,center));
            col=lerp(col,float3(.58,.62,.68),.18)*(.785+.157*side+.064*pool-.095*contact);
            col+=float3(.029,.037,.047)*pool;
            col*=1.+(hash(floor(u))-.5)*.023;
        }else{
            col*=lerp(float3(.69,.75,.84),float3(.985,.965,.92),saturate(abs(unit(i.Normal).y)));
        }
        float shade=frac(d.x<d.y?u.x:u.y)<.5?1.:-.45;
        o.Color=float4(saturate(col*(1.-.24*groove+.11*bevel*shade)),1.);
        return o;
    }
    if(UseTexture==7){
        if(int(Shininess)==13){
            float3 eye=unit(-i.WorldPosition);
            float3 r=reflect(-eye,unit(i.Normal));
            float f=1.-saturate(dot(eye,unit(i.Normal)));
            float sheen=pow(saturate(dot(r,unit(float3(-.16,.47,-.87)))),19.);
            float3 tint=lerp(base.rgb,float3(.89,.96,1.),saturate(.34*sheen+.48*f));
            o.Color=float4(tint,.122+.31*pow(f,3.)+.105*sheen);
            return o;
        }
        o.Color=float4(interiorLight(i,base.rgb),1.);
        return o;
    }
    if(UseTexture==2){
        float4 layer=Albedo.SampleLevel(Film,i.TexCoord,0)*base;
        if(Shininess<-.5){
            float2 k=-1./float2(Shininess,Shininess*.75);
            float3 sum=layer.rgb*3.;
            float weight=3.;
            [unroll]for(int dx=-1;dx<=1;dx++)[unroll]for(int dy=-1;dy<=1;dy++){
                float3 tap=Albedo.SampleLevel(Film,i.TexCoord+float2(dx,dy)*k,0).rgb*base.rgb;
                float3 dif=tap-layer.rgb;
                float w=1.-smoothstep(.033,.18,dot(dif,dif));
                sum+=tap*w;weight+=w;
            }
            float3 smoothed=sum/weight;
            float3 bright=lerp(dot(smoothed,float3(.27,.6,.13)),smoothed,1.09);
            float2 corner=i.TexCoord-.5;
            layer.rgb=saturate((bright-.42)*1.035+.424)*float3(1.017,1.013,1.006)*(1.-.168*dot(corner,corner));
        }
        o.Color=layer;
        return o;
    }
    if(UseTexture==4){
        float w=lens.y/12.;
        float2 q=float2(min(i.Position.x,lens.x-i.Position.x),i.Position.y)/w;
        float2 d=frac(q)-.5;
        float v=length(d);
        float border=smoothstep(.009,.032,.5-max(abs(d.x),abs(d.y)));
        float b=.82+.12*border+.17*hash(floor(q/float2(2,1)));
        b+=.19*(1.-smoothstep(.25,.28,v))-.27*(1.-smoothstep(.25,.36,length(d-float2(.018,.04))));
        b+=.37*(smoothstep(.233,.256,v)-smoothstep(.254,.277,v))*(-d.y-d.x)*2.;
        float gap=min(i.Position.x,lens.x-i.Position.x);
        float end=(lens.x-lens.y*1.3333333)*.5-gap;
        float3 bg=float3(.045,.18,.33)*b*(.83+.17*cos(q.y*.39));
        bg=lerp(bg,float3(.025,.086,.163),.8*(1.-smoothstep(0.,.42*w,end)));
        o.Color=float4(bg,1.);
        return o;
    }
    int kind=(int)params.x;
    if (kind==26) {
        // A continuously visible guide, with a 2.4 s raised-cosine pulse.
        // The brighter silhouette reads against both the grey floor and red parts.
        float glow=.5-.5*cos(params.y*2.61799388);
        float3 normal=unit(i.Normal);
        float3 eye=unit(mul(-i.WorldPosition,(float3x3)view));
        float rim=pow(1.-saturate(abs(dot(normal,eye))),1.6);
        float light=.5+.5*dot(normal,L);
        float3 body=lerp(float3(.67,.003,.012),float3(1.,.043,.059),light);
        body=lerp(body,float3(1.,.264,.199),saturate(.11*glow+.73*rim));
        o.Color=float4(body,.225+.255*glow+(.27+.115*glow)*rim);
        return o;
    }
    if(kind==75){
        base=float4(canoePrint(i.TexCoord),1.);
        kind=15;
    }else if(UseTexture==1 && kind!=1 && kind!=2 && kind!=3 && kind!=10)base*=Albedo.Sample(Film,i.TexCoord);
    float3 n=unit(i.Normal);
    float3 v=unit(mul(-i.WorldPosition,(float3x3)view));
    float3 p=mul(i.WorldPosition-mul(view,float4(0,0,0,1)).xyz,(float3x3)view);
    float3 rgb=base.rgb;
    float distance=length(i.WorldPosition);
    float time=params.y;
    // The underground course disables the outdoor sun pass. Keep its
    // bricks anchored to each actual face, even through banked corners.
    if(kind==42){
        // Transparent blue polycarbonate. Keep head-on views clear, with
        // brighter edges and a small moving reflection on the beveled sides.
        float3 r=reflect(-v,n);
        float rim=pow(1.-saturate(abs(dot(n,v))),3.);
        float shine=pow(saturate(dot(r,L)),108.);
        float sky=smoothstep(-.18,.65,r.y);
        float glint=smoothstep(.51,.76,clouds(r.xz/(abs(r.y)+.37)*.47+time*.004));
        float3 tint=lerp(float3(.048,.34,.66),float3(.29,.78,1.),sky);
        tint+=float3(.41,.31,.19)*glint*sky+rim*.46+shine;
        o.Color=float4(saturate(tint),saturate(.209+.43*rim+.54*shine+.085*glint*sky));
        return o;
    }
    if(kind==80){
        // Interior fixtures move with the originating building. Both light
        // channels are local, including while its sections are still falling.
        float fixture=saturate(i.TexCoord.x);
        float contact=saturate(i.TexCoord.y);
        float3 lamp=lerp(float3(1.,.655,.31),float3(1.,.963,.88),DAY);
        float3 sky=float3(.72,.82,1.)*(.105+.32*DAY)*(.84+.24*n.y);
        float fill=.232+.19*saturate(n.y)+.488*fixture;
        float rim=pow(1.-saturate(dot(n,v)),3.);
        float glint=pow(saturate(dot(reflect(-v,n),unit(float3(.31,.92,-.26)))),40.);
        float3 lit=(rgb*(lamp*fill+sky)+(.046*rim+.193*glint)*lamp)*contact;
        float haze=smoothstep(18.,124.,distance);
        o.Color=float4(lerp(saturate(lit),lerp(float3(.114,.16,.26),float3(.68,.79,.91),DAY),.27*haze),1.);
        return o;
    }
    if(kind==79){
        // Miniature room behind the Octan glazing. Match the three strip
        // fixtures in the ceiling. Keep the wall returns darker at the floor.
        float ambient=.34+.12*n.y+.15*DAY;
        float3 lamp=lerp(float3(1.,.73,.39),float3(1.,.94,.8),DAY);
        float3 fill=ambient*float3(.91,.97,1.)+.14*saturate(-n.x);
        float3 color=base.rgb*fill;
        [unroll]for(int j=0;j<3;j++){
            float3 d=float3(31.25,2.27,j==0?-2.8125:j==1?.3125:2.1875)-p;
            float3 light=unit(d);
            float beam=saturate(dot(n,light));
            float gloss=pow(saturate(dot(n,unit(v+light))),42.);
            float spill=1./(1.+.52*dot(d,d));
            color+=lamp*(base.rgb*(.13+beam*.68)+.28*gloss)*spill;
        }
        color*=.77+.23*smoothstep(.06,.42,p.y);
        float haze=smoothstep(23.,131.,distance);
        o.Color=float4(lerp(saturate(color),lerp(float3(.116,.153,.267),float3(.68,.79,.913),DAY),haze*.24),1.);
        return o;
    }
    if(kind==83){
        // Pad-printed delivery tile under broad sky and a soft window
        // reflection. Keep the light on the bevel distinct from the ink.
        float sky=saturate(dot(n,float3(-.24,.67,-.70)));
        float3 r=reflect(-v,n);
        float sweep=pow(saturate(1.-abs(r.y-.42)*1.05),6.);
        float3 light=rgb*(.68+.19*sky+.16*saturate(dot(n,v)));
        light*=lerp(float3(.68,.74,.88),1.,DAY);
        light+=float3(1.,.93,.81)*(.128*sweep+.052*pow(1.-saturate(dot(n,v)),3.));
        o.Color=float4(saturate(light),1.);
        return o;
    }
    if(kind==40||kind==41){
        float3 front=float3(-.35,.83,-.46);
        float lit=.49+.36*saturate(dot(n,front))+.26*saturate(-n.z);
        float rim=pow(1.-saturate(dot(n,v)),3.);
        float sheen=pow(saturate(dot(n,unit(front+v))),24.);
        float3 plastic=rgb*lit*lerp(float3(.58,.685,.85),1.,DAY)+.125*rim+.235*sheen;
        if(kind==41)plastic=rgb*(1.04+.42*NIGHT);
        o.Color=float4(saturate(plastic),1.);
        return o;
    }
    if(kind==72){
        // Deep-blue planetarium panels mounted behind the white arena ribs.
        float3 q=p-float3(-622.82,0.,301.53);
        float h=saturate(q.y/139.);
        float2 st=float2(atan2(q.z,q.x)*.159154943+.5,asin(saturate(unit(q).y))*.159154943);
        float2 g=st*384.;
        float2 seed=floor(g);
        float rnd=hash(seed);
        float2 delta=frac(g)-.5-.55*(float2(hash(seed+5.),hash(seed-12.))-.5);
        float aa=clamp(fwidth(q.y)*.19,.004,.21);
        float spark=smoothstep(.857,.992,rnd)*(1.-smoothstep(.016,.095+aa,length(delta)));
        float3 night=lerp(float3(.202,.29,.462),float3(.027,.047,.133),smoothstep(-.06,.48,h));
        night+=float3(.085,.057,.111)*noise(g*.089);
        night+=float3(.73,.884,1.)*spark*(.84+.15*sin(time*2.+rnd*67.));
        float angle=st.x*20.;
        float upright=abs(frac(angle+.5)-.5);
        float joint=abs(frac((q.y-2.)/19.)-.5);
        float edge=min(upright*3.,joint);
        night=lerp(float3(.113,.167,.239),night,smoothstep(.006,.021+aa*.06,edge));
        float2 strip=float2(upright*55.,(q.y-2.75));
        float r=length(max(abs(strip)-float2(3.9,.25),0.));
        night+=float3(.67,.42,.15)*exp(-r*.48);
        night+=float3(.80,.76,.64)*(1.-smoothstep(.14,.52+aa,r));
        o.Color=float4(night,1.);
        return o;
    }
    if(kind==66){
        o.Color=float4(shaftCeiling(p.xz,distance),1.);
        return o;
    }
    if((kind>=67&&kind<=71)||kind==77||kind==78){
        float3 lit=keepPlastic(p,n,v,rgb,kind,time);
        o.Color=float4(saturate(lerp(lit,float3(.094,.113,.191),smoothstep(29.,184.,distance)*(kind==70?.30:.57))),base.a);
        return o;
    }
    if((kind>=27 && kind<=30) || (kind>=61 && kind<=65) || (kind==4 && params.z<.5)){
        float3 face=geometricFace(i.WorldPosition);
        if(dot(face,v)<0.) face=-face;
        float3 up=float3(0.,1.,0.);
        float3 U=abs(face.x)>abs(face.z)?float3(0.,0.,1.):float3(1.,0.,0.);
        float3 N=unit(lerp(dot(n,face)<0.?-n:n,face,.85));
        float lum=dot(base.rgb,float3(.29,.58,.13));
        float3 across=float3(1,0,0),along=float3(0,0,1);
        float3 glow=0.;
        if(((kind==61 && lum<.025)||kind==28||kind==27) && face.y<-.84){
            o.Color=float4(shaftCeiling(p.xz,distance),base.a);
            return o;
        }
        if(kind==61 || kind==63 || kind==64){
            // Tunnel gantries, the striped dome jumps and their original
            // checker prints. The red/white slope tops are smooth ABS.
            if(kind!=64){
                rgb=base.rgb*.98+.018;
                float2 radial=p.xz-float2(-622.82,301.53);
                if(kind==63 && base.r>.58 && base.g<.18 && abs(face.y)<.025 &&
                   dot(radial,radial)>175.*175. && p.y> -17.3){
                    // Wrap the red perimeter of the dome at its measured
                    // centre. Exactly 960 four-stud bricks close each row.
                    float angle=atan2(radial.y,radial.x);
                    float2 q=float2(angle*(960./6.283185307),(p.y+17.0625)*2.6666667);
                    float3 tangent=unit(float3(-radial.y,0.,radial.x));
                    float row=floor(q.y);
                    float2 px=fwidth(q);
                    float bright=bandInk(q.y-4.,1.,px.y)+bandInk(q.y-38.,1.,px.y);
                    float gold=bandInk(q.y-6.,1.,px.y)+bandInk(q.y-36.,1.,px.y);
                    rgb=lerp(rgb,float3(.969,.949,.88),saturate(bright));
                    rgb=lerp(rgb,float3(1.,.701,.046),saturate(gold));
                    float panel=bandInk(q.y-13.,3.,px.y);
                    float checks=.5+.5*(2.*stripeCoverage(.5*q.x)-1.)*(2.*stripeCoverage((q.y-10.)/6.)-1.);
                    rgb=lerp(rgb,lerp(float3(.079,.095,.124),float3(.94,.949,.964),checks),panel);
                    grout(q,tangent,up,N,rgb,.022,.92,row<10. || row>=16.);
                    float2 lampUV=float2((frac(q.x/16.)-.5)*20.,(q.y-23.)*.375);
                    float d=length(max(abs(lampUV)-float2(.93,.16),0.));
                    float soft=clamp(fwidth(d),.006,.21);
                    rgb=lerp(rgb,float3(.066,.083,.111),1.-smoothstep(.21,.21+soft,d));
                    glow=float3(.40,.19,.06)*exp(-1.65*d)+
                         float3(1.,.92,.70)*(1.-smoothstep(.054,.054+soft,d));
                }else if(abs(face.y)<.58){
                    float2 q=float2(dot(p,U)*.8,p.y*2.6666667);
                    grout(q,U,up,N,rgb,.026,.94,true);
                }else if(face.y>.997){
                    if(kind==63 && base.r<.29 && base.g<.29){
                        rgb=trackSurface(p.xz,N);
                    }else if(base.r>.36){
                        plate(p.xz*3.2,across,along,N,rgb,.72);
                        grout(p.xz*.8,across,along,N,rgb,.014,.7,false);
                    }
                }else if(face.y>.58){
                    grout(p.xz*.8,across,along,N,rgb,.013,.58,false);
                }else{
                    grout(p.xz*.8,across,along,N,rgb,.016,.6,false);
                }
            }
        }else if(kind==62){
            // The cavern floor outside the road is brown, with clusters of
            // grey boulders. Keep exposed studs only on flat upward ledges.
            const bool earthen=base.r>base.g+.06;
            if(earthen && abs(face.y)<.94165){
                rgb=bankFinish(p,face,N);
            }else{
                float3 rock=earthen?float3(.51,.279,.141):float3(.323,.379,.446);
                rgb=rock*(.94+.12*noise(p.xz*.55+p.y*.23));
                if(abs(face.y)<.68)grout(float2(dot(p,U)*.8,p.y*2.6666667),U,up,N,rgb,.035,1.,true);
                else{
                    if(face.y>.997)plate(p.xz*3.2,across,along,N,rgb,.82);
                    grout(p.xz*.8,across,along,N,rgb,.015,.86,false);
                }
            }
        }else if((kind==30 && base.r>.85 && base.g>.54) && abs(face.y)>.65){
            // Painted center strips and the lamp inserts in the portal.
            rgb=base.rgb;
            if(face.y<0.)glow=float3(.44,.344,.124);
        }else if(kind!=29 && kind!=65 && abs(face.y)<.84){
            float2 q=float2(dot(p,U)*.8,p.y*2.);
            rgb=wallFinish(kind,q,U,N);
            float lightX=dot(p,U)*.16;
            float height=frac((p.y+.94)/7.)*7.-3.5;
            float lamp=pow(saturate(cos(lightX*6.283185)),6.)*exp(-abs(height)*1.54);
            float2 lensUV=float2((frac(lightX+.5)-.5)*6.25,height);
            float2 bevel=max(abs(lensUV)-float2(.255,.077),0.);
            float lensDist=length(bevel);
            float aa=clamp(fwidth(lensDist),.006,.16);
            rgb=lerp(rgb,float3(.115,.126,.16),1.-smoothstep(.088,.088+aa,lensDist));
            rgb+=float3(.24,.154,.051)*lamp;
            glow=float3(1.32,1.16,.74)*(1.-smoothstep(.024,.024+aa,lensDist));
        }else if(face.y>.65){
            rgb=trackSurface(p.xz,N);
            // The grid of overhead fixtures above the course uses the same
            // world-space pitch and phase. Reflect their warm pools on ABS.
            float2 d=(frac((p.xz*.8+.5)/5.)-.5)*6.25;
            float pool=exp(-.37*dot(d,d));
            float3 reflected=reflect(-v,N);
            float2 hit=p.xz+reflected.xz*(5.6/max(.16,reflected.y));
            float2 streak=(frac((hit*.8+.5)/5.)-.5)*6.25;
            float sheen=exp(-dot(streak,streak)*1.8)*smoothstep(.19,.53,reflected.y);
            glow=float3(.069,.057,.034)*pool+float3(.091,.081,.068)*sheen;
            if(kind==65)rgb*=float3(1.16,1.085,.97);
        }else{
            float2 tiles=p.xz*.80;
            rgb=lerp(float3(.343,.367,.428),float3(.488,.501,.547),.38+.48*hash(floor(tiles))+.14*lum);
            if(face.y<0.)rgb=float3(.173,.203,.267);
            if(abs(face.y)<.65){
                tiles=float2(dot(p,U)*.8,p.y*2.);
                rgb=lerp(float3(.27,.30,.36),float3(.43,.48,.55),hash(floor(tiles)));
                grout(tiles,U,up,N,rgb,.031,1.,true);
            }else grout(tiles,float3(1,0,0),float3(0,0,1),N,rgb,.015,.9,false);
        }
        float3 lightDir=unit(float3(.35,.81,-.46)+.7*v);
        float3 shine=unit(lightDir+v);
        float spec=pow(saturate(dot(N,shine)),30.);
        float facing=saturate(dot(N,v));
        float fill=.59+.22*facing+.36*saturate(dot(N,lightDir));
        if(kind==29||kind==65){
            // The car lamp lights the course surface in world units
            // along the forward axis, never in projected screen space.
            float3 ray=p-float3(camera[0].w,camera[1].w,camera[2].w);
            float beam=smoothstep(.34,.83,dot(unit(ray),unit(mul((float3x3)camera,float3(0,-.14,1.)))));
            glow+=float3(.135,.157,.186)*beam*(1.-smoothstep(2.,16.,length(ray)));
        }
        float3 castLight=firelight(p,N,v,rgb);
        float dark=max(crypt.x,skyTime.w*smoothstep(45.,77.,-p.x));
        float2 gridD=(frac((p.xz*.8+.5)/5.)-.5)*6.25;
        float pocket=exp(-.252*dot(gridD,gridD));
        float spill=exp(-.77*abs(frac((p.y+.94)/7.)*7.-3.5))*pow(saturate(cos(dot(p,U)*1.00531)),4.);
        float3 ceiling=lerp(float3(.066,.094,.161),float3(.201,.166,.091),pocket);
        float3 ambient=lerp(fill.xxx,float3(.27,.31,.424)*fill+ceiling*.68,dark);
        float3 spots=(pocket*float3(.126,.101,.065)*saturate(N.y)+spill*float3(.33,.184,.058)*saturate(1.-abs(N.y)))*dark;
        glow*=lerp(1.,.49,dark*(kind==29||kind==65));
        rgb=rgb*ambient+float3(.072,.065,.056)*spec+.054*pow(1.-facing,4.)+
            glow+spots*(.48+rgb)+nightBeam(p,N)*(.57+.54*rgb)+castLight*(.27+rgb);
        rgb=lerp(rgb,float3(.074,.099,.168),smoothstep(19.,101.,distance)*.54);
        o.Color=float4(saturate(rgb),base.a);
        return o;
    }
    if(params.z>.5){
        float shadow=visibility(p,n);
        float3 X=float3(1,0,0),Y=float3(0,1,0),Z=float3(0,0,1);
        float gloss=.9;
        // Align the terrace to the pizzeria's actual rotation. The middle
        // walk uses four 2x2 tiles per row, with a paved apron on the left.
        float3 shopU=float3(.829115,0,.559078),shopV=float3(-.559078,0,.829115);
        float3 shopDelta=p-float3(-21.375,0.,-41.75);
        float2 terrace=float2(dot(shopDelta,shopU)+.0625,dot(shopDelta,shopV));
        bool atShop=abs(terrace.x)<4.4 && terrace.y>-5.625 && terrace.y<2.88 && abs(p.y)<.025;
        if(atShop && (kind==11 || kind==3) && terrace.y< -2.50){
            // The left edge of the terrace meets the S bend. Extend the
            // 2x2 paving around Papa, flush with the road and under the pots.
            // Leave the outer shoulder and every printed road plate intact.
            if(terrace.x>=-4.375 && terrace.x<=1.25)kind=11;
            else if(terrace.x>1.25 && terrace.x<1.55)kind=3;
        }
        // The bridge is a separate 130-gray object inset at y=4. Match
        // only its flat deck, preserving all rail and signal colors.
        if((kind==0 || kind==13) && UseTexture==0 && abs(p.y-4.)<.006 &&
           p.x>-26.95 && p.x< -20.18 && p.z>-18.64 && p.z< -14.24 &&
           all(abs(base.rgb-130./255.)<.002))kind=11;
        // The portal behind the pizzeria shares one unpainted #404040
        // group with the floor. Bond only the vertical aprons into the
        // surrounding retaining wall. Never tile the driving surface.
        if(kind==0 && UseTexture==0 && all(abs(base.rgb-64./255.)<.002) &&
           p.x< -36. && p.x> -60. && abs(geometricFace(i.WorldPosition).y)<.69)
            kind=11;
        if(kind==82){
            // Original translucent lens on the four green street lamps.
            float on=smoothstep(.03,.68,NIGHT);
            float3 lensTint=lerp(float3(.87,.687,.232),float3(1.,.906,.613),on);
            o.Color=float4(lensTint,lerp(base.a,1.,on));
            return o;
        }
        if(kind==22){
            float rim=pow(1.-abs(dot(n,v)),2.);
            float spec=pow(saturate(dot(n,unit(v+L))),24.);
            float3 glass=lerp(float3(1.,.72,.014),float3(1.,.952,.327),.28+.67*rim)+NIGHT*float3(.2,.21,.48);
            o.Color=float4(saturate(glass+spec*.79),saturate(.535+.343*rim+.126*spec)*base.a);
            return o;
        }
        if(kind==1){
            rgb=lagoon(p,v,time,shadow);
            float aerial=smoothstep(65.,370.,distance);
            float3 marine=lerp(float3(.064,.34,.62),float3(.477,.765,.931),smoothstep(185.,940.,distance))*lerp(float3(.19,.274,.483),1.,DAY);
            float spray=noise(p.xz*float2(.082,.235)+float2(.01,.065)*time);
            marine+=float3(.025,.07,.098)*(spray-.5);
            rgb=lerp(rgb,marine,aerial);
            rgb=lerp(rgb,skyColor(i.Position.xy),smoothstep(695.,1030.,distance));
            o.Color=float4(rgb,1.); return o;
        }
        float3 terrainMix=0.;
        if(kind==2||kind==3||kind==10){
            // One colour per complete stud. Only filter the outermost pixel
            // of a cell, to prevent stair-stepping at oblique perspectives.
            float2 tile=p.xz*3.2;
            int2 cell=int2(floor(tile))+512;
            float2 off=frac(tile)-.5;
            int2 stepTo=int2(sign(off));
            float2 edge=saturate(.5-(.5-abs(off))/clamp(fwidth(tile),.001,.42));
            [unroll]for(int k=0;k<4;++k){
                int2 corner=int2(k%2,k/2);
                int tag=(int)round(Albedo.Load(int3(cell+corner*stepTo,0)).g*255.);
                if(tag!=2&&tag!=3&&tag!=10)tag=kind;
                float2 coverage=lerp(1.-edge,edge,float2(corner));
                terrainMix+=float3(tag==2,tag==3,tag==10)*coverage.x*coverage.y;
            }
        }
        if(kind==73||kind==74){
            rgb=canopy(i.TexCoord,rgb,kind==73);
            gloss=.75;
        }else if(kind==2||kind==3||kind==5||kind==10){
            float2 uv=p.xz;
            float variation=noise(uv*.35)*.56+noise(uv*1.76)*.25;
            float3 sand=lerp(float3(.955,.693,.333),float3(1.,.905,.63),saturate((variation+.159)*1.3));
            sand*=lerp(float3(.8,.72,.62),1.,smoothstep(-1.94,-1.54,p.y));
            float3 grass=lerp(float3(.04,.469,.21),float3(.538,.836,.094),saturate((variation+.082)*1.15));
            float3 path=lerp(float3(.669,.354,.139),float3(.975,.756,.386),variation+.085);
            if(kind==5)rgb=lerp(float3(.4,.435,.495),float3(.777,.78,.755),variation+dot(rgb,float3(.08,.09,.02)));
            else rgb=sand*terrainMix.x+grass*terrainMix.y+path*terrainMix.z;
            // One world-aligned stud grid across path, beach and lawns.
            float3 plane=geometricFace(i.WorldPosition);
            if(abs(plane.y)>.90){
                plate(uv*3.2,X,Z,n,rgb,kind==5?.62:.89);
                grout(uv*.40,X,Z,n,rgb,.009,.54,false);
            }else{
                n=dot(plane,v)<0.?-plane:plane;
                float3 across=unit(cross(n,Y));
                if(kind==10 && abs(n.y)<.54)rgb=earthBricks(float2(dot(p,across),p.y),across,Y,n);
                else{
                    float3 rise=cross(across,n);
                    float2 panel=float2(dot(p,across)*.8,dot(p,rise)*1.6);
                    grout(panel,across,rise,n,rgb,.011,.52,false);
                }
            }
            gloss=.34;
        }else if(kind==4){
            float3 plane=geometricFace(i.WorldPosition);
            n=dot(plane,v)<0.?-plane:plane;
            float3 axis=abs(n.x)>abs(n.z)?Z:X;
            if(abs(n.y)<.78){
                rgb=earthBricks(float2(dot(p,axis),p.y),axis,Y,n);
            }else{
                rgb=float3(.627,.40,.24);
                grout(p.xz*.8,X,Z,n,rgb,.017,.68,false);
            }
            gloss=.244;
        }else if(kind==11 && abs(geometricFace(i.WorldPosition).y)<.69){
            // Use the face, never a smooth vertex normal, to orient each course.
            // A varying tangent would stretch the brick grid around the bends.
            float3 face=geometricFace(i.WorldPosition);
            float3 U=abs(face.x)>abs(face.z)?Z:X;
            float2 q=float2(dot(p,U)*.88,p.y*2.00);
            float2 brick=floor(q+float2(.5*fmod(floor(q.y),2.),0));
            rgb=lerp(float3(.37,.423,.502),float3(.642,.686,.75),.22+.63*hash(brick));
            n=unit(lerp(n,dot(face,n)>0?face:-face,.76));
            grout(q,U,Y,n,rgb,.034,1.,true);
            gloss=.55;
        }else if(kind==6||kind==11||(kind>=43&&kind<=54)){
            if(kind==11 && raceDeck(p)){
                rgb=trackPrint(p.xz,trackSurface(p.xz,n));
                gloss=.31;
            }else if(kind==11){
                rgb=float3(.673,.688,.704);
                pavement(atShop?terrace:p.xz,atShop?shopU:X,atShop?shopV:Z,n,rgb);
                gloss=.53;
            }else{
                float lum=dot(rgb,float3(.27,.55,.18));
                float2 ink=float2(smoothstep(.568,.784,lum),smoothstep(.055,.27,rgb.g-rgb.r));
                if(kind>=43)ink=roadInk(kind,i.TexCoord);
                rgb=lerp(lerp(asphalt(p.xz),float3(.165,.699,.26),ink.y),float3(.951,.951,.928),ink.x);
                gloss=.235;
            }
        }else if(kind==7){
            float3 u=float3(.829115,0,.559078),w=float3(-.559078,0,.829115);
            float2 q=float2(dot(p,u),dot(p,w));
            rgb=float3(.93,.099,.084);
            grout(q*float2(2.35,4.),u,w,n,rgb,.055,1.,true);
        }else if(kind==8||kind==13){
            float3 u=kind==8?float3(.829115,0,.559078):X;
            float3 w=kind==8?float3(-.559078,0,.829115):Z;
            if(kind==8)rgb=float3(1.,.945,.793);
            // Only a level clutch face takes the stud grid. Use the triangle
            // plane, since a blended vertex normal can vary across one wedge.
            float3 face=geometricFace(i.WorldPosition);
            float up=abs(face.y);
            if(up>.60 && up<.996){
                n=dot(face,n)<0.?-face:face;
                gloss=1.08;
                // Each half of the track curb rises .125 over a .3125 run.
                // Keep a fine molded joint every two pitches and at the ridge.
                if(kind==13 && abs(up-.928477)<.002 && p.y>=.124 && p.y<=.251){
                    float3 along=abs(face.z)>abs(face.x)?X:Z;
                    float3 across=unit(Y-n*n.y);
                    grout(float2(dot(p,along)*1.6,p.y*8.),along,across,n,rgb,.019,.78,false);
                }
            }else if(abs(n.y)<.6){
                float3 axis=abs(dot(n,u))>abs(dot(n,w))?w:u;
                grout(float2(dot(p,axis)*1.6,p.y*3.2),axis,Y,n,rgb,.024,.75,true);
            }else if(n.y>.8 && up>=.996)
                plate(float2(dot(p,u),dot(p,w))*3.2,u,w,n,rgb,.76);
        }else if(kind==12)gloss=.6;
        else if(kind==14)rgb*=float3(.94,1.14,.94);
        else if(kind==16)gloss=1.23;
        else if(kind==76){
            // Baked access to skylight drops toward the roots of each
            // branch. The rounded outer lips catch the moving sun.
            float access=saturate(i.TexCoord.x);
            rgb*=lerp(.64,1.04,access);
            gloss=lerp(.36,1.11,access);
        }
        else if(kind==17)gloss=.48;
        else if(kind==18)gloss=.32;
        else if(kind==20){
            float3 r=reflect(-v,n);
            float f=.31+.47*pow(1.-saturate(dot(n,v)),3.);
            float3 glass=lerp(float3(.08,.226,.389),float3(.57,.835,.996),smoothstep(-.24,.49,r.y));
            glass+=.20*smoothstep(.53,.67,clouds(r.xz/(abs(r.y)+.25)*.53+time*.004));
            rgb=lerp(rgb,glass,f);gloss=1.4;
        }
        float ndl=dot(n,L);
        float hemi=n.y*.5+.5;
        float3 skyLight=lerp(float3(.535,.425,.36),float3(.605,.743,.924),hemi);
        float3 fill=skyLight*.82+float3(.129,.108,.083)+.106*saturate(dot(n,unit(float3(-.60,.49,.65))));
        float3 lit=fill+float3(.536,.455,.34)*saturate(.89*ndl+.11)*shadow;
        float fres=pow(1.-saturate(dot(n,v)),4.);
        float3 reflected=reflect(-v,n);
        float band=smoothstep(.02,.16,reflected.y)*(1.-smoothstep(.25,.75,reflected.y));
        float sheen=pow(saturate(dot(n,unit(v+L))),72.)*shadow*saturate(ndl*6.);
        float3 spec=(band*float3(.076,.097,.118)+float3(.227,.305,.391)*fres)*gloss;
        spec+=sheen*float3(.52,.47,.36)*gloss;
        float3 emission=0;
        float3 bounce=pools(p,n,v);
        lit=lit*lerp(float3(.384,.474,.667),1.,DAY)+bounce;
        lit+=AMBER*float3(.51,.163,.045)*saturate(ndl)*shadow;
        if(kind==20){
            float2 st=float2(abs(n.z)>.62?p.x:p.z,p.y);
            float bands=.87+.12*cos(st.x*11.);
            emission=(float3(1.,.637,.227)*bands+.08)*NIGHT;
            rgb*=1.-.48*NIGHT;
        }
        if(kind==19)emission=rgb*(.9+NIGHT);
        rgb=rgb*lit+spec*(.34+.66*DAY)+emission;
        if(kind==15) rgb=lerp(rgb,base.rgb,.36);
        if(kind==19) rgb=base.rgb*1.25+.18;
        if(kind==12)rgb=lerp(rgb,base.rgb,.22);
        if(kind>=23 && kind<=25) {
            // Title plates are the same glossy plastic as the sets. Darken
            // the tiny junction of each cylinder and its brick at rest.
            float pitch=kind==23?12.25/180.:12.25/63.;
            float front=-27.904-(kind==23?0.:12.25*168./605.+.36+(kind==25?.5*pitch:0.));
            float top=kind==23?.097:(kind==24?.056:.184);
            float2 cell=frac(float2(p.x-6.875,front-p.z)/pitch)-.5;
            float r=length(cell);
            float ring=1.-smoothstep(.008,.135,abs(r-.31));
            float settled=1.-smoothstep(.001,.004,abs(p.y-top));
            rgb*=1.-.42*ring*settled;
            float onCap=1.-smoothstep(.001,.003,abs(p.y-top-.162*pitch));
            rgb+=onCap*(.031+.128*ring*saturate(.35-cell.y-cell.x));
            rgb*=.91+.09*saturate(n.y);
        }
        if(kind==13||kind==8||kind==9||kind==14)rgb*=.78+.22*smoothstep(.0,.39,abs(p.y));
        float3 over=max(rgb-.85,0.);
        rgb=min(rgb,.85)+over/(1.+over*6.25);
        float haze=(1.-exp(-distance*.00245))*smoothstep(2.,35.,distance);
        rgb=lerp(rgb,lerp(float3(.104,.145,.274),float3(.708,.859,.949),DAY),haze);
        [branch]if(NIGHT>.02 && kind!=22){
            float3 eye=float3(camera[0].w,camera[1].w,camera[2].w);
            float halo=0;
            [loop]for(int cell=0;cell<townClusterCount;cell++){
                float3 center=townSphere[cell].xyz-eye;
                float3 miss=center+v*clamp(-dot(center,v),0.,distance);
                [branch]if(dot(miss,miss)<townSphere[cell].w){
                    [unroll]for(int j=0;j<4;j++){
                        float4 lamp=townLamp[4*cell+j];
                        float3 d=lamp.xyz-eye;
                        float rayT=-dot(d,v);
                        float3 radial=d+v*rayT;
                        float r2=dot(radial,radial);
                        halo+=lamp.w*saturate(rayT*.66)*saturate((distance-rayT+.32)*3.)*
                              (1.-smoothstep(6.,25.,r2))*.064/(.17+2.*r2);
                    }
                }
            }
            rgb+=NIGHT*float3(1.,.648,.198)*min(.55,halo);
        }
    }else{
        float3 d=0;
        for(int j=0;j<lightCount;j++){
            float3 dir=unit(lights[j].direction.w==1.?-lights[j].direction.xyz:lights[j].position.xyz-p);
            d+=lights[j].color.rgb*(lights[j].direction.w==0.&&lights[j].position.w==0.?1.:saturate(dot(n,dir)));
        }
        if(!lightCount)d=1.;
        rgb=base.rgb*clamp(d*.72+.185,.48,1.045)+.085*pow(1.-saturate(abs(dot(n,v))),4.);
    }
    if(crypt.x>.0 && kind!=40&&kind!=41){
        float3 spill=firelight(p,n,v,rgb);
        rgb=rgb*lerp(1.,float3(.61,.659,.826),crypt.x)+(spill+nightBeam(p,n))*(rgb+.19);
    }
    o.Color=float4(saturate(rgb),base.a);
    return o;
}


