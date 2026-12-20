static void D3DRMMatrixMultiply(D3DRMMATRIX4D out, const D3DRMMATRIX4D a, const D3DRMMATRIX4D b)
{
	for (int i = 0; i < 4; ++i) {
		for (int j = 0; j < 4; ++j) {
			out[i][j] = 0.0f;
			for (int k = 0; k < 4; ++k) {
				out[i][j] += a[i][k] * b[k][j];
			}
		}
	}
}
static void D3DRMMatrixInvertForNormal(Matrix3x3 out, const D3DRMMATRIX4D m)
{
	float a = m[0][0], b = m[0][1], c = m[0][2];
	float d = m[1][0], e = m[1][1], f = m[1][2];
	float g = m[2][0], h = m[2][1], i = m[2][2];

	float det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g);

	if (fabs(det) < 1e-6f) {
		memset(out, 0, sizeof(Matrix3x3));
		return;
	}

	float invDet = 1.0f / det;

	out[0][0] = (e * i - f * h) * invDet;
	out[1][0] = (c * h - b * i) * invDet;
	out[2][0] = (b * f - c * e) * invDet;

	out[0][1] = (f * g - d * i) * invDet;
	out[1][1] = (a * i - c * g) * invDet;
	out[2][1] = (c * d - a * f) * invDet;

	out[0][2] = (d * h - e * g) * invDet;
	out[1][2] = (b * g - a * h) * invDet;
	out[2][2] = (a * e - b * d) * invDet;
}
// Joint tracks sampled from the game's own character manager and animation trees.
// Geometry is shared across clips. Animated poses feed both the sun and color passes.
void Direct3DRMSDL3GPURenderer::LoadCast()
{
    size_t size=0;
    Uint8* bytes=(Uint8*)SDL_LoadFile((std::string(SDL_GetBasePath())+"Cast.bin").c_str(),&size);
    if(!bytes)return;
    size_t pos=0;
    auto read=[&](void* dest,size_t n){
        if(n>size-pos)return false;
        memcpy(dest,bytes+pos,n);pos+=n;return true;
    };
    auto load=[&]()->bool{
        unsigned id,nt,np,na;
        if(!read(&id,4)||id!=0x41435452||!read(&nt,4)||!read(&np,4)||!read(&na,4)
           ||nt>2048||np>16000||na>12000)return false;
        for(unsigned i=0;i<nt;++i){
            unsigned w,h;
            if(!read(&w,4)||!read(&h,4)||!w||!h||w>2048||h>2048||size-pos<w*h*4)return false;
            auto* s=SDL_CreateSurfaceFrom(w,h,SDL_PIXELFORMAT_RGBA32,bytes+pos,w*4);
            if(!s)return false;
            auto* gpu=CreateTextureFromSurface(s,true);
            SDL_DestroySurface(s);
            if(!gpu)return false;
            castTextures.push_back((unsigned)m_textures.size());
            m_textures.push_back({nullptr,0,gpu});
            pos+=w*h*4;
        }
        parts.reserve(np);
        for(unsigned i=0;i<np;i++){
            unsigned v,n,tex;
            if(!read(&v,4)||!read(&n,4)||!read(&tex,4)||v>65535||!v||n>1500000||n%3||tex>nt)return false;
            auto& obj=parts.emplace_back();
            obj.slot=~0u;
            auto& a=obj.app;
            char label[32]={},paint[48]={};
            if(!read(&a.color,4)||!read(label,32)||!read(paint,48))return false;
            label[31]=paint[47]=0;
            SDL_strlcpy(a.label,label,sizeof(a.label));
            SDL_strlcpy(a.paint,paint,sizeof(a.paint));
            // Translucent canopies and printed sail windows share one glass
            // material, drawn only once the opaque pieces are in the depth buffer.
            if(label[0]=='~' && a.color.r==0x74 && a.color.g==0xd9 && a.color.b==0xff) a.finish=42;
            // The intro divides these three buildings into moving sections.
            // Preserve the source palette's pane and frame on every section.
            unsigned fitout=BuildingFitout(label);
            if(!SDL_strncmp(label,"~drop",5)){
                const char* key=label+5;
                if(!SDL_strncmp(key,"post",4))fitout=190;
                else if(!SDL_strncmp(key,"store",5))fitout=191;
                else if(!SDL_strncmp(key,"haus1",5))fitout=192;
            }
            SetBuildingGlazing(a,fitout,v,n);
            if(!SDL_strcmp(paint,"windowFitting"))a.finish=80;
            if(!SDL_strcmp(paint,"windowLight"))a.finish=19;
            if(!SDL_strcmp(label,"~ovenSteam"))a.finish=55;
            if(!SDL_strcmp(paint,"dialGlow"))a.finish=19;
            if(!SDL_strcmp(paint,"pizzaPrint"))a.finish=15;
            if(!SDL_strcmp(paint,"canoeInk"))a.finish=75;
            if(!SDL_strcmp(paint,"moldedTree"))a.finish=76;
            a.textureId=tex?castTextures[tex-1]:NO_TEXTURE_ID;
            if(tex && !SDL_strcmp(paint,"octan01.gif")) octanWide=a.textureId;
            if(tex && !SDL_strcmp(paint,"octsq01.gif")) octanSquare=a.textureId;
            obj.mesh.vertices.resize(v);obj.mesh.indices.resize(n);
            if(!read(obj.mesh.vertices.data(),v*sizeof(D3DRMVERTEX)))return false;
            for(auto& k:obj.mesh.indices){unsigned j;if(!read(&j,4)||j>=v)return false;k=j;}
            auto buf=UploadMesh(obj.mesh);
            if(!buf.vertexBuffer||!buf.indexBuffer)return false;
            obj.slot=(unsigned)m_meshs.size();m_meshs.push_back(buf);
        }
        tracks.reserve(na);
        for(unsigned i=0;i<na;i++){
            auto& a=tracks.emplace_back();
            if(!read(&a.mode,4)||!read(&a.first,4)||!read(&a.count,4)||!read(&a.frames,4)||
               !read(&a.start,4)||!read(&a.end,4)||a.first>=np||a.count>np-a.first||!a.frames||
               a.frames>12000||!(a.end>a.start))return false;
            a.poses.resize(a.frames*12);
            if(!read(a.poses.data(),a.poses.size()*4))return false;
            if(a.mode<2 || a.mode==8 || (a.mode>=220 && a.mode<=292) || (a.mode>=740 && a.mode<750)){
                // Conservative local sphere for every joint and long wall segment.
                float sq=0.f;
                for(unsigned j=a.first;j<a.first+a.count;++j)for(const auto& v:parts[j].mesh.vertices){
                    auto& p=v.position;
                    sq=SDL_max(sq,p.x*p.x+p.y*p.y+p.z*p.z);
                }
                a.reach=SDL_sqrtf(sq);
            }
        }
        return pos==size;
    };
    if (!load()){tracks.clear();SDL_Log("Invalid scene data");}
    // Keep all original presenters when a player still has older packs.
    unsigned roadParts=0;
    for(const auto& a:tracks){
        if(!a.count)continue;
        if(a.mode>=200 && a.mode<=210)roadParts|=1u<<(a.mode-200);
        if(a.mode==179)roadParts|=1u<<11;
        if(a.mode==181)roadParts|=1u<<12;
    }
    roadReady=roadParts==8191u;
    SDL_free(bytes);
    SDL_Log("Island cast: %u parts, %u tracks, %u textures",(unsigned)parts.size(),(unsigned)tracks.size(),(unsigned)castTextures.size());
}

