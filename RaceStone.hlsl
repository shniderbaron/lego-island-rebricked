// Race masonry is locked to the level, not to the per-pixel normal. At the
// far end of the course dot(p, normalize(cross(up, geometricFace(...))))
// multiplied derivative noise by 780 units and made whole bricks change ink.
// Select one of four fixed grids. The cut lies in a gap between the measured
// bank angles. A diagonal run retains its full physical pitch on both sides.
float3 bankAxis(float3 face){
    float2 a=abs(face.xz);
    if(min(a.x,a.y)>.319*max(a.x,a.y))
        return float3(.70710678,0.,face.x*face.z>0.?-.70710678:.70710678);
    return a.x>a.y?float3(0.,0.,1.):float3(1.,0.,0.);
}

// Box filter each side of the moulded joint independently. The two bevels
// cancel at a distance instead of swapping normals at a subpixel seam.
float stoneJoint(float phase,float width,float px,out float slope){
    px=max(px,.0002);
    float halfBand=.5*width;
    float low=bandInk(phase+halfBand,halfBand,px);
    float high=bandInk(phase-halfBand,halfBand,px);
    slope=(high-low)*(1.-smoothstep(.055,.28,px));
    return (high+low)*(1.-smoothstep(.17,.61,px));
}

// First filter in X within a single row. The two sample positions straddle
// the nearest stud boundary. Both resolve to the same brick inside a 2 or 4.
float3 bankCell(float x,float row,out float size){
    float r=hash(float2(floor(x*.25),row));
    size=r<.51?4.:r<.84?2.:1.;
    float a=hash(float2(floor(x/size)*size,row)+float2(29.7,63.1));
    return a<.08?float3(.416,.227,.126):a<.32?float3(.553,.311,.188):
           a<.68?float3(.623,.382,.234):a<.95?float3(.721,.474,.306):float3(.817,.618,.415);
}
float3 bankRow(float u,float row,float px,out float bevel){
    float x=u+2.*frac(row*.5);
    float split=floor(x+.5);
    float left,right;
    float3 a=bankCell(split-.5,row,left);
    float3 b=bankCell(split+.5,row,right);
    float joint=stoneJoint(x-split,.025,px,bevel);
    float boundary=(left!=right || frac(split/right)==0.)?1.:0.;
    bevel*=boundary;
    return lerp(a,b,saturate(.5+(x-split)/px))*(1.-.29*joint*boundary);
}
float3 bankFinish(float3 p,float3 face,inout float3 n){
    float3 side=bankAxis(face);
    float2 q=float2(dot(p,side)*3.2,(p.y+.125)*2.6666667);
    float2 px=max(fwidth(q),.0002);
    float split=floor(q.y+.5);
    float a,b,slope;
    float3 lower=bankRow(q.x,split-1.,px.x,a);
    float3 upper=bankRow(q.x,split,px.x,b);
    float w=saturate(.5+(q.y-split)/px.y);
    float joint=stoneJoint(q.y-split,.025,px.y,slope);
    float3 ink=lerp(lower,upper,w)*(1.-.29*joint);
    float3 hill=unit(float3(0,1,0)-face*face.y);
    float3 across=unit(side-face*dot(face,side));
    float detail=1.-smoothstep(.27,1.,max(px.x,px.y));
    n=unit(n-.5*detail*(across*lerp(a,b,w)+hill*slope));
    float lip=bandInk(q.y-split+.055,.022,px.y);
    return lerp(float3(.61,.379,.234),ink,detail)*float3(.945,.911,.904)+
           float3(.091,.071,.041)*lip*detail;
}

// Tunnel brick bond, retaining the continuous original stripe and checker
// pattern. Blend inks across edges even when the row straddles a single pixel.
float3 wallRow(int kind,float u,float row,float px,out float bevel){
    float x=u+frac(row*.5);
    float split=floor(x+.5);
    float w=saturate(.5+(x-split)/px);
    float detail=1.-smoothstep(.13,.53,px);
    float m=lerp(hash(float2(split-1.,row)),hash(float2(split,row)),w);
    m=lerp(.5,m,detail);
    float3 grey=lerp(float3(.286,.326,.397),float3(.52,.574,.66),m);
    float3 amber=lerp(float3(.504,.301,.152),float3(.823,.587,.328),m);
    float3 rgb=kind==27?amber:grey;
    float band=row-14.*floor(row/14.);
    if(band==1.)rgb=lerp(rgb,float3(.885,.189,.047),.91);
    if(band==2.)rgb=lerp(rgb,float3(.968,.777,.082),.91);
    if(band==6.){
        float odd=frac((split+row)*.5)*2.;
        float stripe=lerp(.5,lerp(1.-odd,odd,w),detail);
        rgb=lerp(float3(.145,.166,.202),float3(.87,.882,.898),stripe);
    }
    float seam=stoneJoint(x-split,.034,px,bevel);
    return rgb*(1.-.30*seam);
}
float3 wallFinish(int kind,float2 q,float3 u,inout float3 n){
    float2 px=max(fwidth(q),.0002);
    float split=floor(q.y+.5);
    float a,b,slope;
    float3 lower=wallRow(kind,q.x,split-1.,px.x,a);
    float3 upper=wallRow(kind,q.x,split,px.x,b);
    float w=saturate(.5+(q.y-split)/px.y);
    float joint=stoneJoint(q.y-split,.034,px.y,slope);
    float detail=1.-smoothstep(.38,1.04,px.y);
    n=unit(n-.66*detail*(u*lerp(a,b,w)+float3(0,slope,0)));
    float3 distant=kind==27?float3(.695,.456,.232):float3(.483,.456,.476);
    return lerp(distant,lerp(lower,upper,w)*(1.-.30*joint),detail);
}
