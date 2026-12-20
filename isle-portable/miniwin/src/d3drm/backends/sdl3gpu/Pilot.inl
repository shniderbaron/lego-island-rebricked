// Match cockpits.py. Five ten-part player rigs must stay clear of all
// street traffic, signal and lane tracks (220-299).
static constexpr unsigned PlayerRigFirst=300;

// The native gameplay actors use their own LODs, independently of Cast.bin.
// The two shirt pegs come last in each hip group that has them. Leave the
// waistband, axle, low-detail hips and separate parts in the menus intact.
static Uint32 VisibleMeshIndices(const SDL3MeshCache& cache,const Appearance& app,bool outside,bool race)
{
    Uint32 n=static_cast<Uint32>(cache.indexCount);
    // Omit only the neck post in the headless pass. The disc has both
    // the older low-detail shirt and a five-sided post on the high LOD.
    if(app.finish==40 && !SDL_strcmp(app.label,"~viewshirt") && cache.meshGroup){
        const auto& g=*cache.meshGroup;
        const auto nv=g.vertices.size();
        if(n==g.indices.size() && ((nv==22 && (n==60 || n==45)) ||
            (nv==38 && n==120) || (nv==35 && n==84))){
            const auto post=[&](unsigned i){return g.vertices[g.indices[i]].position.y>.70f;};
            while(n>=3 && (post(n-3)||post(n-2)||post(n-1)))n-=3;
        }
        return n;
    }
    // ISLE_HI repeats the two inner race gates as static closed panels.
    // Draw the moving gates alone. The first four yellow triangles paint
    // the centerline. Fail open on any unfamiliar layout or bounds.
    if(race && app.label[0]=='i' && !SDL_strcmp(app.label,"isle_hi") && cache.meshGroup){
        const auto& src=*cache.meshGroup;
        if(n==src.indices.size() && ((n==228 && src.vertices.size()==85) ||
           (n==96 && src.vertices.size()==32) || (n==24 && src.vertices.size()==16))){
            const Uint32 keep=n==228?12u:0u;
            for(Uint32 i=keep;i<n;i++){
                const auto& p=src.vertices[src.indices[i]].position;
                if(p.y<-.015f || p.y>3.953f)return n;
                if(!(p.x>=-59.015f && p.x<=-58.672f && SDL_fabsf(p.z-5.1875f)<2.83f) &&
                   !(p.x>=-58.059f && p.x<=-57.715f && SDL_fabsf(p.z+35.125f)<2.83f))return n;
            }
            return keep;
        }
    }
    if(!outside || app.label[0]!='i' || SDL_strcmp(app.label,"infogron"))return n;
    auto* g=cache.meshGroup;
    if(!g || n!=g->indices.size())return n;
    auto peg=[&](Uint32 i){return g->vertices[g->indices[i]].position.y>.154f;};
    while(n>=3 && (peg(n-3)||peg(n-2)||peg(n-1)))n-=3;
    return n;
}

// Native actors submit two groups for each detailed leg, one for the far
// LOD. Draw the shared molded leg on the first group, preserving outfit
// color, pivot and the original controller's transform for both passes.
template <class Tracks,class Parts,class Emit>
static bool DrawMoldedLeg(const SDL3MeshCache& cache,const Appearance& app,bool outside,
                          const Tracks& tracks,const Parts& parts,Emit emit)
{
    if(!outside || app.label[0]!='l' || (SDL_strcmp(app.label,"leg-lft") && SDL_strcmp(app.label,"leg-rt")))return false;
    const auto* g=cache.meshGroup;
    if(!g || g->texture)return false;
    const auto nv=g->vertices.size(),ni=g->indices.size();
    bool first=(nv==62&&ni==201)||(nv==10&&ni==24)||(nv==17&&ni==48);
    if(!first && !((nv==79&&ni==207)||(nv==25&&ni==72)))return false;
    for(const auto& a:tracks){
        if(a.mode!=PlayerRigFirst+8 || a.count!=2)continue;
        if(first){
            for(unsigned i=0;i<2;++i){
                auto leg=app;
                // A distinct label also keeps the substituted mesh out of
                // this dispatch when it re-enters SubmitDraw.
                SDL_strlcpy(leg.label,"~leg-lft",sizeof(leg.label));
                if(i){
                    leg.color.r=Uint8(leg.color.r*0.66f);
                    leg.color.g=Uint8(leg.color.g*0.66f);
                    leg.color.b=Uint8(leg.color.b*0.66f);
                }
                emit(parts[a.first+i].slot,leg);
            }
        }
        return true;
    }
    return false;
}