// Keep the native bike's actor, picking volume, visibility and transform.
// All LODs split its frame and wheels across several material groups.
bool Direct3DRMSDL3GPURenderer::DrawBicycle(const D3DRMMATRIX4D& world,const D3DRMMATRIX4D& view)
{
    bool& submitted=bikeSubmitted[inSun?1:0];
    if(submitted)return true;
    for(const auto& a:tracks){
        if(a.mode!=170 && a.mode!=171)continue;
        if(!submitted){
            // Roll only by travelled distance. Skip jumps when the actor is
            // relocated by the game, and share the angle across both passes.
            float dz=0;
            for(int i=0;i<3;i++){
                dz+=(world[3][i]-bikePosition[i])*world[2][i];
                bikePosition[i]=world[3][i];
            }
            if(bikeLocated && SDL_fabsf(dz)<2.f)
                bikeAngle=SDL_fmodf(bikeAngle+dz/.35f,6.2831853f);
            bikeLocated=submitted=true;
        }
        D3DRMMATRIX4D local={},model,mv;
        local[3][3]=1;
        for(int i=0;i<12;i++)local[i/3][i%3]=a.poses[i];
        if(a.mode==171){
            local[1][1]=local[2][2]=SDL_cosf(bikeAngle);
            local[1][2]=SDL_sinf(bikeAngle);
            local[2][1]=-local[1][2];
        }
        D3DRMMatrixMultiply(model,local,world);
        D3DRMMatrixMultiply(mv,model,view);
        Matrix3x3 n;
        D3DRMMatrixInvertForNormal(n,model);
        for(unsigned k=a.first;k<a.first+a.count;k++){
            auto& part=parts[k];
            SubmitDraw(part.slot,mv,model,view,n,part.app);
        }
    }
    return submitted;
}

