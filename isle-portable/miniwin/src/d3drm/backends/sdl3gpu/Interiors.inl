// The original presenter selects the plate. Project the local meshes through
// its screen rectangle so its separate button, map and character layers stay aligned.
bool Direct3DRMSDL3GPURenderer::RoomView(int set,SDL_GPUTexture* plate,const SDL_Rect& rect)
{
    if (!m_renderPass || !plate || !(SDL_GetGPUShaderFormats(m_device)&SDL_GPU_SHADERFORMAT_DXIL)) return false;
    const auto& vt=m_viewportTransform;
    for (auto& room:tracks) {
        if (room.mode!=unsigned(699+set) || !room.count) continue;
        auto beginLayer=[&](){
            SDL_EndGPURenderPass(m_renderPass);
            SDL_GPUColorTargetInfo col{};
            col.texture=m_msColor?m_msColor:m_transferTexture;
            col.load_op=SDL_GPU_LOADOP_LOAD;
            col.store_op=SDL_GPU_STOREOP_STORE;
            if(m_msColor){col.resolve_texture=m_transferTexture;col.store_op=SDL_GPU_STOREOP_RESOLVE_AND_STORE;}
            SDL_GPUDepthStencilTargetInfo dep{};
            dep.texture=m_depthTexture;
            dep.clear_depth=0.f;
            dep.load_op=SDL_GPU_LOADOP_CLEAR;
            dep.store_op=SDL_GPU_STOREOP_STORE;
            m_renderPass=SDL_BeginGPURenderPass(m_cmdbuf,&col,1,&dep);
        };
        beginLayer();
        SDL_BindGPUGraphicsPipeline(m_renderPass,m_opaquePipeline);
        const float x=rect.x*vt.scale+vt.offsetX,y=rect.y*vt.scale+vt.offsetY;
        const float sx=rect.w*vt.scale/640.f,sy=rect.h*vt.scale/480.f;
        // Keep the old focal length and the original center. Extending the
        // sensor horizontally reveals new geometry instead of stretching the art.
        SDL_Rect screen={0,0,m_width,m_height};
        SDL_SetGPUScissor(m_renderPass,&screen);
        auto* ui=static_cast<RoomControls*>(SDL_GetPointerProperty(SDL_GetGlobalProperties(),"room.frame",nullptr));
        paintedRoom=set;
        if(ui)ui->painted=true;
        const Uint64 now=SDL_GetTicks();
        const bool reset=lastRoom!=set || now-roomTick>450;
        const float dt=SDL_clamp(float(now-roomTick)*.001f,0.f,.065f);
        roomTick=now;lastRoom=set;
        if(reset){
            SDL_memset(hoverAmount,0,sizeof(hoverAmount));SDL_memset(pressAmount,0,sizeof(pressAmount));
            heldKey=false;latchedKey=0;releaseAt=0;
        }
        // Read the actual cap position from the room mesh once per control.
        // Its front, red print, rolled lip, hit shape and halo move together.
        bool onMount[400]={};
        if(ui){
            ui->anchors.size=0;
            for(unsigned j=0;j<room.count;j++){
                const char* token=parts[room.first+j].app.paint;
                const int key=SDL_atoi(token)/16;
                if(key<1 || key>=400 || onMount[key])continue;
                const char* s=SDL_strchr(token,':');
                int x10,y10,w10,h10;
                if(!s || SDL_sscanf(s+1,"%d,%d,%d,%d",&x10,&y10,&w10,&h10)!=4)continue;
                auto& button=ui->keys[key];
                button.x=SDL_lroundf((x10-w10)*.1f);
                button.y=SDL_lroundf((y10-h10)*.1f);
                button.w=SDL_lroundf(w10*.2f);
                button.h=SDL_lroundf(h10*.2f);
                onMount[key]=true;
                if(!button.enabled || !ui->controls[key] || ui->anchors.size>=16)continue;
                ui->anchors.buttons[ui->anchors.size++]={ui->controls[key],
                    x10*.1f,y10*.1f,w10*.1f,h10*.1f};
            }
        }
        int over=ui?ui->over:0;
        auto keyId=[&](int id,int cell){
            if(set==16 && id==16)return 6;
            if(set==16 && id==17 && cell>=1 && cell<=3)return 6+cell;
            return set==18&&id==38&&cell>=1&&cell<=28 ? 399+cell : id;
        };
        int hot=keyId(over,ui?ui->cell:0);
        bool down=ui&&ui->held;
        // The pressed-state sprite can move away from the pointer. Hold on
        // to the initial target while the lever travels under the finger.
        if(down && !heldKey){latchedKey=hot;releaseAt=now+112;}
        heldKey=down;
        if(!down && now>=releaseAt)latchedKey=0;
        for(int k=1;k<428;k++){
            const bool focus=k==hot||k==latchedKey;
            bool pushed=k==latchedKey;
            if(ui&&set>=11&&set<=14&&k>=66&&k<=70&&ui->keys[k].choice)pushed=true;
            hoverAmount[k]+=((focus?1.f:0.f)-hoverAmount[k])*(1.f-SDL_expf(-dt*(focus?19.f:12.f)));
            pressAmount[k]+=((pushed?1.f:0.f)-pressAmount[k])*(1.f-SDL_expf(-dt*(pushed?28.f:14.f)));
        }
        auto bounds=[&](int k){
            if(k>=400){
                const int i=k-400;
                return RoomControls::Key{155+int((i%4)*26.4f+.5f),113+int((i/4)*28.8f+.5f),24,27,0,true};
            }
            return ui?ui->keys[k]:RoomControls::Key{};
        };
        int lit=latchedKey?latchedKey:hot;
        if(!lit)for(int k=1;k<428;k++)if(hoverAmount[k]>hoverAmount[lit])lit=k;
        const auto target=bounds(lit);
        D3DRMMATRIX4D identity={{1,0,0,0},{0,1,0,0},{0,0,1,0},{0,0,0,1}};
        D3DRMMATRIX4D lens={{1360.f*sx/m_width,0,0,0},{0,1360.f*sy/m_height,0,0},
            {2.f*(x+320.f*sx)/m_width-1.f,1.f-2.f*(y+196.f*sy)/m_height,0,1},{0,0,32,0}};
        SDL_memcpy(previewLens,lens,sizeof(lens));
        auto vs=m_uniforms;
        SDL_memcpy(vs.projection,lens,sizeof(lens));
        SDL_memcpy(vs.worldViewMatrix,identity,sizeof(identity));
        SDL_memcpy(vs.normalMatrix,identity,sizeof(identity));
        auto fs=m_fragmentShadingData;
        fs.useTexture=7;
        fs.params[0]=float(set)+(set==3 && ui && ui->sprite==45?.5f:0.f);
        fs.params[1]=float(now%3600000)*.001f;
        fs.sky[0]=target.x+.5f*target.w;
        fs.sky[1]=target.y+.5f*target.h;
        fs.sky[2]=.5f*target.w;
        fs.sky[3]=.5f*target.h;
        fs.params[2]=hoverAmount[lit];
        fs.params[3]=pressAmount[lit];
        SDL_GPUTextureSamplerBinding bindings[2]={{m_dummyTexture,m_uiSampler},{sunMap,sunSampler}};
        SDL_BindGPUFragmentSamplers(m_renderPass,0,bindings,2);
        const auto hint=SDL_GetNumberProperty(SDL_GetGlobalProperties(),"room.book.hint",0);
        const float phase=hint && now>=Uint64(hint) ? SDL_min(1.f,float(now-hint)/950.f) : 1.f;
        const auto props=SDL_GetGlobalProperties();
        auto property=[&](const char* label,int def=0){return int(SDL_GetNumberProperty(props,label,def));};
        auto age=[&](const char* label){
            const Uint64 start=SDL_GetNumberProperty(props,label,0);
            return start && start<=now ? float(now-start)*.001f : 9999.f;
        };
        auto ease=[](float x){
            x=SDL_clamp(x,0.f,1.f);return x*x*(3.f-2.f*x);
        };
        const float boxTime=age("room.box.tick"),monkey=age("room.monkey"),plane=age("room.plane");
        const int boxID=property("room.box.id");
        const bool reading=boxID==6 && boxTime<3.4f;
        const bool globe=set==4 && ui && ui->keys[317].choice;
        if(ui && set==16)ui->modeled[16]=ui->modeled[17]=true;
        int previous=-1;
        bool glazing=false;
        for (unsigned j=0;j<room.count;++j){
            const auto& part=parts[room.first+j];
            const auto& mesh=m_meshs[part.slot];
            fs.color=part.app.color;
            const int tag=SDL_atoi(part.app.paint), key=tag/16;
            if(key<0 || key>=428)continue;
            fs.shininess=float(tag%16);
            if(tag%16==14 && part.app.textureId!=NO_TEXTURE_ID){
                SDL_GPUTextureSamplerBinding print={m_textures[part.app.textureId].gpuTexture,m_sampler};
                SDL_BindGPUFragmentSamplers(m_renderPass,0,&print,1);
            }
            if(set==19 && key>=355 && key<=360 && key!=355+property("room.album"))continue;
            if(set==1){
                if(key>=391 && key<=394 && (key==391||key==394)!=((now/460)%2==1))continue;
                if(key==395 && !property("room.pizza"))continue;
                if(key==396 && !property("room.cop"))continue;
            }
            if(set==2 && key==395 && !property("room.track"))continue;
            if(set==4){
                if((key==319 || key==321 || key==390) && !globe)continue;
                if(key==388 && (monkey<.19f || monkey>1.5f))continue;
                if(key==389 && plane>1.4f)continue;
            }
            if(set==16){
                const float from[]={2.8f,4.f,2.1f},to[]={9.15f,19.5f,10.f};
                if(key>=390 && key<=392 && (key-390!=boxID-7 ||
                    boxTime<from[key-390] || boxTime>to[key-390]))continue;
                if(key==393 && !(reading && boxTime>=1.2f))continue;
                if(key==6 && reading && boxTime>=1.2f)continue;
                if(key==7 && boxID==7 && boxTime>2.6f && boxTime<9.1f)continue;
            }
            if(tag%16==13 && !glazing){
                SDL_BindGPUGraphicsPipeline(m_renderPass,m_transparentPipeline);
                glazing=true;
            }
            auto k=bounds(key);
            if(ui && key && key<400)ui->modeled[key]=true;
            if(key>=400 && ui)ui->modeled[38]=true;
            // Optional checks and paint cans only become live when the
            // original game enables their control.
            if(set==18 && key>=69&&key<=96&&!k.enabled)continue;
            if(set>=11&&set<=14 && key>=73&&key<=90 &&
               !(set==13&&key==90) && !k.enabled)continue;
            const float push=pressAmount[key],lift=hoverAmount[key];
            fs.sunlight[0]=lift;fs.sunlight[1]=push;
            fs.sunlight[2]=float(k.choice);fs.sunlight[3]=float(key);
            if(previous!=key){
                previous=key;
                SDL_memcpy(vs.projection,lens,sizeof(lens));
                const bool hinting=set==3 && key==58 && phase<1.f;
                if(key && (push>.0001f||lift>.0001f||hinting)){
                    float a=0,px=k.x+k.w*.5f,py=k.y+k.h*.5f;
                    if(hinting){
                        // A damped rock about the lower spine of the book.
                        px=323;py=323;
                        a=.141f*SDL_sinf(phase*18.84956f)*SDL_sinf(phase*3.141593f);
                    }
                    if(set>=11&&set<=14 && key>=66&&key<=70){
                        const float pivots[4][2][3]={{{84,237,-50},{589,280,-32}},{{82,264,-13},{582,321,-31}},
                                                   {{68,230,20},{604,362,-22}},{{68,285,-15},{571,407,-23}}};
                        auto pivot=pivots[set-11][key>=68];
                        a=pivot[2]*.0174532925f*push;px=pivot[0];py=pivot[1];
                    }
                    float scale=1.f+(lift*.023f-push*.076f)*SDL_min(1.f,52.f/SDL_max(2.f,float(k.w)));
                    const bool mounted=(key<400 && onMount[key]) || (set==3 && key==59);
                    if(a!=0 || mounted)scale=1.f;
                    // Recess a mounted cap along its own local ray. No
                    // sideways press offset relative to the stem.
                    if(mounted)vs.projection[3][2]=32.f*(1.f+.0008f*lift-.0014f*push);
                    float c=SDL_cosf(a)*scale,s=SDL_sinf(a)*scale;
                    auto& u=vs.projection;
                    u[0][0]=lens[0][0]*c;u[0][1]=-lens[1][1]*s;
                    u[1][1]=lens[1][1]*c;u[1][0]=lens[0][0]*s;
                    u[2][0]+=2.f*sx/m_width*((c-1)*(320-px)-s*(196-py));
                    u[2][1]-=2.f*sy/m_height*((c-1)*(196-py)+s*(320-px)+(mounted?0.f:1.75f*push-.45f*lift));
                }
                // Parts move about their actual hinge or axle. Change the
                // model-to-view matrix before applying the common camera.
                SDL_memcpy(vs.worldViewMatrix,identity,sizeof(identity));
                SDL_memcpy(vs.normalMatrix,identity,sizeof(identity));
                auto pose=[&](float px,float py,float z,float yaw,float roll,float dx,float dy,float dz,float scale){
                    const float d=SDL_expf(-z/680.f);
                    float p[3]={(px-320)*d,(196-py)*d,680*d};
                    float c=SDL_cosf(yaw),s=SDL_sinf(yaw),a=SDL_cosf(roll),b=SDL_sinf(roll);
                    float basis[3][3]={{c*a,-c*b,-s},{b,a,0},{s*a,-s*b,c}};
                    float t[3]={dx*d,-dy*d,-dz*d};
                    auto& m=vs.worldViewMatrix;
                    for(int i=0;i<3;i++){
                        m[3][i]=p[i]+t[i];
                        for(int j=0;j<3;j++){
                            vs.normalMatrix[i][j]=basis[j][i];
                            m[j][i]=scale*basis[j][i];
                            m[3][i]-=p[j]*m[j][i];
                        }
                    }
                };
                if(set==3 && key>=76 && key<=84){
                    const int xs[]={204,253,302,353,399};
                    const int slot=(key-76)/2,px=xs[slot];
                    if(property("room.drag.id")==30+slot){
                        const float s=.53f;
                        pose(px+20,104,28,0,0,0,0,0,s);
                        auto& world=vs.worldViewMatrix;
                        const float k=SDL_expf(-28/680.f);
                        world[3][0]=s*(property("room.drag.x")-px)*k;
                        world[3][1]=-s*(property("room.drag.y")-81)*k;
                        world[3][2]=0;
                    }
                    if(property("room.selected")==px)fs.sunlight[0]=1.f;
                }
                if(set==4){
                    const float open=ease(monkey/.30f)-ease((monkey-.95f)/.45f);
                    if(key==315)pose(149,359,245,open*1.20f,0,0,0,0,1);
                    if(key==317)pose(490,359,245,globe?-1.67f:0,0,0,0,0,1);
                    if(key==390)pose(433,390,198,(property("room.globe")-2.5f)*.41f,0,0,0,0,1);
                    if(key==388){
                        float u=SDL_clamp((monkey-.19f)/1.2f,0.f,1.f);
                        pose(221,395,220,.38f*SDL_sinf(u*13),.18f*SDL_sinf(u*19),
                            66.f*SDL_sinf(u*3.14159f)-12*u,131*u-23.f*SDL_sinf(u*3.14159f),
                            136*ease(u*4)-40,1);
                    }
                    if(key==389)pose(182,299,297,0,-.38f*SDL_sinf(plane*6),464*plane,-296*plane,40*plane,1);
                }
                if(set==8 && key==387){
                    float t=age("room.floor.tick"),a=property("room.floor.init",1),b=a;
                    if(t<9000.f){a=property("room.floor.from",1);b=property("room.floor.to",1);}
                    pose(320,125,60,0,1.04719755f*(a-1+(b-a)*ease(t/(.84f+.82f*SDL_fabsf(b-a)))),0,0,0,1);
                }
                if(set==3 && key==58){
                    float t=age("room.book.open");
                    if(t<2.25f){float f=ease(t/1.85f);pose(323,306,107,.18f*SDL_sinf(f*6.28f),-.25f*SDL_sinf(f*3.14f),0,-84*f,212*f,1+f);}
                }
                if(set==16){
                    float t=boxTime;
                    if(reading && (key==6 || key==393)){
                        float up=ease(t/.7f),down=ease((t-.72f)/1.33f);
                        float x=key==393?107.f:125.f;
                        pose(x,135,62,0,-.16f*SDL_sinf(up*3.14159f),125.f-x,-84*up+177*down,102*down,1+down*.8f);
                    }
                    if(key==boxID && key>=7 && key<=9){
                        const float px[]={116.5f,133.5f,128},py[]={245.5f,278.5f,311.5f};
                        const float dur[]={9.9f,22.f,12.1f},back[]={9.1f,18.8f,11.f};
                        int j=key-7;
                        float a=ease(t/(j==0?1.2f:2.f))*(1-ease((t-back[j])/(dur[j]-back[j])));
                        float dy=j==0?111.f:j==1?-105.f:-44.f+124.f*ease((t-9.7f)/.4f);
                        pose(px[j],py[j],94,.26f*SDL_sinf(3.14f*a),j==1?a*3.14159f:.15f*a,-32*a,
                            dy*a-(j==0?106.f:15.f)*SDL_sinf(a*3.14159f),90*a,1);
                    }
                    if(key>=390 && key<=392){
                        int j=key-390;
                        const float start[]={2.8f,4.f,2.1f},end[]={8.1f,18.1f,9.5f};
                        float a=ease((t-start[j])/(end[j]-start[j]));
                        pose(118,382,48,.36f*SDL_sinf(a*6.28f),0,0,-18*(1-a),24,SDL_max(.01f,a));
                    }
                }
                SDL_PushGPUVertexUniformData(m_cmdbuf,0,&vs,sizeof(vs));
            }
            SDL_PushGPUFragmentUniformData(m_cmdbuf,0,&fs,sizeof(fs));
            SDL_GPUBufferBinding vb={mesh.vertexBuffer},ib={mesh.indexBuffer};
            SDL_BindGPUVertexBuffers(m_renderPass,0,&vb,1);
            SDL_BindGPUIndexBuffer(m_renderPass,&ib,SDL_GPU_INDEXELEMENTSIZE_16BIT);
            SDL_DrawGPUIndexedPrimitives(m_renderPass,static_cast<Uint32>(mesh.indexCount),1,0,0,0);
        }
        SDL_SetGPUScissor(m_renderPass,&screen);
        // A separate depth surface preserves the original live actor composition.
        beginLayer();
        SDL_BindGPUGraphicsPipeline(m_renderPass,m_uiPipeline);
        return true;
    }
    return false;
}
