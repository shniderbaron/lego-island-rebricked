// Lighting for the fixed-lens 3-D sets. q is in original presenter coordinates.
// WorldPosition is a perspective-correct position in the room lens.
float3 roomBeam(float2 q,float2 c,float2 size){
    float2 d=(q-c)/size;
    return exp(-dot(d,d)).xxx;
}
float roomContact(float2 q,float2 a,float2 b,float blur){
    float2 ab=b-a;
    float2 d=q-a-ab*saturate(dot(q-a,ab)/max(1.,dot(ab,ab)));
    return exp(-dot(d,d)/(blur*blur));
}
float3 interiorLight(FS_Input i,float3 tint){
    int room=int(params.x), finish=int(Shininess);
    float t=params.y;
    float3 p=i.WorldPosition, n=unit(i.Normal), v=unit(-p);
    float2 q=float2(320.,196.)+float2(680.,-680.)*p.xy/p.z;
    bool reception=room==1, bay=room==2, lobby=room==3, deck=room>=4 && room<=8;
    float2 uv=q/float2(640,480);
    float3 warm=float3(1.,.82,.53), cool=float3(.44,.79,1.);
    float cycle=.5+.5*sin(t*1.23);
    float3 indirect=.694+float3(.078,.065,.058)*n.y;
    float3 daylight=0,shine=0,glow=0;
    float alarm=0;
    // Alarm state comes from the original script's background ID.
    if(lobby && params.x>3.25)alarm=1.;
    if(finish==14)tint=Albedo.Sample(Film,i.TexCoord).rgb;
    if(finish==7){
        float2 p0=q/float2(640.,196.);
        float3 s=lerp(float3(.08,.44,.89),float3(.88,.96,1.),pow(saturate(p0.y),2.35));
        float2 h=p0*float2(13.,6.)+float2(t*.026,0.);
        float wool=0.;
        [unroll] for(int j=0;j<4;++j){
            float2 a=floor(h),b=frac(h);b=b*b*(3.-2.*b);
            wool+=lerp(lerp(hash(a),hash(a+float2(1,0)),b.x),lerp(hash(a+float2(0,1)),hash(a+1.),b.x),b.y)*(.54/(1u<<j));
            h=h*2.13+39.;
        }
        return lerp(s,1.,smoothstep(.57,.77,wool)*.93);
    }
    if(finish==8){
        float dz=max(q.y-196.,4.);
        float2 uv=float2((q.x-320.)/dz,330./dz);
        float wave=sin(uv.y*6.+uv.x*4.+t)*.5+.5*sin(uv.y*18.-uv.x*6.-t);
        float3 water=lerp(float3(.02,.34,.72),float3(.02,.74,.81),saturate(dz/74.));
        return water+float3(.07,.16,.13)*(.28*wave+.59*smoothstep(.57,.88,wave));
    }
    if(finish==3 || finish==4 || finish==5){
        float2 u=finish==3?float2(p.x,p.z)/58.:
                 finish==5?float2(p.x,p.z)/96.:float2(p.x,p.y)/float2(56.,33.6);
        if(finish==4)u.x+=.5*fmod(abs(floor(u.y)),2.);
        float2 delta=.5-abs(frac(u)-.5);
        float d=min(delta.x,delta.y);
        float edge=1.-smoothstep(.003,.022,d);
        tint*=1.+(hash(floor(u))-.5)*.042-.23*edge+.055*smoothstep(.018,.03,d)*(1.-smoothstep(.032,.051,d));
    }
    // Physical tile lips have their own normals. The fractional part-space
    // coordinates carry the fine seam through the mip footprint at distance.
    if(finish>=10 && finish<=12){
        float2 cell=i.TexCoord;
        if(finish==11)cell.x-=.5*fmod(abs(floor(cell.y+.00001)),2.);
        float2 size=finish==11?float2(56.,33.6):finish==12?76.:58.;
        float2 px=(.5-abs(frac(cell)-.5))*size;
        float2 deriv=max(fwidth(i.TexCoord)*size,.05);
        float2 e=1.-smoothstep(.10,.50+.51*deriv,px);
        float groove=max(e.x,e.y);
        float glint=saturate(1.-abs(min(px.x,px.y)-.68)*2.);
        tint*=1.-.265*groove+.032*glint+.028*(hash(floor(cell))-.5);
        finish-=7;
    }
    float3 key=unit(float3(-.42,.64,-.68));
    float3 bounce=unit(float3(.76,.15,-.56));
    indirect+=.239*saturate(dot(n,key))+.109*saturate(dot(n,bounce));
    // Broad overhead softbox and a cool return from the opposite wall.
    // Soft plastic reflections show the curvature without bleaching the caps.
    float3 reflection=reflect(-v,n);
    float broad=pow(saturate(dot(reflection,unit(float3(-.36,.76,-.66)))),14.);
    float narrow=pow(saturate(dot(reflection,unit(float3(.69,.30,-.60)))),36.);
    shine+=(.040*broad+.074*narrow)*float3(.82,.91,1.);
    if(finish==0)shine+=.075*pow(1.-saturate(abs(dot(n,v))),3.5)*float3(.76,.86,.96);
    if(finish==3 || finish==5){
        float front=saturate((q.y-250.)/230.);
        indirect*=.885+.115*front;
        daylight+=float3(.065,.074,.085)*roomBeam(q,float2(313.,381.),float2(244.,155.));
    }
    shine+=pow(saturate(dot(n,unit(key+v))),64.)*.23+pow(saturate(dot(n,unit(bounce+v))),94.)*.15;
    if(reception||bay){
        [unroll]for(int j=0;j<3;j++){
            float2 spot=bay?float2(219.+j*84.,76.):j==0?float2(100.,123.):j==1?float2(499.,129.):float2(287.,109.);
            float3 source=bay?float3(1.,.83,.53):j<2?float3(1.,.9,.68):float3(1.,.18,.025);
            float a=bay?.84+.11*sin(t*1.54+j*1.21):j==2?.34+.23*sin(t*2.7):.96;
            float dy=max(q.y-spot.y,0.);
            float3 dir=unit((float3(spot.x-320.,196.-spot.y,bay?497.:450.)-p));
            float cone=smoothstep(-9.,43.,q.y-spot.y)*exp(-pow(abs((q.x-spot.x)/(22.+dy*.43)),2.))*exp(-.0045*dy);
            daylight+=a*cone*source*(.13+.29*saturate(dot(n,dir)));
            shine+=.22*a*source*cone*pow(saturate(dot(n,unit(v+dir))),50.);
            glow+=source*a*.27*roomBeam(q,spot,float2(23.,15.));
        }
        float pane=q.x+.31*(q.y-375.)-10.*sin(t*.24);
        daylight+=.20*float3(.72,.88,1.)*(1.-smoothstep(55.,65.,abs(pane-481.)))*smoothstep(300.,356.,q.y);
        if(finish==3){
            if(reception){
                float2 w=float2(p.x+320.,680.-p.z);
                float2 delta=w-float2(205.,124.);
                float2 local=float2(.98384*delta.x-.17903*delta.y,.17903*delta.x+.98384*delta.y);
                float2 outside=max(0.,abs(local)-float2(68.,28.));
                float2 beyond=max(0.,abs(local-float2(2,4))-float2(68.,28.));
                float shade=.28*exp(-dot(outside,outside)/44.)+.18*exp(-dot(beyond,beyond)/310.);
                indirect*=1.-shade-.15*exp(-abs(w.y)/17.);
                daylight*=1.-shade;
            }
            else indirect*=1.-.32*roomContact(q,float2(255,395),float2(399,397),34.)-.24*roomContact(q,float2(79,390),float2(148,335),22.)-.24*roomContact(q,float2(562,387),float2(502,327),22.);
        }
    }else if(room>=11 && room<=14){
        float strip=room==11?95.:room==12?90.:room==13?8.:4.;
        float3 keylight=lerp(float3(.9,.94,1.),float3(1.,.86,.59),room==11||room==12?.78:.10);
        [unroll]for(int j=0;j<3;j++){
            float2 o=j==0?float2(346.,strip):float2(j==1?-51.:691.,33.);
            float3 ldir=unit(float3(o.x-320.,196.-o.y,470.)-p);
            float beam=roomBeam(q,o+float2(4.*sin(.71*t+j),113.),float2(j==0?177.:73.,147.)).x;
            float3 power=j==0?keylight:lerp(float3(.52,.79,1.),float3(.91,.90,.77),.45+.23*sin(.75*t+j));
            daylight+=power*beam*(.13+.24*saturate(dot(n,ldir)));
            glow+=power*.26*roomBeam(q,o,float2(j==0?125.:33.,15.));
            shine+=.20*power*beam*pow(saturate(dot(n,unit(v+ldir))),60.);
        }
        if(finish==3||finish==5)indirect*=1.-.25*roomBeam(q,float2(330,345),float2(124,53));
    }else if(room==15){
        // Local counter lighting and a ground contact pass in the same units
        // as the 3D station. Occlusion follows the furniture, not the lens.
        float3 w=float3(320.+p.x,196.-p.y,680.-p.z);
        indirect*=.91;
        [unroll]for(int j=0;j<2;j++){
            float3 l=float3(j==0?144.:493.,36.,81.);
            float3 d=w-l;
            float3 emit=j==0?float3(1.,.92,.77):float3(.77,.90,1.);
            float cone=exp(-dot(d.xz,d.xz)/22000.)*saturate(1.-abs(d.y)/530.);
            float3 ray=unit(d*float3(-1.,1.,1.));
            daylight+=emit*cone*(.15+.25*saturate(dot(n,ray)));
            shine+=emit*cone*.27*pow(saturate(dot(n,unit(v+ray))),52.);
            glow+=.24*emit*exp(-dot(d,d)/700.);
            float2 leg=abs(w.xz-float2(j==0?163.:457.,93.))-float2(74.,30.);
            float2 outside=max(leg,0.);
            float contact=exp(-dot(outside,outside)/262.)*smoothstep(314.,324.8,w.y);
            indirect*=1.-contact*.47;
        }
        float2 c=w.xz-float2(163.,93.);
        float tray=roomContact(c,float2(-51,4),float2(-4,4),20.);
        float cup=roomContact(c,float2(31,-3),float2(47,-3),19.);
        float radio=roomContact(w.xz,float2(434.,93.),float2(503.,94.),20.);
        if(w.y>250.8 && w.y<252.)indirect*=1.-.36*saturate(tray+cup+radio);
        if(w.y>323.)indirect*=.72+.28*smoothstep(0.,41.,w.z);
        glow+=float3(.15,.061,.006)*roomBeam(q,float2(495,223),float2(40,20));
    }else if(lobby || room>8){
        float3 color=lerp(float3(.31,.61,1.),float3(.05,1.,.98),cycle);
        [unroll]for(int j=0;j<2;j++){
            float2 lamp=room==9?float2(j==0?80.:563.,62.):room==10?float2(j==0?121.:527.,79.):float2(j==0?131.:507.,26.);
            glow+=.46*color*roomBeam(q,lamp,float2(32.,20.));
            daylight+=.46*color*roomBeam(q,lamp+float2(11.*sin(t*.68+j*3.14),113.),float2(81.,110.));
        }
        daylight+=warm*.26*roomBeam(q,float2(320,60),float2(145.,66.));
        if(finish==3 && (lobby||room==9||room==10)){
            float y=room==9?316.:room==10?331.:388.;
            indirect*=1.-.37*roomContact(q,float2(269.,y),float2(376.,y),12.);
        }
    }else{
        indirect+=float3(.022,.048,.10);
        float pulse=sin(.77*t)+sin(.31*t);
        glow+=.25*cool*roomBeam(q,float2(306.+pulse*20.,475.),float2(104.,44.));
        if(room==4)glow+=.19*lerp(float3(1.,.21,.08),float3(.09,.87,1.),cycle)*roomBeam(q,float2(435.,330.),float2(61.,26.));
        if(room==7 || room==8)glow+=warm*.23*roomBeam(q,room==7?float2(335.,114.):float2(323.,110.),float2(89.,40.));
    }
    // All the masking distances are in the rest space of the built set.
    // A sliding camera must never carry a light or shadow across a joint.
    float3 wpos=float3(320.+p.x,196.-p.y,680.-p.z);
    bool atrium=lobby || room==18;
    float occ=0.;
    if(atrium){
        float x=abs(wpos.x-320.);
        float base=3.+.32033*(x-213.);
        if(x>203. && wpos.z<base+5. && wpos.y>43.){
            float r=max(x-208.,0.)*1.05;
            float jamb=abs(r-151.);
            float2 box=max(0.,float2(jamb-49.,abs(wpos.y-172.)-82.));
            occ+=.38*exp(-dot(box,box)*.0094)+.31*exp(-(wpos.y-43.)*.038);
            occ+=.25*exp(-abs(x-203.)*.067);
            if(wpos.x>320.){
                float2 gap=float2(wpos.x-565.8,min(0.,wpos.y-225.));
                occ+=.45*exp(-.083*max(0.,length(gap)-44.));
            }
        }
        if(abs(x-168.5)<31. && wpos.z>39. && wpos.z<=41.26){
            float topShade=max(0.,wpos.y-76.3);
            occ+=.38*exp(-.090*topShade)+.21*exp(-.096*abs(wpos.y-267.4));
            occ+=.38*roomBeam(float2(x,wpos.y),float2(167.,156.),float2(20.,10.)).x;
        }
        if(finish==3){
            occ+=.3*exp(-max(0.,wpos.z-max(0.,base))*.052);
            occ+=.26*roomContact(wpos.xz,float2(203.,72.),float2(435.,72.),39.);
            occ+=.23*roomContact(wpos.xz,float2(286.,128.),float2(360.,128.),21.);
            occ+=.16*roomContact(wpos.xz,float2(61.,64.),float2(92.,64.),19.);
        }
        if(finish==0 && x<139. && wpos.z<27. && wpos.y<287.)occ+=.17*exp(-max(0.,139.-x)*.135);
    }
    // Soft ceiling reflections on molded edges, broad skylight on tiled floors.
    if(finish==3){
        float S=exp(-pow(abs((abs(q.x-320.)-242.)*.018),2.));
        shine+=S*(.054+.026*sin(.048*wpos.z))*float3(.81,.89,1.);
    }
    if(finish==0 || finish==4 || finish==5){
        float edge=pow(1.-saturate(abs(dot(n,v))),3.);
        shine+=.055*edge+.11*pow(saturate(dot(reflection,unit(float3(-.76,.48,-.46)))),23.);
        indirect*=.965;
        // Retain blue mold detail under the two strong lobby lights.
        if(atrium && tint.b>tint.r+.22){daylight*=.53;indirect*=.932;}
        if(finish==4 || (atrium && wpos.z<40. && abs(wpos.x-320.)>200.))daylight*=.68;
    }
    float shadow=1.-min(occ,.59);
    indirect*=shadow;
    daylight*=shadow;
    shine*=shadow;
    float3 col=tint*(indirect+daylight)+shine*(finish==6?.12:finish==2?.32:1.);
    if(finish==1)col=tint*(1.17+.08*cycle)+.10;
    if(alarm>0 && finish!=2)col*=lerp(1.,float3(1.2,.34,.29),alarm);
    // The brightest spill stays outside a key. Dark prints and indicators
    // stay readable even on the smallest yellow tiles in the name book.
    if(params.z>.003 && sky.z>0){
        float2 b=abs(q-sky.xy);
        float2 halfSize=max(float2(3.,3.),sky.zw);
        float d=(length(b/halfSize)-1.)*min(halfSize.x,halfSize.y);
        if(max(halfSize.x,halfSize.y)>1.35*min(halfSize.x,halfSize.y) || room==18){
            float2 e=b-halfSize+4.;
            d=length(max(e,0.))+min(0.,max(e.x,e.y))-4.;
        }
        float3 hue=lerp(float3(.25,.86,1.),float3(1.,.64,.09),params.w);
        float halo=exp(-abs(d)*.17)*.36+exp(-abs(d)*.054)*.12;
        glow+=params.z*hue*(.96+.04*sin(t*6.))*(halo+.08*saturate(-.4*d));
    }
    if(sunlight.w>0.){
        float facing=1.-saturate(dot(n,v));
        glow+=sunlight.x*(.055+.3*pow(facing,2.))*float3(.35,.83,1.);
        col*=1.-.13*sunlight.y;
        if(((room==4&&sunlight.w==325.) || (room==15&&sunlight.w==16.) || (room==2&&sunlight.w==17.) || (room==3&&sunlight.w==56.)) && sunlight.z>.5)
            glow+=float3(.27,.14,.02)*(.7+.3*sin(t*8.));
    }
    return saturate(col+glow);
}
