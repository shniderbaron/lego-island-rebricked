#include "extensions/common/charactercloner.h"
#include "legocharactermanager.h"
#include "legoworld.h"
#include "legoanimpresenter.h"
#include "anim/legoanim.h"
#include "misc/legotree.h"


static void meshName(LegoROI* r,const char* tag){
    if(r->GetGeometry()){
        auto* f=static_cast<TglImpl::GroupImpl*>(r->GetGeometry())->ImplementationData();
        if(f) f->SetName(tag);
    }
}
static void sampleNode(FILE* file,LegoTreeNode* node,MxMatrix& root,int time){
    auto* d=(LegoAnimNodeData*)node->GetData();
    MxMatrix local,out;
    LegoROI::CreateLocalTransform(d,time,local);
    out.Product(local,root);
    fprintf(file,"%s",d->GetName()?d->GetName():"-");
    for(int i=0;i<4;i++)for(int j=0;j<3;j++)fprintf(file," %.6f",out[i][j]);
    fprintf(file,"\n");
    for(unsigned i=0;i<node->GetNumChildren();i++)sampleNode(file,node->GetChild(i),out,time);
}
static void PrepareCast(){
    static bool ready=false;
    if(ready||!SDL_GetNumberProperty(SDL_GetGlobalProperties(),"film.run",0))return;
    ready=true;
    auto* w=CurrentWorld();
    FILE* file=fopen("rig.txt","w");
    if(!file || !w){if(file)fclose(file);return;}
    for(auto name:{"CNs001xx","CNs002xx","CNs003xx","CNs005xx","CNs007xx","CNs008xx","CNs009xx","CNs010xx","CNs008Pa","CNs009Pa"}){
        auto* presenter=static_cast<LegoAnimPresenter*>(w->Find("LegoAnimPresenter",name));
        if(!presenter||!presenter->GetAnimation())continue;
        auto* a=presenter->GetAnimation();
        for(int i=0;i<48;i++){
            fprintf(file,"Anim %s %d %d\n",name,(int)a->GetDuration(),i);
            MxMatrix m;m.SetIdentity();
            auto* root=a->GetRoot();
            for(unsigned j=0;j<root->GetNumChildren();j++)sampleNode(file,root->GetChild(j),m,(int)(i*a->GetDuration()/48));
        }
    }
    for(int i=0;i<55;i++){
        LegoActorInfo info=g_actorInfoInit[i<48?i:12];
        if(i>=48){
            int j=i-48;
            int hats[]={0,5,7,13,2,6,8};
            int arms[]={3,2,4,0,7,2,1};
            int hat[]={3,5,1,4,0,5,2};
            int faces[]={9,10,12,11,8,11,12};
            int pants[]={1,4,0,7,4,3,4};
            info.m_parts[0].m_partNameIndex=3;info.m_parts[0].m_nameIndex=7;
            info.m_parts[1].m_partNameIndex=hats[j];info.m_parts[1].m_nameIndex=hat[j];
            info.m_parts[3].m_nameIndex=faces[j];
            for(int k:{4,5})info.m_parts[k].m_nameIndex=arms[j];
            for(int k:{2,8,9})info.m_parts[k].m_nameIndex=pants[j];
        }
        char key[30];sprintf(key,"seat%03d",i);
        auto* a=Extensions::Common::CharacterCloner::Clone(CharacterManager(),key,info.m_name,&info);
        if(!a)continue;
        fprintf(file,"Cast %d %s\n",i,info.m_name);
        int j=0;
        for(auto part:*a->GetComp()){
            auto* r=(LegoROI*)part;
            sprintf(key,"@%02d_%02d",i,j++);
            meshName(r,key);r->SetVisibility(TRUE);
        }
        a->SetVisibility(TRUE);
        VideoManager()->Get3DManager()->Add(*a);
    }
    for(auto key:{"2x4red","2x4yel","2x4grn","2x4blu","rcyell","rcred","rcgreen","rcblue","rcblack","whl1","whl01","lfront","rfront","lrear","rrear","skate","bike","pizpie","pizablok","broom","birdbody","birdbeak","btail","bbody","parot","moto","twroof","twcran","twbody","ambody","crbody","craxle","crseat","crgrill","tire","kwhl","debrick","ldogtail","ldogbody","dunebugy","jsuser","jetblack","jsbrick","shkbody","shkhead","shkbodj","shkheaj","helbld","flag","board","bullhorn","gurney","gurnsht","gate","wrench","barrel","mug","pplane","shld","windsd","reardr","sflgt","fenc","mailbox","flower","ramp","stplite","ladder","letr","flwrred","frisb","bed","cup","bat"}){
        char tag[25];sprintf(tag,"~%s",key);
        auto* prop=CharacterManager()->CreateAutoROI(tag,key,FALSE);
        if(prop){
            MxMatrix m;m.SetIdentity();
            prop->WrappedSetLocal2WorldWithWorldDataUpdate(m);
            meshName(prop,tag);
            prop->SetVisibility(TRUE);
        }
    }
    fclose(file);
    SDL_Log("Recorded native cast");
}

