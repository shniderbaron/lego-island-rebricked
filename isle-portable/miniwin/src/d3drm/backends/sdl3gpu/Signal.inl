// Realtime opening with locally sampled colours, plus the navigation overlay.
#include "LogoArt.inl"
namespace Signal {
struct V { float x,y,z; };
struct Four { float x,y,z,w; };
struct Pose { Four center,u,v,color; };
struct Batch { Four lens; Pose instance[128]; };
struct Display { Four settings,target,up,fov; };
static float ramp(float lo,float hi,float t){
    float a=SDL_clamp((t-lo)/(hi-lo),0.f,1.f);
    return a*a*(3-2*a);
}
static float rnd(unsigned i){
    i^=i>>16; i*=0x7feb352du; i^=i>>15; i*=0x846ca68bu; i^=i>>16;
    return float(i>>8)*(1.f/16777216);
}
// One-stud hollow mold, contact shading inside the socket and rounded stud.
// Far pieces share a simpler mold. Quads are double sided, normals explicit.
static void moldBrick(MeshGroup& m,bool near){
    m.quality=D3DRMRENDER_GOURAUD;
    auto point=[&](V p,V n,float ao=1){
        m.vertices.push_back({{p.x,p.y,p.z},{n.x,n.y,n.z},{ao,0}});
    };
    auto join=[&](){
        Uint16 k=Uint16(m.vertices.size()-4);
        for(int i:{0,1,2,0,2,3})m.indices.push_back(Uint16(k+i));
    };
    auto face=[&](V a,V b,V c,V d,V n,float ao=1.f,float shade=1.f){
        point(a,n,ao);point(b,n,ao);point(c,n,shade);point(d,n,shade);join();
    };
    constexpr float edge=.494f, lip=.37f, front=-.6f,back=.6f;
    auto sq=[](int i,float r,float z)->V{return {(i&2)?r:-r,((i+1)&2)?r:-r,z};};
    for(int i=0;i<4;i++){
        auto a=[&](float r,float z){return sq(i,r,z);};
        auto b=[&](float r,float z){return sq(i+1,r,z);};
        V n={(i==0?-1.f:i==2?1.f:0.f),(i==1?1.f:i==3?-1.f:0.f),0};
        float f=near?.016f:0.f;
        face(a(edge,front+f),b(edge,front+f),b(edge,back-f),a(edge,back-f),n,1,.92f);
        if(near){
            face(a(edge-f,front),b(edge-f,front),b(edge,front+f),a(edge,front+f),{n.x,n.y,-1});
            face(a(edge-f,back),b(edge-f,back),b(edge,back-f),a(edge,back-f),{n.x,n.y,1});
        }
        face(a(edge-f,back),b(edge-f,back),b(lip,back),a(lip,back),{0,0,1});
        face(a(lip,back),b(lip,back),b(lip,-.46f),a(lip,-.46f),{-n.x,-n.y,0},.8f,.24f);
    }
    float r=near?edge-.016f:edge;
    face(sq(0,r,front),sq(1,r,front),sq(2,r,front),sq(3,r,front),{0,0,-1});
    face(sq(0,lip,-.46f),sq(1,lip,-.46f),sq(2,lip,-.46f),sq(3,lip,-.46f),{0,0,1},.28f,.28f);
    int sides=near?36:12;
    for(int i=0;i<sides;i++){
        float a=6.28318531f*i/sides,b=6.28318531f*(i+1)/sides;
        auto band=[&](float r0,float z0,float r1,float z1,float nz0,float nz1,float ao){
            auto vertex=[&](float t,float radius,float z,float slope,float occ){
                float k=std::sqrt(1.f-slope*slope);
                point({radius*cosf(t),radius*sinf(t),z},{k*cosf(t),k*sinf(t),slope},occ);
            };
            vertex(a,r0,z0,nz0,ao);vertex(b,r0,z0,nz0,ao);
            vertex(b,r1,z1,nz1,1);vertex(a,r1,z1,nz1,1);join();
        };
        band(.305f,front,.305f,-.76f,0,0,.80f);
        band(.305f,-.76f,.287f,-.78f,0,-1,1);
        band(.287f,-.78f,0,-.78f,-1,-1,1);
    }
}
// Measured in 320 x 240 source coordinates. Each landmark is the actual
// instant of passage, with local velocities and apparent size at that instant.
struct Sweep {char paint;float t,x,y,side,dx,dy,depth,ax,ay,roll;};
static constexpr Sweep foreground[]={
 {'Y',.4f,54,1,9,30,32,.06f,2,1,.4f},
 {'B',.7f,25,3,9,42,73,.15f,.8f,1,.1f},
 {'W',.8f,154,27,12,85,345,.30f,1,.6f,-.4f},
 {'B',1.2f,56,114,43,146,993,.6f,1.7f,.6f,.35f},
 {'R',1.2f,246,95,39,-23,707,.45f,.15f,1.4f,.22f},
 {'R',1.6f,167,43,41,-17,654,.72f,2.4f,.2f,-.45f},
 {'R',1.62f,254,33,35,56,580,.5f,2.8f,.1f,.82f},
 {'Y',1.8f,99,57,34,59,621,.46f,.68f,1.3f,.64f},
 {'Y',2,128,137,31,102,830,.68f,2.3f,-.1f,.31f},
 {'R',2.4f,23,145,31,118,650,.42f,.58f,.71f,-.07f},
 {'R',2.6f,84,125,239,-170,3520,1,.29f,.4f,-.27f},
 {'R',3.2f,90,143,69,16,1175,2.7f,.47f,.26f,.49f},
 {'R',3.4f,115,142,175,-194,3220,.51f,1.9f,-.47f,.18f},
 {'R',4.4f,188,133,58,-93,941,1.1f,.56f,.2f,-.65f},
 {'R',5.7f,181,63,59,-181,1460,5.1f,.7f,1,.13f},
 {'R',6,158,132,112,-6,1540,4.8f,2.53f,.32f,.70f},
 {'W',6.8f,32,224,92,622,-1250,3.1f,.9f,.03f,.38f},
 {'B',7.20f,301,278,154,-1490,1630,2.6f,1.31f,.2f,.51f},
 {'W',7.5f,163,93,145,716,-1400,3.9f,.1f,1.04f,-.77f},
 {'B',7.6f,70,278,169,1030,570,4.6f,.4f,.8f,-.57f},
 {'W',7.6f,141,57,60,125,41,6.1f,.54f,-.7f,.47f}
};
} // namespace Signal

