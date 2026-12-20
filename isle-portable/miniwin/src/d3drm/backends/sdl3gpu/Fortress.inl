// The portal, side rooms and return leg share one world space. Sample before
// submitting the original track so its road receives the very same light.
template<class Track>
static void RacePose(const Track& a,float t,D3DRMMATRIX4D& world)
{
    const float phase=(t-a.start)/(a.end-a.start);
    const float p=(phase-SDL_floorf(phase))*(a.frames-1);
    const unsigned i=(unsigned)p, j=SDL_min(i+1,a.frames-1);
    for(unsigned k=0;k<12;++k){
        float x=a.poses[12*i+k];
        world[k/3][k%3]=x+(a.poses[12*j+k]-x)*(p-i);
    }
    world[3][3]=1;
}

void Direct3DRMSDL3GPURenderer::CastleLights()
{
    auto& f=m_fragmentShadingData;
    f.skyTime[3]=1;
    SDL_memset(f.flames,0,sizeof(f.flames));
    SDL_memset(f.blockers,0,sizeof(f.blockers));
    SDL_memset(f.spirits,0,sizeof(f.spirits));
    int num=0;
    auto spirit=[&](float x,float y,float z){
        float dx=x-f.camera[3][0],dy=y-f.camera[3][1],dz=z-f.camera[3][2];
        float fade=SDL_clamp((78.f*78.f-dx*dx-dy*dy-dz*dz)/3900.f,0.f,1.f);
        if(fade<=0.f||num>=18)return;
        float* s=f.spirits[num++];
        s[0]=x;s[1]=y;s[2]=z;
        s[3]=fade*(1.42f+.13f*SDL_sinf(2.6f*f.params[1]+z*.47f));
    };
    const auto* live=static_cast<const float*>(SDL_GetPointerProperty(SDL_GetGlobalProperties(),"race.spirits",nullptr));
    if(live)for(int i=0;i<6&&live[i*4+3]>0;i++)spirit(live[i*4],live[i*4+1],live[i*4+2]);
    SDL_memset(f.windows,0,sizeof(f.windows));
    float closest[8]={}, fringe=0.f;
    float scores[2][8]={};
    for(auto& a:tracks){
        if(a.mode==743){
            float* w=&a.poses[9];
            float dx=w[0]-f.camera[3][0],dy=w[1]-f.camera[3][1],dz=w[2]-f.camera[3][2];
            float weight=1.f-(dx*dx+dy*dy+dz*dz)/400.f;
            int j=7;
            if(weight<=closest[j]){fringe=SDL_max(fringe,weight);continue;}
            fringe=SDL_max(fringe,closest[j]);
            while(j>0&&weight>closest[j-1]){
                closest[j]=closest[j-1];
                SDL_memcpy(f.windows[j],f.windows[j-1],16);
                --j;
            }
            closest[j]=weight;
            SDL_memcpy(f.windows[j],w,3*sizeof(float));
            f.windows[j][3]=weight;
            continue;
        }
        if(a.mode==746){
            D3DRMMATRIX4D m={};
            RacePose(a,f.params[1],m);
            spirit(m[3][0],m[3][1]+.8f,m[3][2]);
            continue;
        }
        bool fire=a.mode==741 || a.mode==747;
        if(!fire && a.mode!=740 && a.mode!=745)continue;
        const char* key=parts[a.first].app.label;
        float size=0.f;
        if(!fire){
            if(SDL_strstr(key,"_gate"))size=1.95f;
            else if(SDL_strstr(key,"_keep"))size=1.06f;
            else if(SDL_strstr(key,"Wyrm")||SDL_strstr(key,"Bay"))size=.69f;
            else if(SDL_strstr(key,"Knight")||SDL_strstr(key,"Sentinel")||SDL_strstr(key,"Count")||SDL_strstr(key,"Ribs"))size=.28f;
            else continue;
        }
        D3DRMMATRIX4D m={};
        RacePose(a,f.params[1],m);
        float* pos=m[3];
        float score=0;
        for(int k=0;k<3;++k){
            float d=pos[k]-f.camera[3][k]-f.camera[2][k]*8;
            score+=d*d;
        }
        float weight=SDL_clamp(1.f-score/(38.f*38.f),0.f,1.f);
        if(weight<=0)continue;
        auto& best=scores[fire?0:1];
        auto& table=fire?f.flames:f.blockers;
        int k=7;
        if(weight<=best[k])continue;
        while(k>0&&weight>best[k-1]){
            best[k]=best[k-1];
            SDL_memcpy(table[k],table[k-1],sizeof(table[k]));
            --k;
        }
        best[k]=weight;
        SDL_memcpy(table[k],pos,3*sizeof(float));
        table[k][3]=fire?weight*(a.mode==747?2.1f:1.6f):size;
    }
    // Fade to the ninth nearest emitter before a window leaves the light list.
    if(fringe>0.f)for(int j=0;j<8;++j){
        float t=SDL_clamp((closest[j]-fringe)*12.f,0.f,1.f);
        f.windows[j][3]*=t*t*(3.f-2.f*t);
    }
}

void Direct3DRMSDL3GPURenderer::DrawFortress(const D3DRMMATRIX4D& view)
{
    const auto& f=m_fragmentShadingData;
    // Only keep the remote arena sky hidden while outside the mountain.
    struct Glass {const ActorTrack* part;float depth;};
    std::vector<Glass> glass;
    auto draw=[&](const ActorTrack& a,bool sorted){
        D3DRMMATRIX4D m={},mv;
        RacePose(a,f.params[1],m);
        D3DRMMatrixMultiply(mv,m,view);
        if(a.mode==743)return;
        if(inSun && (a.mode<740 || a.mode==741 || a.mode==746 || a.mode==747))return;
        if(a.mode==731 && f.camera[3][0]>-116.f)return;
        if(a.mode>=740){
            // Cull only when the whole transformed mesh is outside the lens.
            // Sampling the absolute timeline first keeps every approach in sync.
            float scale2=0;
            for(int row=0;row<3;row++)for(int k=0;k<3;k++)scale2+=m[row][k]*m[row][k];
            float r=a.reach*SDL_sqrtf(scale2)+.1f, z=mv[3][2];
            if(inSun){ if(z-r>44.f||z+r< -22.f)return; }
            else if(z+r<m_front||z-r>650.f)return;
            if(!inSun)for(int k=0;k<2;k++){
                float q=m_projection[k][k];
                if(SDL_fabsf(mv[3][k]*q)>z+r*SDL_sqrtf(1.f+q*q))return;
            }
        }
        if(!sorted && (a.mode==741||a.mode==746||a.mode==747||a.mode==748)){
            glass.push_back({&a,mv[3][2]});
            return;
        }
        Matrix3x3 normal;
        D3DRMMatrixInvertForNormal(normal,m);
        for(unsigned j=a.first;j<a.first+a.count;++j){
            auto app=parts[j].app;
            app.finish=a.mode==730?66:a.mode==731?72:a.mode==741?68:a.mode==742?69:a.mode==746?70:a.mode==747?71:a.mode==748?77:a.mode==745?78:67;
            SubmitDraw(parts[j].slot,mv,m,view,normal,app);
        }
    };
    for(const auto& a:tracks)if(a.mode>=730&&a.mode<=749)draw(a,false);
    if(!glass.empty()){
        std::sort(glass.begin(),glass.end(),[](const Glass& a,const Glass& b){return a.depth>b.depth;});
        EnableTransparency();
        for(const auto& item:glass)draw(*item.part,true);
        SDL_BindGPUGraphicsPipeline(m_renderPass,m_opaquePipeline);
    }
}