// Only the parked motobk ROI comes here. Its transform, visibility and click
// volume remain native. The cinematic ~moto has its own animation and pivot.
bool Direct3DRMSDL3GPURenderer::DrawParkedMotorcycle(const D3DRMMATRIX4D& world,const D3DRMMATRIX4D& view)
{
    bool& submitted=parkedMotoSubmitted[inSun?1:0];
    if(submitted)return true;
    const auto props=SDL_GetGlobalProperties();
    if(SDL_GetBooleanProperty(props,"film.classic",false) ||
       SDL_GetFloatProperty(props,"rebrick.time",-1.f)>=0.f)return false;

    // Older packs must fall back to the complete disc bike. Check the frame,
    // fork, both axle poses and all three instrument tracks before drawing.
    const ActorTrack* assembly[7]={};
    for(const auto& a:tracks){
        switch(a.mode){
        case 175: assembly[0]=&a;break;
        case 176: assembly[1]=&a;break;
        case 177: assembly[a.poses[11]<0.f?2:3]=&a;break;
        case 178: assembly[4]=&a;break;
        case 179: assembly[5]=&a;break;
        case 181: assembly[6]=&a;break;
        }
    }
    for(const auto* part:assembly)if(!part)return false;
    submitted=true;
    for(const auto* a:assembly){
        D3DRMMATRIX4D local={},model,mv;
        local[3][3]=1.f;
        for(int i=0;i<12;i++)local[i/3][i%3]=a->poses[i];
        if(a->mode==179){
            // Zero on the speedometer is at the left stop in dial space.
            const float c=SDL_cosf(-1.22f),s=SDL_sinf(-1.22f);
            for(int i=0;i<3;i++){
                const float x=local[0][i],y=local[1][i];
                local[0][i]=c*x+s*y;
                local[1][i]=c*y-s*x;
            }
        }
        if(a->mode==181){
            const float fuel=SDL_GetFloatProperty(props,"moto.fuel",1.f);
            if(fuel<.001f)continue;
            for(int i=0;i<3;i++)local[1][i]*=fuel;
        }
        D3DRMMatrixMultiply(model,local,world);
        D3DRMMatrixMultiply(mv,model,view);
        Matrix3x3 normal;
        D3DRMMatrixInvertForNormal(normal,model);
        for(unsigned k=a->first;k<a->first+a->count;k++){
            const auto& p=parts[k];
            SubmitDraw(p.slot,mv,model,view,normal,p.app);
        }
    }
    return true;
}

