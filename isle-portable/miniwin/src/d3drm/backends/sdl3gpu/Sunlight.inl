// One depth map, snapped to physical texels in world space. Positive Z points at the sun.
static int islandFinish(const Appearance& a)
{
    if(a.finish)return a.finish;
    const char* t=a.paint;const char* o=a.label;
    auto has=[&](const char* s){return SDL_strstr(t,s)!=nullptr;};
    auto is=[&](const char* s){return SDL_strcmp(o,s)==0;};
    if(has("water"))return 1;
    if(is("pizza")&&(has("wn")||has("wnd")||has("glas")||(!*t&&a.color.b>115&&a.color.r<91)))return 20;
    if((is("post")||is("jailhaus")||is("store")||is("gas")||SDL_strstr(o,"haus"))&&(has("wn")||has("wnd")||has("glas")||(!*t&&a.color.b>129&&a.color.r<65)))return 20;
    if(has("sandred"))return 2;
    if(has("grass"))return 3;
    if(has("rock07"))return 27;
    if(has("rock08"))return 28;
    // WORLD.WDB has nine high-detail course models. Match the bypass and
    // the way back out explicitly. Only ROCKRD* is road in the mine models.
    // The other groups are printed checkpoints, banks, girders and curbs.
    if((is("rc-entr")||is("rc-exit")||is("rc-midl")) && !*t)return 30;
    if(has("rockrd"))return is("dome")?65:29;
    const bool mine=is("bg-tun01")||is("bg-tun02");
    if(mine||is("tunnel01")||is("tunnel02")||is("tunnel03")||is("dome")){
        if(has("cheker"))return 64;
        if(!*t){
            const bool dirt=a.color.r==74 && a.color.g==35 && a.color.b==26;
            const bool stone=a.color.r==64 && a.color.g==64 && a.color.b==64;
            if(dirt || (mine && stone))return 62;
            return is("dome")?63:61;
        }
    }
    if(!*t && (is("rcpost") || (is("racebrdg") && a.color.a==255)))return 13;
    if(has("cave_24")||has("caverok")||has("caveroc")||has("mitesx")||has("rock.gif"))return 4;
    if(has("rockx"))return 4;
    if(has("pebbles"))return 5;
    if(has("road")||has("curve")||has("tightcrv")){
        // Matched by texture so every instance, including rotated plates,
        // gets the same road print. Keep the fallback for unknown artwork.
        static const char* const roadPrints[]={
            "roadstr8.gif","road1way.gif","road3way.gif","road3wa2.gif",
            "road3wa3.gif","road4way.gif","gasroad.gif","pizcurve.gif",
            "nwcurve.gif","w_curve.gif","se_curve.gif","tightcrv.gif"
        };
        for(int j=0;j<12;++j)if(SDL_strcmp(t,roadPrints[j])==0)return 43+j;
        return 6;
    }
    if(has("roofpiz"))return 7;
    if(has("wnbars")||has("shldwn")||((is("medical")||is("infocen")||is("bank")||is("ps-main")) && !*t && a.color.b>170 && a.color.r<90))return 20;
    if(is("pizza") && !*t && a.color.r>220 && a.color.g>215)return 8;
    if(is("pizza") && !*t && a.color.r>155 && a.color.g<60)return 9;
    if(is("isle_hi")||is("isle_lo")) {
        if(a.color.r==148 && a.color.g==107)return 10;
        if(!*t && a.color.r==99)return 11;
    }
    if(is("body")||is("head")||SDL_strstr(o,"arm-")||SDL_strstr(o,"leg-")||SDL_strstr(o,"claw-"))return 12;
    if(!*t && (is("gas")||is("bank")||is("post")||is("ps-main")||is("store")||is("medical")||is("jailhaus")
        ||is("racef")||is("racej")||is("racestnd")||is("infocen")||SDL_strstr(o,"haus")))return 13;
    if(SDL_strstr(o,"plant"))return 14;
    if(has("pizza01")||has("jfrnt")||has("cheker")||has("octan")||has("medic01"))return 15;
    return 0;
}
#include "Solar.inl"
// Three 1024 px projectors share the 2048 px exterior shadow texture below
// ground. 0 is the headlamp, 1 and 2 look out from the nearest open fires.
static void RaceProjectors(FragmentShadingData& f)
{
    auto& c=f.camera;
    SDL_memset(f.sources,0,sizeof(f.sources));
    for(int j=0;j<3;++j){
        if(j>0 && f.flames[j-1][3]<=0.f)continue;
        float eye[3],z[3];
        for(int k=0;k<3;++k){
            float target=c[3][k]+c[2][k]*6.f;
            eye[k]=j?f.flames[j-1][k]:c[3][k]+c[2][k]*.58f-c[1][k]*.29f;
            z[k]=j?target-eye[k]:c[2][k]-.107f*c[1][k];
        }
        if(j)z[1]=SDL_clamp(z[1]-1.f,-6.f,-1.f);
        float h=SDL_sqrtf(z[0]*z[0]+z[2]*z[2]);
        if(h<.001f){z[0]=.001f;h=.001f;}
        float x[3]={z[2]/h,0,-z[0]/h};
        float len=SDL_sqrtf(h*h+z[1]*z[1]);
        for(float& t:z)t/=len;
        float y[3]={z[1]*x[2],z[2]*x[0]-z[0]*x[2],-z[1]*x[0]};
        float focus=j?.34f:1.03f;
        auto& m=f.sources[j];
        float rear=j?16.f:38.f,nearZ=j?.24f:.10f;
        m[3][2]=rear*nearZ/(rear-nearZ);
        for(int k=0;k<3;++k){
            m[k][0]=focus*x[k];m[k][1]=focus*y[k];m[k][3]=z[k];
            m[k][2]=-nearZ*z[k]/(rear-nearZ);
            for(int v=0;v<4;v++)m[3][v]-=eye[k]*m[k][v];
        }
    }
}
bool Direct3DRMSDL3GPURenderer::BeginSun(const D3DRMMATRIX4D& cam)
{
    auto& f=m_fragmentShadingData;
    memcpy(f.camera,cam,sizeof(f.camera));
    guideLens[0]=m_projection[0][0];
    guideLens[1]=m_projection[1][1];
    // The viewport finalizes the camera after Clear. Sample the opening clock
    // here so waves, actors and their shadows share the pose on a cut.
    const float shotTime=SDL_GetFloatProperty(SDL_GetGlobalProperties(),"rebrick.time",-1.f);
    if(shotTime>=0.f)f.params[1]=shotTime;
    Solar(cam);
    f.params[2]=f.params[3]=0;
    town.active=false;
    drawIsland=false;
    onCourse=SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"isle.race",false);
    if(onCourse){
        if(!loadedScenery)LoadScenery();
        CastleLights();
    }else SDL_memset(f.flames,0,sizeof(f.flames));
    for(auto& busy:crossingBusy)busy=false;
    ObserveTraffic(cam[3][0],cam[3][2]);
    outside=m_renderPass && m_cmdbuf && (!SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"isle.fixed",false) ||
        SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"room.windows",false))
        && f.sky[2]>f.sky[0]+.12f && f.sky[1]>f.sky[0]+.04f;
    SDL_memset(f.crypt,0,sizeof(f.crypt));
    const float dusk=onCourse && shotTime<0 ? SDL_clamp((-cam[3][0]-43.f)/23.f,0.f,1.f):0.f;
    f.crypt[0]=dusk*dusk*(3.f-2.f*dusk);
    f.crypt[3]=SDL_GetNumberProperty(SDL_GetGlobalProperties(),"view.cockpit",0)<0?0.f:1.f;
    bool underground=dusk>.06f && m_cmdbuf && m_renderPass;
    if(underground)outside=false;
    if((!outside&&!underground) || !sunPipeline || !sunMap || !sunSampler)return false;
    if(underground){
        f.crypt[1]=1.f;
        RaceProjectors(f);
    }else{
    f.params[2]=f.params[3]=1;
    f.lens[2]=m_projection[0][0]; f.lens[3]=m_projection[1][1];
    // The opening can bank or cut between samples. Draw its sky with
    // this frame's view and focal length, including on the first frame.
    if ((SDL_GetGPUShaderFormats(m_device) & SDL_GPU_SHADERFORMAT_DXIL)) {
        const auto& v=m_viewportTransform;
        if (v.scale>0.f) {
            int x=int(std::ceil(v.offsetX/v.scale))+1,y=int(std::ceil(v.offsetY/v.scale))+1;
            Draw2DImage(NO_TEXTURE_ID,{0,0,640,480},{-x,-y,640+2*x,480+2*y},{0,0,0,-1.f});
        }
    }
    const float* L=f.sunlight;
    const float len=SDL_sqrtf(L[0]*L[0]+L[2]*L[2]);
    const float U[3]={-L[2]/len,0,L[0]/len};
    const float V[3]={-U[2]*L[1],U[2]*L[0]-U[0]*L[2],U[0]*L[1]};
    const float* axes[3]={U,V,L};
    memset(f.sun,0,sizeof(f.sun));f.sun[3][3]=1;
    for(int j=0;j<3;j++){
        float d=0;
        for(int k=0;k<3;k++){
            float v=axes[j][k]/(j==2?150.f:27.f);
            f.sun[k][j]=v;
            d+=(cam[3][k]+cam[2][k]*10.0f)*v;
        }
        f.sun[3][j]=(j==2?.5f-d:-std::round(d*1024.f)/1024.f);
    }
    }
    SDL_EndGPURenderPass(m_renderPass);
    SDL_GPUDepthStencilTargetInfo dep{};
    dep.texture=sunMap;
    dep.clear_depth=0;
    dep.load_op=SDL_GPU_LOADOP_CLEAR;dep.store_op=SDL_GPU_STOREOP_STORE;
    m_renderPass=SDL_BeginGPURenderPass(m_cmdbuf,nullptr,0,&dep);
    SDL_BindGPUGraphicsPipeline(m_renderPass,sunPipeline);
    memcpy(m_uniforms.projection,f.sun,sizeof(f.sun));
    inSun=true;
    return true;
}
void Direct3DRMSDL3GPURenderer::EndSun()
{
    SDL_EndGPURenderPass(m_renderPass);
    inSun=false;
    SDL_GPUColorTargetInfo color{};
    color.texture=m_msColor?m_msColor:m_transferTexture;
    color.load_op=SDL_GPU_LOADOP_LOAD;
    color.store_op=SDL_GPU_STOREOP_STORE;
    if(m_msColor){
        color.resolve_texture=m_transferTexture;
        color.store_op=SDL_GPU_STOREOP_RESOLVE_AND_STORE;
    }
    SDL_GPUDepthStencilTargetInfo dep{};
    dep.texture=m_depthTexture;dep.load_op=SDL_GPU_LOADOP_LOAD;dep.store_op=SDL_GPU_STOREOP_STORE;
    m_renderPass=SDL_BeginGPURenderPass(m_cmdbuf,&color,1,&dep);
}
void Direct3DRMSDL3GPURenderer::LoadScenery()
{
    loadedScenery=true;
    std::string path=std::string(SDL_GetBasePath())+"Island.bin";
    size_t size=0;
    auto* raw=(Uint8*)SDL_LoadFile(path.c_str(),&size);
    if(!raw){SDL_Log("No scenery pack");return;}
    size_t pos=0;
    auto read=[&](void* p,size_t n){ if(n>size-pos)return false; memcpy(p,raw+pos,n);pos+=n;return true; };
    unsigned n=0,magic=0;
    if(!read(&magic,4)||magic!=0x49534c45||!read(&n,4)||n>4096||size-pos<1024*1024*4){SDL_free(raw);return;}
    auto* map=SDL_CreateSurfaceFrom(1024,1024,SDL_PIXELFORMAT_RGBA32,raw+pos,4096);
    if(map){coastMap=CreateTextureFromSurface(map,true);SDL_DestroySurface(map);}
    pos+=1024*1024*4;
    detail.reserve(n);
    unsigned tri=0;
    for(unsigned i=0;i<n;i++){
        struct Header { unsigned count,mat; SDL_Color col; float cx,cz,rad; } h;
        if(!read(&h,sizeof(h))||!h.count||h.count>65000||h.count%3||size-pos<h.count*sizeof(D3DRMVERTEX))break;
        detail.emplace_back();
        auto& obj=detail.back();
        obj.mesh.vertices.resize(h.count);
        obj.mesh.indices.resize(h.count);
        read(obj.mesh.vertices.data(),h.count*sizeof(D3DRMVERTEX));
        for(unsigned k=0;k<h.count;k++)obj.mesh.indices[k]=k;
        auto buf=UploadMesh(obj.mesh);
        if(!buf.vertexBuffer||!buf.indexBuffer){detail.pop_back();break;}
        obj.slot=(unsigned)m_meshs.size();m_meshs.push_back(buf);
        obj.app.color=h.col;
        obj.app.textureId=NO_TEXTURE_ID;
        obj.app.finish=h.mat;
        obj.x=h.cx;obj.z=h.cz;obj.r=h.rad;
        tri+=h.count/3;
    }
    SDL_free(raw);
    SDL_Log("Island scenery: %d of %u groups, %u triangles, coast %s",int(detail.size()),n,tri,coastMap?"ready":"unavailable");
    LoadCast();
}
#include "IslandCast.inl"
#include "Spray.inl"
#include "Pilot.inl"
#include "Fortress.inl"
void Direct3DRMSDL3GPURenderer::DrawScenery(const D3DRMMATRIX4D& view)
{
    bool intro=SDL_GetFloatProperty(SDL_GetGlobalProperties(),"rebrick.time",-1.f)>=0.f;
    if(onCourse&&(!inSun||m_fragmentShadingData.crypt[1]>0)&&m_renderPass&&m_cmdbuf&&!intro)DrawFortress(view);
    const bool lookout=SDL_GetNumberProperty(SDL_GetGlobalProperties(),"room.lookout",0)!=0;
    const bool panorama=IslandPanorama(intro);
    // A directed shore shot may show only water. Do not key all scenery
    // and the traffic clock to whether a native land tile was submitted.
    const bool islandShot=panorama && !onCourse && !SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"isle.fixed",false);
    if(!outside||(!drawIsland&&!intro&&!lookout&&!islandShot))return;
    if(!loadedScenery)LoadScenery();

    static const D3DRMMATRIX4D id={{1,0,0,0},{0,1,0,0},{0,0,1,0},{0,0,0,1}};
    static const Matrix3x3 norm={{1,0,0},{0,1,0},{0,0,1}};
    auto& cam=m_fragmentShadingData.camera;
    for(auto& obj:detail){
        if(!panorama){
            float dx=obj.x-cam[3][0],dz=obj.z-cam[3][2];
            float range=(inSun?49.f:onCourse?325.f:97.f)+obj.r;
            if(dx*dx+dz*dz>range*range)continue;
        }
        if(obj.app.finish!=22)SubmitDraw(obj.slot,view,id,view,norm,obj.app);
    }
    DrawCast(view,intro);
    if(!inSun){
        EnableTransparency();
        for(auto& obj:detail)if(obj.app.finish==22)SubmitDraw(obj.slot,view,id,view,norm,obj.app);
        SDL_BindGPUGraphicsPipeline(m_renderPass,m_opaquePipeline);
    }
}

