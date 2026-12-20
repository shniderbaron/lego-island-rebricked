// Resolution-independent jet-ski dashboard. Work in the original plate's
// coordinates, then continue the grips and sleeves into widescreen space.
float jsRect(float2 q,float2 halfSize,float radius) {
    float2 e=abs(q)-halfSize+radius;
    return min(max(e.x,e.y),0.)+length(max(e,0.))-radius;
}
float jsLine(float2 q,float2 a,float2 b){
    float2 d=b-a;
    return length(q-a-d*saturate(dot(q-a,d)/dot(d,d)));
}
float jsOval(float2 v,float2 radii) {
    return (length(v/radii)-1.)*min(radii.x,radii.y);
}
float jsShine(float x,float center,float band){
    float t=(x-center)/band;
    return saturate(1.-t*t);
}
void jsCoat(inout float4 frag,float sdf,float aa,float3 rgb) {
    float a=1.-smoothstep(-aa,aa,sdf);
    frag.rgb=lerp(frag.rgb,saturate(rgb),a);
    frag.a+=a*(1.-frag.a);
}
float3 jsTint(float3 sampleColor) {
    float bright=max(max(sampleColor.r,sampleColor.g),sampleColor.b);
    if(bright<.084)return float3(.105,.131,.184);
    float3 tint=sampleColor/bright;
    return lerp(.95*tint+.026,float3(.95,.98,1.),.25*smoothstep(.68,.99,min(tint.x,min(tint.y,tint.z))));
}
float4 jetCockpit(float2 p) {
    float aa=clamp(.64*fwidth(p.y),.125,.84);
    float x=abs(p.x-320.), y=p.y;
    float side=p.x<320.?-1.:1.;
    float2 h=float2(x,y);
    float3 steel=float3(.53,.61,.68);
    float3 pale=float3(.96,.981,1.);
    float3 charcoal=float3(.039,.057,.086);
    float3 black=float3(.018,.024,.045);
    float3 yellow=float3(1.,.765,.014);
    float3 scarlet=float3(.89,.043,.046);
    // Sample the player's own color selection before drawing the enamel.
    float3 grip=jsTint(Albedo.Load(int3(280,18,0)).rgb);
    float3 hull=jsTint(Albedo.Load(int3(238,181,0)).rgb);
    float4 c=0;
    float2 q;
    float d,e,u,l;
    // Layered deck, two white coamings, and the steering column.
    d=jsRect(float2(x,y-212.),float2(219.+.93*(y-159.),63.),16.);
    jsCoat(c,d,aa,charcoal*(.56+.55*saturate((y-147.)*.04)));
    jsCoat(c,abs(d+4.5)-1.,aa,steel*.56);
    d=jsRect(float2(x-75.,y-105.),float2(26.+.025*y,69.),12.);
    jsCoat(c,d,aa,pale*(.82-.32*exp(-.034*abs(y-44.))+.15*jsShine(x,84.,12.)));
    jsCoat(c,max(d,abs(y-93.-.38*(x-75.))-7.5),aa,hull*.87);
    jsCoat(c,max(d,abs(y-109.-.39*(x-75.))-2.),aa,hull*.74);
    d=jsRect(float2(x,y-185.),float2(82.+saturate((y-123.)*.026)*51.,63.),9.);
    l=.78-.21*smoothstep(160.,172.,y)+.18*jsShine(y,157.,3.)-.22*smoothstep(112.,132.,x);
    jsCoat(c,d,aa,hull*l+.044);
    jsCoat(c,abs(d+4.)-1.,aa,hull*.36);
    d=jsRect(float2(x,y-88.),float2(62.-.073*y,62.),8.);
    jsCoat(c,d,aa,hull*(.47+.29*smoothstep(52.,87.,y)-.15*smoothstep(87.,128.,y))+.025);
    jsCoat(c,max(d,abs(y-85.)-3.5),aa,hull*.93+.085);
    jsCoat(c,jsRect(float2(x,y-113.),float2(25.,48.),4.),aa,hull*.86);
    jsCoat(c,jsRect(float2(x,y-69.),float2(22.,1.3),1.),aa,hull+.21);
    // Radio speaker, brushed rim, cut-outs, two amber studs. The stock
    // information button is a separate live sprite immediately above it.
    q=float2(x,(y-162.)*.972);
    d=length(q);
    jsCoat(c,d-24.,aa,black);
    jsCoat(c,d-22.8,aa,lerp(pale,steel,saturate(.45+q.y*.025)));
    jsCoat(c,d-19.9,aa,lerp(steel,pale,saturate(.53+q.y*.025)));
    float slots=abs(frac((q.y+1.)*.191)-.5)*5.24;
    jsCoat(c,max(length(q+float2(0.,3.))-14.,slots-1.28),aa,charcoal);
    jsCoat(c,length(q-float2(7.,13.))-3.25,aa,black);
    jsCoat(c,length(q-float2(7.,12.6))-2.47,aa,yellow);
    // Moulded pods for the fuel and return icons.
    q=float2(x-163.,y-145.);
    d=jsOval(q,float2(57.5,25.));
    jsCoat(c,d,aa,hull*(.68+.26*jsShine(q.x,-24.,18.)));
    jsCoat(c,jsOval(q+float2(0,8),float2(57.5,21.)),aa,hull*.93+.04);
    q=float2(x-168.+(y-98.)*.083,y-106.);
    jsCoat(c,jsRect(q,float2(35.,42.),14.),aa,hull*(.5+.36*jsShine(q.x,12.,16.)));
    q=float2(x-168.+(y-99.)*.245,y-99.);
    d=jsOval(q,float2(33.3,37.));
    jsCoat(c,d-1.,aa,charcoal);
    jsCoat(c,d,aa,lerp(pale,steel,saturate(.46+q.y*.014)));
    jsCoat(c,d+2.,aa,lerp(steel,pale,saturate(.42+q.y*.015)));
    if(side<0.){
        float2 g=float2(-q.x-.08*q.y,q.y);
        jsCoat(c,jsRect(g-float2(18,0),float2(4.,25.),2.),aa,black);
        jsCoat(c,jsRect(g-float2(-5,-2),float2(10.,18.),3.),aa,float3(.106,.235,.405));
        jsCoat(c,jsRect(g-float2(-5,-11),float2(7.,5.),1.),aa,pale);
        jsCoat(c,jsRect(g-float2(-5,18),float2(13.,3.),1.5),aa,float3(.106,.235,.405));
        jsCoat(c,jsLine(g,float2(-22,-8),float2(-22,8))-1.9,aa,float3(.106,.235,.405));
        jsCoat(c,jsLine(g,float2(-22,8),float2(-14,8))-1.9,aa,float3(.106,.235,.405));
        jsCoat(c,jsLine(g,float2(-25,-12),float2(-21,-7))-1.85,aa,float3(.106,.235,.405));
    }else{
        // The live accelerator bitmap draws both the red fill AND the black
        // silhouette. Leave its full footprint clear at every throttle setting.
        float2 g=float2(q.x,q.y-.126*q.x+4.5);
        jsCoat(c,jsRect(g-float2(0,-4),float2(13.,8.),2.),aa,scarlet);
        jsCoat(c,jsRect(g-float2(-4,-16),float2(5.,4.),1.),aa,scarlet);
        jsCoat(c,jsRect(g-float2(9,-16),float2(4.,4.),1.),aa,scarlet);
        jsCoat(c,jsLine(g,float2(-19,-9),float2(-8,-5))-4.,aa,pale);
        jsCoat(c,jsLine(g,float2(-17,-16),float2(-8,-8))-3.5,aa,pale);
    }


    // Glossy crossbar and instrument rails. Live progress, info and map
    // indicators are drawn by the game on top of this layer as usual.
    float slope=.108;
    float dy=y-(29.+max(0.,x-74.)*slope);
    d=jsRect(float2(x,dy),float2(302.,20.5),7.);
    float k=dy/20.5;
    l=.69+.24*jsShine(k,-.37,.71)-.32*smoothstep(.09,1.,k)-.21*smoothstep(.71,1.,abs(k));
    float3 enamel=grip*l+.022+float3(.41,.36,.27)*jsShine(k,-.34,.105);
    jsCoat(c,d,aa,enamel*lerp(1.,.58,smoothstep(242.,268.,x)));
    jsCoat(c,max(d+1.,abs(dy-13.)-1.),aa,grip*.62);
    if(side>0.){
        q=float2(p.x-476.,y-45.-.098*(p.x-476.));
        jsCoat(c,jsRect(q,float2(85.,12.7),2.),aa,black);
        jsCoat(c,jsRect(q,float2(83.5,10.9),1.8),aa,lerp(pale,steel,saturate(.46+q.y*.054)));
        jsCoat(c,jsRect(q,float2(80.9,8.9),1.),aa,black);
    }
    // Exposed ends of the rubber grips, with stepped ferrules and raised ribs.
    d=jsRect(float2(x-338.,dy),float2(52.,16.),6.);
    l=.5+.54*jsShine(dy,-6.,12.)-.37*smoothstep(3.,16.,dy);
    jsCoat(c,d,aa,float3(.14,.185,.27)*l+.13*jsShine(dy,-7.,2.7));
    float rib=saturate(1.0-abs(frac(x/5.2)-.5)*3.2);
    jsCoat(c,max(d+1.,max(357.-x,x-382.)),aa,lerp(charcoal,steel*.52,rib*jsShine(dy,-6.,17.)));
    jsCoat(c,jsRect(float2(x-386.,dy),float2(5.,18.),2.),aa,steel*l+.24*jsShine(dy,-6.,3.));
    // Open yellow minifigure hands curled around the bar. A raised curve at
    // the inside of each hand exposes the enamel through the finger opening.
    // Match the 20.5-unit bar radius and its rake. The yellow lips overlap
    // the enamel slightly, leaving no air gap at either edge of the clamp.
    float palmY=y-53.18-.108*(x-299.);
    q=float2(x-301.,palmY);
    d=jsRect(q,float2(44.8,36.5),10.);
    e=jsOval(float2(x-261.,palmY),float2(9.2,19.85));
    float socket=max(d,-e);
    c.rgb*=1.-.30*jsShine(socket,0.,6.)*(1.-smoothstep(17.,21.,abs(dy)));
    float across=abs(palmY)/36.5;
    l=.76+.25*jsShine(palmY,-13.,27.)-.32*smoothstep(5.,40.,palmY)-.21*smoothstep(.87,1.,across);
    float rim=.21*jsShine(socket,-3.,2.8);
    float3 gold=yellow*l+float3(.02,.008,.0)+rim+float3(.59,.55,.405)*jsShine(palmY,-23.,4.1);
    gold*=1.-.35*jsShine(e,2.,4.);
    jsCoat(c,socket,aa,gold);
    // Wrist joint and flared white sleeves continue diagonally to the lower
    // screen edge. Their silhouette closes offscreen even on ultra-wide monitors.
    float2 dir=normalize(float2(.781,1.));
    float2 v=h-float2(328.,77.);
    float a=dot(v,dir);
    float b=dot(v,float2(dir.y,-dir.x));
    d=jsRect(float2(a-5.,b),float2(22.,25.),11.);
    jsCoat(c,d,aa,yellow*(.71+.32*jsShine(b,10.,14.))+.046);
    float w=30.+saturate((a-13.)/126.)*18.;
    u=b/w;
    d=max(abs(b)-w,-a+5.-11.*sqrt(saturate(1.-u*u)));
    float3 arm=lerp(float3(.43,.52,.65),pale,smoothstep(-.98,.38,u));
    arm+=.14*jsShine(u,.38,.18)-.19*smoothstep(.81,1.,u);
    arm*=.82+.16*smoothstep(-3.,18.,a);
    jsCoat(c,d,aa,arm);
    float cuff=a+5.*sqrt(saturate(1.-u*u));
    jsCoat(c,max(d,abs(cuff-12.)-5.),aa,arm*1.075);
    jsCoat(c,max(d,abs(cuff-17.)-1.),aa,arm*.71);
    jsCoat(c,max(d,abs(cuff-25.)-3.),aa,grip*(.76+.2*jsShine(u,.36,.39)));
    c.rgb/=max(.001,c.a);
    return c;
}