void Direct3DRMSDL3GPURenderer::ObserveTraffic(float x,float z)
{
    static const float lanes[][2]={{26,-29},{-7,-48},{5,-24},{26,22}};
    for(int i=0;i<4;i++){
        float dx=x-lanes[i][0],dz=z-lanes[i][1];
        if(i==1)std::swap(dx,dz);
        if(SDL_fabsf(dx)<3.4f&&SDL_fabsf(dz)<10.5f)crossingBusy[i]=true;
    }
}
#include "Traffic.inl"
// Use the same full-island visibility for walking, riding and cinematics.
// Retain the race sector bounds and interior isolation. Side and shadow
// planes still reject off-camera meshes irrespective of their distance.
static bool IslandPanorama(bool intro)
{
    const auto props=SDL_GetGlobalProperties();
    return intro || SDL_GetNumberProperty(props,"room.lookout",0)!=0 ||
        (!SDL_GetBooleanProperty(props,"isle.fixed",true) && !SDL_GetBooleanProperty(props,"isle.race",false)) ||
        SDL_GetBooleanProperty(props,"view.directed",false);
}

// Bound joints *after* sampling their transforms. The length of the
// transformed plane normal gives the exact support of a transformed local
// sphere, including scaled and interpolated parts. An arm at the edge of the
// picture remains visible even if its origin is outside. Test the light's
// footprint independently, since off-camera figures can still cast shadows.
static bool IslandPartMisses(const D3DRMMATRIX4D& pose, const D3DRMMATRIX4D clip,
                             float reach, bool shadow)
{
    if(!shadow && clip[2][3]!=1.f)return false;
    for(int axis=0;axis<2;axis++){
        if(shadow){
            float center=clip[3][axis], extent2=0.f;
            for(int k=0;k<3;k++){
                center+=pose[3][k]*clip[k][axis];
                float p=0.f;
                for(int j=0;j<3;j++)p+=pose[k][j]*clip[j][axis];
                extent2+=p*p;
            }
            if(SDL_fabsf(center)>1.001f+reach*SDL_sqrtf(extent2))return true;
        }else{
            const float q=clip[axis][axis]*(pose[3][axis]<0.f?-1.f:1.f);
            const float excess=pose[3][axis]*q-pose[3][2];
            if(excess<=0.f)continue;
            float extent2=0.f;
            for(int k=0;k<3;k++){
                const float p=pose[k][axis]*q-pose[k][2];
                extent2+=p*p;
            }
            if(excess>.05f+reach*SDL_sqrtf(extent2))return true;
        }
    }
    return false;
}

