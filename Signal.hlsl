// One indexed drawing path for instanced opening bricks, print dissolve and
// transparent guidance. Positive view Z, reversed depth like the main pass.
struct Output {
    float4 position : SV_Position;
    float3 world : TEXCOORD0;
    float3 normal : TEXCOORD1;
    float4 pigment : TEXCOORD2;
    float2 uv : TEXCOORD3;
    float3 local : TEXCOORD4;
};
#ifdef VERTEX
struct Brick {float4 pivot, right, up, color;};
cbuffer Batch : register(b0,space1) {float4 lens; Brick part[128];};
Output main(float3 p:TEXCOORD0,float3 n:TEXCOORD1,float2 uv:TEXCOORD2,uint id:SV_InstanceID) {
    Output o=(Output)0;
    if(lens.z>0) {
        o.position=float4(p.xy*float2(2,-2)+float2(-1,1),.9999,1);
        o.uv=uv;
        return o;
    }
    Brick b=part[id];
    float3x3 frame=float3x3(b.right.xyz,b.up.xyz,cross(b.right.xyz,b.up.xyz));
    float3 center=b.pivot.xyz;
    float3 v=center+mul(p,frame)*b.pivot.w;
    o.position=float4(v.xy*lens.xy,.05,v.z);
    o.local=p;
    o.world=v;
    o.normal=mul(n,frame);
    o.pigment=float4(b.color.rgb,uv.x);
    o.uv=float2(b.color.w,uv.y);
    return o;
}
#else
Texture2D plate : register(t0,space2);
SamplerState filtered : register(s0,space2);
cbuffer Display : register(b0,space3) {
    float4 display; // aspect, time, mode, mix
    float4 target; // eye-relative position, minimum shaft radius
    float4 vertical;
    float4 scale;
};
float4 guide(float2 uv) {
    float t=display.y;
    float2 ndc=float2(2*uv.x-1,1-2*uv.y);
    float3 ray=float3(ndc/scale.xy,1), up=vertical.xyz;
    float floorY=dot(target.xyz,up);
    float3 horizontal=target.xyz-up*floorY;
    float d=max(.03,length(horizontal));
    float3 aim=horizontal/d;
    float fwd=dot(ray,aim);
    float side=dot(ray,cross(up,aim));
    float dist=d/max(.001,fwd);
    float height=dot(ray,up)*dist-floorY;
    // Keep a small angular footprint across the far side of the island.
    float r=clamp(.25+d*.013,.31,2.2);
    float x=abs(side*dist)/r;
    float shimmer=.5+.5*sin(2.8*t-height*1.5);
    float beam=smoothstep(-.09,.07,height)*(1-smoothstep(31,72,height))*step(.005,fwd);
    float glow=beam*exp(-x*1.36);
    float shaft=beam*(1-smoothstep(.4,1.05,x));
    float core=beam*exp(-x*x*13);
    float surface=floorY/min(-.0001,dot(ray,up));
    float radius=length(surface*ray-target.xyz);
    float aa=clamp(fwidth(radius),.035,.36);
    float wave=frac(.78*t);
    float ring=1-smoothstep(.04,.08+aa,abs(radius-1.42));
    ring+=.75*(1-wave)*(1-smoothstep(.02,.06+aa,abs(radius-1.42-wave*1.05)));
    ring*=step(.0,surface)*step(dot(ray,up),-.0001);
    float strength=saturate(.64*glow+(.18+.14*shimmer)*shaft+.37*core+.92*ring);
    float3 color=lerp(float3(1,.43,.025),float3(1,.90,.18),saturate(.95*shaft+ring));
    color=lerp(color,float3(1,1,.94),saturate(core+.40*ring));

    // Sight line through scenery, with a single diamond at the foot. Beyond
    // the FOV it moves to the rim and points back to the destination.
    float3 tip=target.xyz+up*(2.6+.14*sin(t*3.4)+d*.016);
    float2 pos=tip.xy*scale.xy/max(tip.z,.001);
    if(tip.z<.001)pos=float2(tip.x<0?-2:2,0);
    float k=max(abs(pos.x)/.88,abs(pos.y)/.74);
    float2 q=(ndc-pos/max(k,1))*float2(display.x,1);
    float2 dir=normalize(pos*float2(display.x,1)+1e-6);
    float2 arrow=float2(dot(q,dir),dot(q,float2(-dir.y,dir.x)));
    float diamond=abs(q.x)+abs(q.y);
    float markDist=k>1?max(abs(arrow.y)-.043,abs(arrow.x+.86*abs(arrow.y)-.017)-.010):abs(diamond-.036)-.008;
    float outline=1-smoothstep(.004,.008,markDist);
    float mark=1-smoothstep(-.001,.003,markDist);
    color=lerp(color,float3(.29,.115,.01),outline);
    color=lerp(color,float3(1,.98,.65),mark);
    return float4(color,max(strength*.88,outline)*display.w);
}
float4 main(Output i):SV_Target0 {
    if(display.z>1.5)return guide(i.uv);
    if(display.z>.5) {
        float2 xy=(i.uv-.5)*float2(display.x,1)*1.5+.5;
        float2 e=abs(xy-.5);
        float a=1-smoothstep(.5-fwidth(xy.y)*.5,.5+fwidth(xy.y)*.5,max(e.x,e.y));
        return float4(plate.Sample(filtered,xy).rgb*a*target.x,display.w);
    }
    float3 n=normalize(i.normal), v=normalize(-i.world);
    float3 l=normalize(float3(-.49,.72,-.64));
    float3 r=reflect(-v,n);
    float diffuse=.54+.52*saturate(dot(n,l))+.10*n.y;
    float rim=pow(saturate(1-dot(n,v)),4);
    float3 c=i.pigment.rgb;
    float3 spec=pow(saturate(dot(l,r)),22)*float3(.45,.42,.41);
    // Two rectangular softboxes and a cool edge light in black space.
    float box=smoothstep(.66,.97,r.y)*(1-smoothstep(.47,.89,abs(r.x)));
    spec+=.27*box+.18*pow(saturate(dot(r,normalize(float3(.85,.20,-.46)))),40);
    float3 lit=(c*diffuse+spec+.11*rim)*i.pigment.a;
    // Soft contact under each raised stud. Even at the lock-up the mold
    // should read as a 3D part before it dissolves to the printed surface.
    float2 p=i.local.xy;
    float lip=max(abs(p.x),abs(p.y));
    float contact=(1-smoothstep(.29,.40,length(p-float2(.04,-.052))))*.45;
    float seam=.33*smoothstep(.444,.496,lip);
    float top=1-smoothstep(.002,.014,abs(i.local.z+.60));
    lit*=1-top*saturate(contact+seam);
    lit+=.045*smoothstep(.76,.775,-i.local.z);
    lit+=.07*pow(saturate(abs(r.x)),16);
    return float4(saturate(lit)*i.uv.x,1);
}
#endif