void Direct3DRMSDL3GPURenderer::InitSignal(){
    if(!(SDL_GetGPUShaderFormats(m_device)&SDL_GPU_SHADERFORMAT_DXIL))return;
    signalPipeline=InitializeGraphicsPipeline(m_device,DDWindow,true,false,m_samples,false,true);
    if(!signalPipeline){SDL_Log("Signal pipeline unavailable: %s",SDL_GetError());return;}
    ScopedSurface plate{SDL_CreateSurface(1024,1024,SDL_PIXELFORMAT_RGBA32)};
    if(!plate.ptr)return;
    if (!FillBrandPlate(static_cast<Uint8*>(plate.ptr->pixels),plate.ptr->pitch,plate.ptr->w)) {
        SDL_Log("Could not sample the local intro plate");
        return;
    }
    brandPlate=CreateTextureFromSurface(plate.ptr);
    for(int i=0;i<2;i++){
        Signal::moldBrick(mold[i],i!=0);
        moldCache[i]=UploadMesh(mold[i]);
        if(!moldCache[i].vertexBuffer||!moldCache[i].indexBuffer)return;
    }
    SDL_SetBooleanProperty(SDL_GetGlobalProperties(),"brand.ready",brandPlate!=nullptr);
}

void Direct3DRMSDL3GPURenderer::RenderSignal(float t){
    using namespace Signal;
    const float aspect=float(m_width)/m_height;
    auto props=SDL_GetGlobalProperties();
    Display uniforms{};
    const Uint64 tick=SDL_GetTicks();
    const float dt=guideTick?SDL_min(60.f,float(tick-guideTick))*.001f:0.f;
    guideTick=tick;
    if(t<0){
        if(!SDL_GetNumberProperty(props,"objective.stage",0)||SDL_GetBooleanProperty(props,"isle.fixed",false)||
           SDL_GetFloatProperty(props,"rebrick.time",-1.f)>=0||SDL_GetBooleanProperty(props,"room.transition",false)){
            guideAlpha=0;
            return;
        }
        bool active=SDL_GetBooleanProperty(props,"objective.held",false);
        guideAlpha=SDL_clamp(guideAlpha+dt*(active?5.5f:-4.45f),0.f,1.f);
        if(!guideAlpha || guideLens[0]<=0 || guideLens[1]<=0)return;
        auto& c=m_fragmentShadingData.camera;
        const float dx=SDL_GetFloatProperty(props,"objective.x",0)-c[3][0],
                    dy=SDL_GetFloatProperty(props,"objective.y",0)-c[3][1],
                    dz=SDL_GetFloatProperty(props,"objective.z",0)-c[3][2];
        auto axis=[&](int j){return dx*c[j][0]+dy*c[j][1]+dz*c[j][2];};
        uniforms.settings={aspect,float(tick%3600000)*.001f,2.f,ramp(0,1,guideAlpha)};
        uniforms.target={axis(0),axis(1),axis(2),0};
        uniforms.up={c[0][1],c[1][1],c[2][1],0};
        uniforms.fov={guideLens[0],guideLens[1],0,0};
    }
    else {
        guideAlpha=0;
        if(t<.26f||!brandPlate)return;
        uniforms.settings={aspect,t,0,1};
    }
    SDL_BindGPUGraphicsPipeline(m_renderPass,signalPipeline);
    auto bind=[&](const SDL3MeshCache& mesh){
        SDL_GPUBufferBinding v{mesh.vertexBuffer},i{mesh.indexBuffer};
        SDL_BindGPUVertexBuffers(m_renderPass,0,&v,1);
        SDL_BindGPUIndexBuffer(m_renderPass,&i,SDL_GPU_INDEXELEMENTSIZE_16BIT);
    };
    SDL_GPUTextureSamplerBinding tex{brandPlate?brandPlate:m_dummyTexture,m_uiSampler};
    SDL_BindGPUFragmentSamplers(m_renderPass,0,&tex,1);
    auto push=[&](){SDL_PushGPUFragmentUniformData(m_cmdbuf,0,&uniforms,sizeof(uniforms));};
    if(t>=0 && t<10.35f){
        push();
        // Perspective projection in the original's vertical film gate. Keeping
        // the gate height extends motion at both sides without stretching.
        constexpr float focal=230;
        Batch batches[2]{};
        int count[2]{};
        auto flush=[&](int lod){
            int n=count[lod];
            if(!n)return;
            bind(moldCache[lod]);
            batches[lod].lens={focal/120/aspect,focal/120,0,0};
            SDL_PushGPUVertexUniformData(m_cmdbuf,0,&batches[lod],Uint32(sizeof(Four)+n*sizeof(Pose)));
            SDL_DrawGPUIndexedPrimitives(m_renderPass,Uint32(moldCache[lod].indexCount),n,0,0,0);
            count[lod]=0;
        };
        auto put=[&](char paint,float x,float y,float side,float ax,float ay,float az,float value=1.f){
            if(fabsf(x-160)>120*aspect+side*2 || fabsf(y-120)>120+2*side || side<.4f || value<=0)return;
            int lod=side>=19;
            auto& p=batches[lod].instance[count[lod]++];
            p.center={(x-160)/side,(120-y)/side,focal/side,1};
            float a=cosf(ax),b=sinf(ax),c=cosf(ay),d=sinf(ay),e=cosf(az),f=sinf(az);
            p.u={c*e,c*f,-d,0};
            p.v={b*d*e-a*f,b*d*f+a*e,b*c,0};
            if(paint=='R')p.color={.96f,.037f,.046f,value};
            if(paint=='Y')p.color={1.f,.886f,.018f,value};
            if(paint=='B')p.color={.089f,.085f,.094f,value};
            if(paint=='W')p.color={1.f,.992f,.96f,value};
            if(count[lod]==128)flush(lod);
        };
        // Close and intermediate cascades travel right out of frame. A thin
        // additional flank on wide displays continues the same shower.
        if(t<8.65f)for(int i=0;i<6300;i++){
            unsigned s=(i+10000)*13;
            float seed=rnd(s+1);
            float entry=1.01f+5.15f*powf(seed,.49f);
            float dt=t-entry;
            if(dt<0 || dt>2.35f)continue;
            float depth=rnd(s+2), roll=rnd(s+3), side=(4+20*depth*depth)*(1-.64f*ramp(3,6.4f,t));
            float speed=141+310*depth+135*rnd(s+5);
            float y=-40+dt*(speed+40*dt);
            if(y>300)continue;
            float x=160+(rnd(s+4)-.5f)*794+dt*(100*rnd(s+6)-50);
            char color=roll<.1f?'Y':roll<.23f?'B':roll<.35f+.57f*(1-ramp(2,3.4f,entry))?'W':'R';
            put(color,x,y,side,rnd(s+7)*6.28f+dt*(6*rnd(s+10)-3),rnd(s+8)*6.28f-dt*2,6.28f*rnd(s+9)+dt*3);
        }
        if(t>2.6f){
            // The letter core arrests first. Rows on the outer rim still fall
            // and roll while the center reads, then settle on the common plane.
            float pitch=2.72f+.47f*(1-ramp(8.02f,9.38f,t))+.61f*(1-ramp(6.8f,8.6f,t))+
                        4.2f*(1-ramp(5.46f,7.17f,t))+6.8f*(1-ramp(3.3f,5.95f,t));
            float scatter=1-ramp(5.35f,7.94f,t);
            for(int j=0;j<60;j++)for(int i=0;i<60;i++){
                unsigned s=11*(60*j+i+1);
                float cx=i-29.5f,cy=j-29.5f;
                char col=brickPrint[j][i];
                float edge=std::max(fabsf(cx),fabsf(cy))/29.5f;
                float arrival=3.0f+1.28f*rnd(s+8)+.85f*(29.5f-cy)/59.f;
                if(t<arrival)continue;
                float lock=7.58f+.52f*edge+1.06f*rnd(s+3)+(col=='R'?.24f:0);
                float loose=1-ramp(lock-.64f,lock,t);
                float spin=loose*(1.32f+scatter*2.2f);
                float z=(rnd(s+2)-.5f)*(1.07f*scatter+.21f*loose);
                float side=pitch/(1+z);
                float flow=1-ramp(arrival,arrival+1.96f,t);
                float drift=(.25f*loose+7.2f*scatter);
                float x=160+(cx+(rnd(s)-.5f)*drift)*side;
                float y=120+(cy+(rnd(s+1)-.5f)*drift)*side-flow*920;
                float free=loose*(1-ramp(6.2f,8.52f,t));
                x+=(rnd(s+9)-.5f)*25*free;
                y-=scatter*66+(rnd(s+10)-.5f)*30*free;
                float angle=t-7.48f;
                put(col,x,y,side,spin*(rnd(s+4)-.5f)*(2+angle),
                    spin*((rnd(s+5)-.5f)*2+angle*.89f),spin*((rnd(s+6)-.5f)*2.3f-angle*.77f));
            }
        }
        for(auto& f:foreground){
            float dt=t-f.t, w=1+dt*f.depth;
            if(fabsf(dt)>.63f||w<.47f)continue;
            float weight=(1-ramp(.34f,.61f,fabsf(dt)));
            put(f.paint,f.x+f.dx*dt/w,f.y+f.dy*dt/w,f.side/w,f.ax+dt*2.31f,f.ay-dt*3.7f,f.roll+dt*1.4f,weight);
        }
        flush(0);flush(1);
        if(t<9.52f)return;
    }
    if(t>=0){
        uniforms.settings={aspect,t,1,ramp(9.52f,10.35f,t)};
        uniforms.target.x=SDL_clamp((14.16f-t)/.72f,0.f,1.f);
    }
    push();
    bind(m_uiMeshCache);
    Four plateLens{1,1,1,0};
    SDL_PushGPUVertexUniformData(m_cmdbuf,0,&plateLens,sizeof(plateLens));
    SDL_DrawGPUIndexedPrimitives(m_renderPass,6,1,0,0,0);
}