void Direct3DRMSDL3GPURenderer::DrawCast(const D3DRMMATRIX4D& view,bool intro)
{
    struct ClearPart{ActorPart* part; D3DRMMATRIX4D model; float distance,opacity;};
    std::vector<ClearPart> translucent;
    const auto& cam=m_fragmentShadingData.camera;
    float t=intro?SDL_GetFloatProperty(SDL_GetGlobalProperties(),"rebrick.time",0):m_fragmentShadingData.params[1];
    const bool panorama=IslandPanorama(intro);
    if(inSun&&!intro) {
        float dt=SDL_clamp(t-previousCastTime,0.f,.10f);
        previousCastTime=t;
        if(!SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"isle.race",false))TickTraffic(dt,cam);
        for(int k=0;k<4;k++){
            float half=10.5f+k*.43f;
            float u=SDL_fmodf(crossingTime[k],half)/half;
            if(!crossingBusy[k] || u<.19f || u>.21f)crossingTime[k]+=dt;
            if(crossingTime[k]>=2*half)crossingTime[k]-=2*half;
        }
    }
    for(auto& a:tracks){
        bool street=(a.mode>=220 && a.mode<270)||(a.mode>=280 && a.mode<=292);
        const bool bank=a.mode>=750 && a.mode<755;
        if(a.mode>=100&&!street&&!bank)continue;
        D3DRMMATRIX4D world={},mv;
        world[3][3]=1;
        float at=0;
        const bool fleet=a.mode==8;
        if(bank){
            SDL_memcpy(world[0],a.poses.data(),3*sizeof(float));
            for(int r=1;r<4;++r)SDL_memcpy(world[r],a.poses.data()+3*r,3*sizeof(float));
        }else if(street){
            if(intro||!TrafficModel(a,world))continue;
        }else{
        bool crossing=a.mode>=4&&a.mode<=7;
        if(!intro&&a.mode>1&&!crossing&&!fleet)continue;
        if(intro&&(a.mode==0||crossing))continue;
        if(!crossing&&!fleet&&a.mode>=2&&(t<a.start||t>=a.end))continue;
        at=((crossing?crossingTime[a.mode-4]:t)-a.start)/(a.end-a.start);
        if(a.mode<2||crossing||fleet)at-=SDL_floorf(at);
        at=SDL_clamp(at,0.f,1.f)*(a.frames-1);
        unsigned i=(unsigned)at,j=(i+1<a.frames?i+1:i);
        float u=at-i;
        const float* left=a.poses.data()+12*i;
        const float* right=a.poses.data()+12*j;
        for(int k=0;k<12;k++)world[k/3][k%3]=left[k]+u*(right[k]-left[k]);
        }
        const bool background=a.mode<2 || fleet || street;
        if(background && !panorama){
            float x=cam[3][0]-world[3][0],z=cam[3][2]-world[3][2];
            const bool grove=parts[a.first].app.finish==76;
            const float limit=(grove&&!inSun)?320.f:fleet?(inSun?48.f:148.f):(onCourse&&!inSun?275.f:51.f);
            if(x*x+z*z>limit*limit)continue;
        }
        D3DRMMatrixMultiply(mv,world,view);
        if(panorama && background && IslandPartMisses(inSun?world:mv,
           inSun?m_fragmentShadingData.sun:m_projection,a.reach,inSun))continue;
        // Keep distant silhouettes intact. Cull the entire molded part only
        // when its bounding sphere clears a side plane, never its shadow.
        if(!panorama && !inSun && parts[a.first].app.finish==76 && m_projection[2][3]==1.f){
            const float radius=1.6f*SDL_sqrtf(mv[1][0]*mv[1][0]+mv[1][1]*mv[1][1]+mv[1][2]*mv[1][2]);
            const float depth=mv[3][2]+1.28f*mv[1][2];
            auto missed=[&](int i){
                const float scale=m_projection[i][i];
                return SDL_fabsf((mv[3][i]+1.28f*mv[1][i])*scale)>depth+radius*SDL_sqrtf(1+scale*scale);
            };
            if(missed(0)||missed(1))continue;
        }
        Matrix3x3 normal;
        D3DRMMatrixInvertForNormal(normal,world);
        for(unsigned k=a.first;k<a.first+a.count;k++){
            auto& p=parts[k];
            if(p.app.finish==42||p.app.finish==55){
                if(!inSun){
                    float alpha=1.f;
                    if(p.app.finish==55){
                        const float life=at/(a.frames-1);
                        float f=SDL_clamp((life-.54f)/.42f,0.f,1.f);
                        alpha=.93f*(1.f-f*f*(3-2*f));
                        if(alpha<.018f)continue;
                    }
                    auto& layer=translucent.emplace_back();
                    layer.part=&p;layer.distance=mv[3][2];layer.opacity=alpha;
                    SDL_memcpy(layer.model,world,sizeof(world));
                }
                continue;
            }
            if(street && ((a.mode<270 && a.mode%10>=2)||a.mode>280)){
                auto glow=p.app;
                glow.finish=19;
                SubmitDraw(p.slot,mv,world,view,normal,glow);
            }else SubmitDraw(p.slot,mv,world,view,normal,p.app);
        }
    }
    if(!intro)DrawWakes(view,t);
    if(!translucent.empty()){
        std::sort(translucent.begin(),translucent.end(),[](const ClearPart& a,const ClearPart& b){return a.distance>b.distance;});
        EnableTransparency();
        for(const auto& layer:translucent){
            D3DRMMATRIX4D mv;
            Matrix3x3 normal;
            D3DRMMatrixInvertForNormal(normal,layer.model);
            D3DRMMatrixMultiply(mv,layer.model,view);
            auto app=layer.part->app;
            app.color.a=Uint8(255.f*layer.opacity+.5f);
            SubmitDraw(layer.part->slot,mv,layer.model,view,normal,app);
        }
        SDL_BindGPUGraphicsPipeline(m_renderPass,m_opaquePipeline);
    }
}