// A depth-isolated viewmodel pass for the cockpit or the player's body.
void Direct3DRMSDL3GPURenderer::PilotView(int deck)
{
    if(!m_renderPass || !m_cmdbuf || !(SDL_GetGPUShaderFormats(m_device)&SDL_GPU_SHADERFORMAT_DXIL))return;
    auto props=SDL_GetGlobalProperties();
    SDL_EndGPURenderPass(m_renderPass);
    SDL_GPUColorTargetInfo color{};
    color.texture=m_msColor?m_msColor:m_transferTexture;
    color.load_op=SDL_GPU_LOADOP_LOAD;
    color.store_op=SDL_GPU_STOREOP_STORE;
    if(m_msColor){color.resolve_texture=m_transferTexture;color.store_op=SDL_GPU_STOREOP_RESOLVE_AND_STORE;}
    SDL_GPUDepthStencilTargetInfo dep{};
    dep.texture=m_depthTexture;dep.load_op=SDL_GPU_LOADOP_CLEAR;dep.clear_depth=0;dep.store_op=SDL_GPU_STOREOP_STORE;
    m_renderPass=SDL_BeginGPURenderPass(m_cmdbuf,&color,1,&dep);
    SDL_BindGPUGraphicsPipeline(m_renderPass,m_opaquePipeline);
    D3DRMMATRIX4D id={{1,0,0,0},{0,1,0,0},{0,0,1,0},{0,0,0,1}};
    const int carry=deck?0:int(SDL_GetNumberProperty(props,"view.carry",0));
    const bool motorcycle=!deck && SDL_GetBooleanProperty(props,"view.motorcycling",false);
    const bool cycling=motorcycle || (!deck && SDL_GetBooleanProperty(props,"view.cycling",false));
    const bool skating=!deck && SDL_GetBooleanProperty(props,"view.skating",false);
    const bool roadRide=roadReady && deck>0 && deck==RoomControls::road().vehicle;
    float lens=roadRide?1.232f:deck?1.65f:motorcycle?1.18f:cycling?1.26f:carry?1.32f:1.38f;
    if(roadRide)lens=SDL_min(lens,.915f*float(m_width)/float(m_height));
    else if(deck==1||deck==2)lens=SDL_min(lens,.954f*float(m_width)/float(m_height));
    D3DRMMATRIX4D pr={{SDL_min(1.09f,lens*float(m_height)/float(m_width)),0,0,0},{0,lens,0,0},{0,0,-.002004f,1},{0,0,.02004f,0}};
    memcpy(m_uniforms.projection,pr,sizeof(pr));
    Uint64 ticks=SDL_GetTicks();
    float dt=pilotTick?SDL_clamp(.001f*(ticks-pilotTick),.001f,.075f):.016f;
    pilotTick=ticks;
    float t=m_fragmentShadingData.params[1];
    float turn=SDL_GetFloatProperty(props,"control.steer",0);
    float gas=SDL_GetFloatProperty(props,"control.gas",0);
    float tap=SDL_GetBooleanProperty(props,"control.hand",false)?1.f:0.f;
    float moving=SDL_GetFloatProperty(props,"control.travel",0.f);
    auto ease=[dt](float& x,float to,float k){x+=(to-x)*(1-SDL_expf(-k*dt));};
    ease(stick,turn,10.f);ease(thrust,SDL_max(moving,gas),5.5f);ease(press,tap,16.f);
    phase=SDL_fmodf(phase+dt*(6.1f+thrust*3.3f),6.283185f);
    float bob=deck==1?.013f*SDL_sinf(t*4.6f)+.009f*thrust*SDL_sinf(9*t):
              deck==3?.004f*SDL_sinf(36*t):deck==2?.003f*SDL_sinf(24*t):0.f;
    const bool freeRide=SDL_GetNumberProperty(props,"view.cockpit",0)==deck;
    float speed=freeRide?SDL_GetFloatProperty(props,deck==1?"ski.speed":"buggy.speed",thrust):thrust;
    const bool racing=(deck==1||deck==2) && panel==deck && !freeRide;
    if(racing)speed=SDL_GetFloatProperty(props,"dash.speed",0.f);
    speed=SDL_clamp(speed,0.f,1.f);
    float fuel=freeRide?SDL_GetFloatProperty(props,"buggy.fuel",1.f):thrust;
    if(racing)fuel=.8f;
    const float bank=-(deck==1?.057f:deck==3?.046f:.009f)*stick;
    auto pose=[](D3DRMMATRIX4D m,float x,float y,float z,float angle,float pitch,float yaw) {
        const float a=SDL_cosf(angle),b=SDL_sinf(angle),c=SDL_cosf(pitch),d=SDL_sinf(pitch),e=SDL_cosf(yaw),g=SDL_sinf(yaw);
        D3DRMMATRIX4D q={{a*e,b*c+a*g*d,b*d-a*g*c,0},{-b*e,a*c-b*g*d,a*d+b*g*c,0},{g,-e*d,e*c,0},{x,y,z,1}};
        memcpy(m,q,sizeof(q));
    };
    D3DRMMATRIX4D rig;
    pose(rig,0,bob,0,bank,0,0);
    auto submit=[&](const ActorTrack& a,const D3DRMMATRIX4D& model){
        Matrix3x3 n;
        D3DRMMatrixInvertForNormal(n,model);
        for(unsigned k=a.first;k<a.first+a.count;k++){
            auto& part=parts[k];
            auto app=part.app;
            if(a.mode==200 && !SDL_strcmp(app.paint,"garagePaint")){
                const auto rgb=Uint32(SDL_GetNumberProperty(props,"view.roadPaint",0xcb1220));
                app.color.r=Uint8(rgb>>16);app.color.g=Uint8(rgb>>8);app.color.b=Uint8(rgb);
            }
            auto c=app.color;
            bool glowing=(c.g>226 && c.r<140 && c.b>145)||(c.r==255 && c.g>=233 && c.b<190);
            app.finish=(glowing||a.mode==166||a.mode==167)?41:40;
            if(a.mode>=PlayerRigFirst && a.mode<PlayerRigFirst+50 && a.mode%10==0)
                SDL_strlcpy(app.label,"~viewshirt",sizeof(app.label));
            if(a.mode==154)app.finish=83;
            SubmitDraw(part.slot,model,model,id,n,app);
        }
    };
    auto draw=[&](int tag,float x,float y,float z,float spin=0.f,float pitch=0.f,float yaw=0.f,float stretch=1.f){
        for(const auto& a:tracks){
            if(a.mode!=(unsigned)tag)continue;
            D3DRMMATRIX4D piece,model;
            if(tag==122) {
                // Rotate around the hub first. Steering the complete assembly
                // leaves the direction of the axle independent of wheel phase.
                D3DRMMATRIX4D roll,knuckle;
                pose(roll,0,0,0,0,pitch,0);
                pose(knuckle,x,y,z,0,0,yaw);
                D3DRMMatrixMultiply(piece,roll,knuckle);
            } else pose(piece,x,y,z,spin,pitch,yaw);
            if(stretch!=1.f)for(int j=0;j<3;j++)piece[0][j]*=stretch;
            D3DRMMatrixMultiply(model,piece,rig);
            submit(a,model);
            break;
        }
    };
    if(!deck || roadRide){
        const float aim=-SDL_GetFloatProperty(props,"view.pitch",0);
        // Looking up keeps the item at the lower edge of the frame. For a
        // nod, let the viewmodel eye travel on an arc around the shoulders.
        // This changes only the lens for the figure, never the world camera.
        const float down=(carry||cycling||roadRide)?SDL_max(0.f,aim):aim;
        const int actor=SDL_clamp((int)SDL_GetNumberProperty(props,"view.actor",1)-1,0,4);
        const float sy=SDL_sinf(down),cy=SDL_cosf(down);
        // Use the same bind pose as the outdoor figures. Pitch the upper
        // assembly about its shared axle to reveal the print and toes.
        const unsigned first=PlayerRigFirst+10*actor;
        const ActorTrack* bone[10]={};
        D3DRMMATRIX4D bind[10]={};
        for(const auto& a:tracks){
            if(a.mode<first || a.mode>=first+10)continue;
            unsigned j=a.mode-first;
            bone[j]=&a;
            for(unsigned i=0;i<12;++i)bind[j][i/3][i%3]=a.poses[i];
            bind[j][3][3]=1;
        }
        if(!bone[0])return;
        auto swing=[&](D3DRMMATRIX4D m,int pivot,float angle,float roll=0.f){
            pose(m,0,0,0,roll,angle,0);
            const auto& origin=bind[pivot][3];
            for(int i=0;i<3;i++)
                m[3][i]=origin[i]-origin[0]*m[0][i]-origin[1]*m[1][i]-origin[2]*m[2][i];
        };
        auto body=[&](int j,const D3DRMMATRIX4D& parent){
            if(!bone[j])return;
            D3DRMMATRIX4D model;
            D3DRMMatrixMultiply(model,bind[j],parent);
            submit(*bone[j],model);
        };
        // Let the eye travel forward on the last part of the nod. Keep both
        // arms, belt and torso on the same hinge, with an uninterrupted stride.
        const float nod=SDL_clamp((down-.58f)/.84f,0.f,1.f);
        const float bow=nod*nod*(3.f-2.f*nod);
        const float follow=SDL_clamp((down+.125f)/1.44f,0.f,1.f);
        const float reach=follow*follow*(3.f-2.f*follow);
        // Project actual attachments through this same isolated lens into
        // the virtual coordinates consumed by the game's control manager.
        auto project=[&](const D3DRMMATRIX4D& m,float x,float y,float z,float radius){
            const auto& vt=m_viewportTransform;
            RoomControls::Mount p{};
            float point[3];
            for(int k=0;k<3;k++)point[k]=m[3][k]+x*m[0][k]+y*m[1][k]+z*m[2][k];
            if(point[2]>.02f && vt.scale>0.f){
                float w=.5f*float(m_width),h=.5f*float(m_height);
                p.x=(w*(1.f+pr[0][0]*point[0]/point[2])-vt.offsetX)/vt.scale;
                p.y=(h*(1.f-pr[1][1]*point[1]/point[2])-vt.offsetY)/vt.scale;
                p.rx=w*pr[0][0]*radius/(point[2]*vt.scale);
                p.ry=h*pr[1][1]*radius/(point[2]*vt.scale);
            }
            return p;
        };
#include "Grip.inl"
        if(roadRide){
#include "RoadRide.inl"
            return;
        }
        if(cycling){
#include "Riding.inl"
            return;
        }
        const float eye=1.58f,lead=carry?-.400f+.749f*reach:.198f+.098f*bow;
        const float gait=skating?0.f:SDL_sinf(phase)*thrust;
        pose(rig,0,-eye*cy-lead*sy,eye*sy-lead*cy,0,-down,3.14159265f);
        D3DRMMATRIX4D lean,upper;
        swing(lean,0,.147f+.039f*bow);
        const float stance=.34f*(1-reach)+(skating?-.19f*reach:0.f);
        if(carry || skating){
            // Keep the established shoulder and foot angles when carrying.
            D3DRMMATRIX4D turn,straight;
            memcpy(straight,rig,sizeof(straight));
            pose(turn,0,0,0,0,0,stance);
            D3DRMMatrixMultiply(rig,turn,straight);
        }
        D3DRMMatrixMultiply(upper,lean,rig);
        if(carry){
            D3DRMMATRIX4D shoulder;
            D3DRMMatrixMultiply(shoulder,bind[5],upper);
            float aspect=float(m_width)/float(m_height);
            const float frame[]={-.782f*SDL_clamp(aspect*.5625f,.77f,1.f),-.685f,.522f};
            for(int i=0;i<3;i++){
                const float offset=(1.f-reach)*(frame[i]-shoulder[3][i]);
                upper[3][i]+=offset;
                rig[3][i]+=offset;
            }
        }
        // The molded deck runs along Z. Cancel the rider's yaw on the
        // board alone so the nose always faces the direction of travel.
        // Seat the rear stud between the shoes and clear the toes with the front stud.
        if(skating)draw(172,.15625f*SDL_sinf(stance),-.215f,-.15625f*SDL_cosf(stance),0,0,-stance);
        body(0,upper);
        body(2,upper);
        for(int side=0;side<2;side++){
            const float step=side?-gait:gait;
            D3DRMMATRIX4D bend,local;
            if(carry && side==1){
                // Side 1 is screen left in the mirrored first-person bind.
                // One shoulder chain all the way to the palm. Hold the
                // elbow steady on the board, with a little suspension.
                const bool pizza=carry==1;
                float lift=2.27f-1.04f*down-(pizza?0.f:.09f)+(skating?.31f*reach:0.f);
                lift+=.012f*SDL_sinf(2.65f*t)+.024f*gait-.046f*press;
                swing(bend,5,lift,skating?.115f*bow:0.f);
                D3DRMMatrixMultiply(local,bend,upper);
                body(5,local);
                // Roll the socket on the wrist tenon. walkingRig.py bakes
                // +.39 yaw and a small offset into the molded hand itself.
                D3DRMMATRIX4D wrist,bent,cuff,twist,hand;
                D3DRMMatrixMultiply(wrist,bind[7],local);
                pose(bent,0,0,0,0,-.21f+.48f*reach,0);
                D3DRMMatrixMultiply(cuff,bent,wrist);
                pose(twist,0,0,0,0,0,(pizza?1.78f-.66f*reach:.49f)+.06f*stick);
                D3DRMMatrixMultiply(hand,twist,cuff);
                submit(*bone[7],hand);
                if(pizza){
                    D3DRMMATRIX4D socket,grip,tile,model;
                    pose(socket,0,0,0,0,0,-.39f);
                    D3DRMMatrixMultiply(grip,socket,hand);
                    // Track 154 is the centered two-stud tile. Its .101
                    // thickness fits between the jaws of the .120 bore.
                    pose(tile,.018f+.013f,-.158f-.211f,0,0,-1.57079633f,0);
                    // Account for the rounded ends of the clip, narrower
                    // than the bore itself, at the jaw contact.
                    for(int k=0;k<3;k++)tile[1][k]*=.855f;
                    D3DRMMatrixMultiply(model,tile,grip);
                    for(const auto& a:tracks)if(a.mode==154){submit(a,model);break;}
                }
                RoomControls::skating()={project(hand,0,-.158f,0,.102f),project(hand,0,-.064f,0,.059f),
                                         project(hand,0,0,0,.072f)};
                SDL_SetBooleanProperty(props,"view.heldDrawn",true);
            }else{
                const float lift=carry?.56f+(skating?.65f:.35f)*reach-.17f*step:.96f-.39f*step+.43f*press;
                swing(bend,4+side,lift,skating?(side?.115f:-.247f)*bow:0.f);
                D3DRMMatrixMultiply(local,bend,upper);
                body(4+side,local);
                body(6+side,local);
            }
            swing(bend,8+side,skating?0.f:.12f+.39f*step);
            D3DRMMatrixMultiply(local,bend,rig);
            body(8+side,local);
        }
        return;
    }
    draw(100+deck*10,0,0,0);
    auto grip=[&](int s,float x,float y,float z,float roll,float angle){
        draw(deck==2?144:140,x,y,z,roll,angle);
        draw(140+deck,x,y,z,deck==2?.39f*s-stick*.15f:deck==3?.23f*s:roll+.21f*s,.06f*thrust);
    };
    if(deck==1){
        const float lean=-.106f*stick, yaw=.2f*stick;
        // The rotating fork pivots at the fixed hinge pin at (0, -.484, 1.523).
        D3DRMMATRIX4D handle;
        pose(handle,0,0,0,lean,0,yaw);
        for(int i=0;i<3;i++)handle[3][i]=.177f*handle[1][i]+.282f*handle[2][i];
        handle[3][1]-=.484f;handle[3][2]+=1.523f;
        draw(111,handle[3][0],handle[3][1],handle[3][2],lean,0,yaw);
        for(int s:{-1,1}){
            float h[3];
            for(int i=0;i<3;i++)h[i]=handle[3][i]+.832f*s*handle[0][i]-.092f*handle[2][i];
            draw(145,h[0],h[1],h[2],lean,-.125f*thrust-.093f*press,yaw+s*.204f);
            draw(141,h[0],h[1],h[2],lean-.268f*s,.063f*thrust);
            draw(101,.61f*s,-.724f,1.618f,racing?1.98f-3.95f*(s<0?fuel:speed):s<0?1.98f-3.95f*speed:(freeRide?-1.18f:-1.16f*stick));
        }
    }
    if(deck==2){
        // Signed road speed, including coasting, reversing and the starting grid.
        // One turn is one circumference of the moulded .492-radius tire.
        const float roadSpeed=SDL_GetFloatProperty(props,racing?"dash.roll":"buggy.roll",0.f);
        tireAngle=SDL_fmodf(tireAngle+dt*roadSpeed/.492f,6.283185307f);
        const float wheel=-stick*.93f, rake=.31f;
        draw(121,0,-.673f,1.416f,wheel,rake);
        for(int s:{-1,1}){
            const float a=s*1.43f-wheel,x=.39f*SDL_sinf(a),y=.39f*SDL_cosf(a);
            const float cy=-.673f+y*SDL_cosf(rake),cz=1.416f+y*SDL_sinf(rake);
            draw(144,x,cy,cz,-a,rake-.058f*press);
            draw(142,x,cy,cz,.31f*s-stick*.14f,.06f*thrust);
            draw(122,s*1.353f,-.949f,2.805f,0,tireAngle,.236f*stick);
        }
        if(racing)draw(128,0,0,0);
        D3DRMMATRIX4D chassis,plate;
        SDL_memcpy(chassis,rig,sizeof(rig));
        for(int s:{-1,1}){
            // Each needle rotates in the same tilted coordinate frame as its own dial.
            pose(plate,.774f*s,-.734f,1.675f,0,.255f,.22f*s);
            D3DRMMatrixMultiply(rig,plate,chassis);
            draw(s<0?126:127,0,0,0);
            draw(101,0,0,-.119f,1.94f-(s<0?3.91f*speed:3.84f*fuel));
        }
        SDL_memcpy(rig,chassis,sizeof(rig));
        for(int i=0;i<9&&i<9.f*speed;i++)
            draw(i<5?123:i<7?124:125,(i-4)*.064f,-.614f,1.621f);
    }
    if(deck==3){
        if(panel==3){
            draw(133,0,0,0);
            for(int j=0;j<SDL_min(14,flightLights);j++)
                draw(134,.50f+(j%7)*.034f,-.395f-.035f*(j/7),1.31f);
        }
        draw(132,0,-.77f,1.715f,-t*2.54f);
        for(int s:{-1,1}){
            float x=panel==3?.304f*s+.059f*stick:.697f*s+.124f*stick;
            float y=(panel==3?-.626f:-.68f)+.036f*s*stick;
            draw(131,x,y,1.395f+.107f*thrust,-.27f*stick);
            grip(s,x,y,1.395f+.107f*thrust,1.5708f*s-.27f*stick,-.11f*press);
            draw(147,x,y+.244f-.054f*press,1.351f+.106f*thrust);
            draw(101,.572f*s,-.775f,1.735f,.43f-1.5f*thrust+.68f*s*stick);
        }
    }
    if(!racing)return;
    D3DRMMATRIX4D mount,base,tmp;
    // Both instruments mount on the fixed fascia. Neither rotates with the controls.
    const float boardScale=deck==1?.706f:.713f;
    if(deck==1){
        draw(129,0,0,0);
        pose(tmp,1.503f,-.813f,1.79f,0,.106f,.134f);
    }
    else pose(tmp,1.196f,-.731f,1.452f,0,.086f,.126f);
    for(int row=0;row<3;row++)for(int col=0;col<3;col++)tmp[row][col]*=boardScale;
    D3DRMMatrixMultiply(mount,tmp,rig);
    SDL_memcpy(rig,mount,sizeof(rig));
    draw(160,0,0,0);
    const float scale=240.f*lens/rig[3][2];
    SDL_SetFloatProperty(props,"dash.x",320.f+scale*rig[3][0]);
    SDL_SetFloatProperty(props,"dash.y",240.f-scale*rig[3][1]);
    SDL_SetFloatProperty(props,"dash.scale",boardScale*scale);
    SDL_SetBooleanProperty(props,"dash.active",true);
    if(previousCourse!=deck)dashLid=0.f;
    for(int j=0;j<3;j++){
        const float target=SDL_clamp(SDL_GetFloatProperty(props,j==0?"dash.rider":j==1?"dash.one":"dash.two",0.f),0.f,1.f);
        if(previousCourse!=deck)dashProgress[j]=target;
        ease(dashProgress[j],target,8.f);
        const float dx=.53f*dashProgress[j];
        if(j==0){
            draw(164,dx-.265f,-.033f,-.039f,0,0,0,SDL_max(dx,.001f));
            draw(163,dx-.265f,-.033f,-.054f);
        }else draw(160+j,dx-.265f,j==1?-.018f:-.048f,-.041f);
    }
    previousCourse=deck;
    ease(dashLid,SDL_GetBooleanProperty(props,"dash.open",false)?1.f:0.f,16.f);
    if(dashLid<.012f)return;
    // Both charts unfold on the outboard hinge, clear of the road and the bow.
    pose(base,0,.081f,-.031f,0,(1.f-dashLid)*1.51f,0);
    D3DRMMatrixMultiply(tmp,base,rig);
    SDL_memcpy(rig,tmp,sizeof(tmp));
    draw(165,0,0,0);
    draw(165+deck,0,0,0);
    for(int j=2;j>=0;--j){
        const float u=SDL_GetFloatProperty(props,j==0?"dash.u0":j==1?"dash.u1":"dash.u2",-1.f);
        const float v=SDL_GetFloatProperty(props,j==0?"dash.v0":j==1?"dash.v1":"dash.v2",-1.f);
        if(u<-.04f||u>1.04f||v<-.04f||v>1.04f)continue;
        draw(j?160+j:163,.53f*SDL_clamp(u,.02f,.98f)-.265f,.432f-.412f*SDL_clamp(v,.03f,.97f),-.033f+.005f*j);
    }
}
