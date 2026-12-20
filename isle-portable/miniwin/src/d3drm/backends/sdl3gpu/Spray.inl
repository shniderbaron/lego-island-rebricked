// One emitter per moving hull or dorsal fin. Sample paths by distance so the
// block density is the same at 30 fps and 144 fps. Native actors submit several
// material groups, sometimes under a second LOD, per shadow pass.
void Direct3DRMSDL3GPURenderer::ObserveWake(const char* name,const D3DRMMATRIX4D& w)
{
    if(!name || !(name[0]=='j'||name[0]=='f'||name[0]=='s'))return;
    const bool fin=!SDL_strncmp(name,"fin_",4)||!SDL_strcmp(name,"shkbody")||!SDL_strcmp(name,"shkbodj");
    if(!fin && SDL_strncmp(name,"jet",3) && SDL_strcmp(name,"jsuser"))return;
    if(w[3][1]<-2.34f || w[3][1]>-.87f)return;
    unsigned id=1;
    for(auto c=name;*c;++c)id=id*33+unsigned(*c);
    const float x=w[3][0],z=w[3][2],t=m_fragmentShadingData.params[1];
    WakeTrail* trail=nullptr;
    WakeTrail* oldest=&watercraft[0];
    float best=12.25f;
    for(auto& slot:watercraft){
        if(slot.last<oldest->last)oldest=&slot;
        if(slot.id!=id)continue;
        float dx=x-slot.x,dz=z-slot.z,d=dx*dx+dz*dz;
        if(d<best){best=d;trail=&slot;}
    }
    if(!trail||t<trail->last||t-trail->last>.185f){
        if(!trail)trail=oldest;
        *trail={x,z,t,0,id};
        return;
    }
    const float dt=t-trail->last;
    if(dt<.0005f)return;
    const float distance=SDL_sqrtf(best);
    const float speed=distance/dt;
    if(speed>(fin?1.f:1.8f) && speed<49.f){
        const float dx=(x-trail->x)/distance,dz=(z-trail->z)/distance;
        float cursor=trail->remainder;
        const float gap=fin?.39f:.30f;
        while(cursor<distance){
            auto& f=spray[nextSplash++%192];
            f.born=t-(distance-cursor)/speed;
            f.dx=dx;f.dz=dz;
            f.side=(nextSplash&1)?1.f:-1.f;
            float offset=fin?.19f:.43f;
            const float back=cursor-(fin?.63f:1.29f);
            f.x=trail->x+back*dx+offset*dz*f.side;
            f.z=trail->z+back*dz-offset*dx*f.side;
            f.scale=(fin?.56f:1.f)*(.72f+.28f*SDL_min(speed/10.f,1.f));
            cursor+=gap;
        }
        trail->remainder=cursor-distance;
    }
    trail->x=x;trail->z=z;trail->last=t;
}
void Direct3DRMSDL3GPURenderer::DrawWakes(const D3DRMMATRIX4D& view,float t)
{
    if(inSun)return;
    const auto& cam=m_fragmentShadingData.camera;
    if(SDL_GetNumberProperty(SDL_GetGlobalProperties(),"view.cockpit",0)==1||
       SDL_GetNumberProperty(SDL_GetGlobalProperties(),"view.racing",0)==1)
        ObserveWake("jet-camera",cam);
    for(const auto& a:tracks){
        if(a.mode!=180)continue;
        for(int i=0;i<192;i++){
            const auto& f=spray[i];
            const float q=(t-f.born)/(.47f+.32f*f.scale);
            if(q<0.f||q>=1.f)continue;
            const float r=SDL_sinf(3.141593f*q);
            const float s=f.scale*(.91f+.16f*SDL_sinf(i*6.86f))*SDL_min(1.f,q*9.f)*(1.f-q*q*q);
            if(s<.06f)continue;
            const float u=q*f.side*f.scale*1.35f;
            const float angle=i*2.46f+q*4.f;
            const float c=s*SDL_cosf(angle),b=s*SDL_sinf(angle);
            D3DRMMATRIX4D m={{c,0,b,0},{0,s,0,0},{-b,0,c,0},
                {f.x+u*f.dz,-1.875f+f.scale*(.025f+r*(.23f+.15f*SDL_sinf(i*3.75f))),f.z-u*f.dx,1}};
            D3DRMMATRIX4D mv;
            D3DRMMatrixMultiply(mv,m,view);
            if(mv[3][2]<.06f||mv[3][2]>70.f)continue;
            Matrix3x3 n;
            D3DRMMatrixInvertForNormal(n,m);
            for(unsigned j=a.first;j<a.first+a.count;j++)SubmitDraw(parts[j].slot,mv,m,view,n,parts[j].app);
        }
        return;
    }
}
