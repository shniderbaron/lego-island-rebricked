#include "d3drm_impl.h"
#include "d3drmframe_impl.h"
#include "d3drmmesh_impl.h"
#include "d3drmrenderer.h"
#include "d3drmviewport_impl.h"
#include "ddraw_impl.h"
#include "mathutils.h"
#include "miniwin.h"

#include <SDL3/SDL.h>
#include <SDL3/SDL_stdinc.h>
#include <SDL3/SDL.h>
#include <cassert>
#include <float.h>
#include <functional>
#include <string>
#include <vector>
static thread_local bool sunPass=false;

#include <math.h>

Direct3DRMViewportImpl::Direct3DRMViewportImpl(DWORD width, DWORD height, Direct3DRMRenderer* renderer)
	: m_virtualWidth(width), m_virtualHeight(height), m_renderer(renderer)
{
}

Direct3DRMViewportImpl::~Direct3DRMViewportImpl()
{
	if (m_camera) {
		m_camera->Release();
		m_camera = nullptr;
	}
}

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

static void D3DRMMatrixInvertOrthogonal(D3DRMMATRIX4D out, const D3DRMMATRIX4D m)
{
	for (int i = 0; i < 3; ++i) {
		for (int j = 0; j < 3; ++j) {
			out[i][j] = m[j][i];
		}
	}

	out[0][3] = out[1][3] = out[2][3] = 0.f;
	out[3][3] = 1.f;

	D3DVECTOR t = {m[3][0], m[3][1], m[3][2]};

	out[3][0] = -(out[0][0] * t.x + out[1][0] * t.y + out[2][0] * t.z);
	out[3][1] = -(out[0][1] * t.x + out[1][1] * t.y + out[2][1] * t.z);
	out[3][2] = -(out[0][2] * t.x + out[1][2] * t.y + out[2][2] * t.z);
}

static void ComputeFrameWorldMatrix(IDirect3DRMFrame* frame, D3DRMMATRIX4D out)
{
	D3DRMMATRIX4D acc = {{1.f, 0.f, 0.f, 0.f}, {0.f, 1.f, 0.f, 0.f}, {0.f, 0.f, 1.f, 0.f}, {0.f, 0.f, 0.f, 1.f}};

	IDirect3DRMFrame* cur = frame;
	while (cur) {
		auto* impl = static_cast<Direct3DRMFrameImpl*>(cur);
		D3DRMMATRIX4D tmp;
		D3DRMMatrixMultiply(tmp, impl->m_transform, acc);
		memcpy(acc, tmp, sizeof(acc));

		if (cur == impl->m_parent) {
			break;
		}
		cur = impl->m_parent;
	}
	memcpy(out, acc, sizeof(acc));
}

void Direct3DRMViewportImpl::CollectLightsFromFrame(
	IDirect3DRMFrame* frame,
	D3DRMMATRIX4D parentToWorld,
	std::vector<SceneLight>& lights
)
{
	auto* frameImpl = static_cast<Direct3DRMFrameImpl*>(frame);
	D3DRMMATRIX4D worldMatrix;
	D3DRMMatrixMultiply(worldMatrix, parentToWorld, frameImpl->m_transform);

	IDirect3DRMLightArray* lightArray = nullptr;
	frame->GetLights(&lightArray);
	DWORD lightCount = lightArray->GetSize();
	for (DWORD li = 0; li < lightCount; ++li) {
		IDirect3DRMLight* light = nullptr;
		lightArray->GetElement(li, &light);
		D3DCOLOR color = light->GetColor();
		SceneLight extracted;
		extracted.color = {
			((color >> 16) & 0xFF) / 255.0f,
			((color >> 8) & 0xFF) / 255.0f,
			((color >> 0) & 0xFF) / 255.0f,
			((color >> 24) & 0xFF) / 255.0f
		};

		D3DRMLIGHTTYPE type = light->GetType();
		if (type == D3DRMLIGHT_POINT || type == D3DRMLIGHT_SPOT || type == D3DRMLIGHT_PARALLELPOINT) {
			extracted.position = {worldMatrix[3][0], worldMatrix[3][1], worldMatrix[3][2]};
			extracted.positional = 1.f;
		}
		if (type == D3DRMLIGHT_DIRECTIONAL || type == D3DRMLIGHT_SPOT) {
			extracted.direction = {worldMatrix[2][0], worldMatrix[2][1], worldMatrix[2][2]};
			extracted.directional = 1.f;
		}

		lights.push_back(extracted);
		light->Release();
	}
	lightArray->Release();

	IDirect3DRMFrameArray* children = nullptr;
	frame->GetChildren(&children);
	DWORD n = children->GetSize();
	for (DWORD i = 0; i < n; ++i) {
		IDirect3DRMFrame* childFrame = nullptr;
		children->GetElement(i, &childFrame);
		CollectLightsFromFrame(childFrame, worldMatrix, lights);
		childFrame->Release();
	}
	children->Release();
}

void Direct3DRMViewportImpl::BuildViewFrustumPlanes()
{

	// Cull against the same widescreen projection that the GPU sees.
    float tanFovX = m_projectionMatrix[0][0];
    float tanFovY = m_projectionMatrix[1][1];

	// View-space frustum planes
	m_frustumPlanes[0] = {Normalize({tanFovX, 0.0f, 1.0f}), 0.0f};  // Left
	m_frustumPlanes[1] = {Normalize({-tanFovX, 0.0f, 1.0f}), 0.0f}; // Right
	m_frustumPlanes[2] = {Normalize({0.0f, -tanFovY, 1.0f}), 0.0f}; // Top
	m_frustumPlanes[3] = {Normalize({0.0f, tanFovY, 1.0f}), 0.0f};  // Bottom

	// Near and far planes
	m_frustumPlanes[4] = {{0.0f, 0.0f, 1.0f}, -m_front}; // Near (Z >= m_front)
	const float farZ=SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"isle.race",false)?SDL_max(650.f,m_back):m_back;
    m_frustumPlanes[5] = {{0.0f, 0.0f, -1.0f}, farZ};
}

bool IsMeshInFrustum(Direct3DRMMeshImpl* mesh, const D3DRMMATRIX4D& worldViewMatrix, const Plane* frustumPlanes)
{
	D3DRMBOX box;
	mesh->GetBox(&box);

	D3DVECTOR boxCorners[8] = {
		{box.min.x, box.min.y, box.min.z},
		{box.min.x, box.min.y, box.max.z},
		{box.min.x, box.max.y, box.min.z},
		{box.min.x, box.max.y, box.max.z},
		{box.max.x, box.min.y, box.min.z},
		{box.max.x, box.min.y, box.max.z},
		{box.max.x, box.max.y, box.min.z},
		{box.max.x, box.max.y, box.max.z},
	};

	for (D3DVECTOR& corner : boxCorners) {
		corner = TransformPoint(corner, worldViewMatrix);
	}

	for (int i = 0; i < 6; ++i) {
		const Plane& plane = frustumPlanes[i];
		int out = 0;
		for (int j = 0; j < 8; ++j) {
			const D3DVECTOR& corner = boxCorners[j];
			float dist = plane.normal.x * corner.x + plane.normal.y * corner.y + plane.normal.z * corner.z + plane.d;
			if (dist < 0.0f) {
				++out;
			}
		}
		if (out == 8) {
			return false;
		}
	}
	return true;
}

inline D3DRMVECTOR4D TransformPoint4(const D3DRMVECTOR4D& p, const D3DRMMATRIX4D& m)
{
	return {
		p.x * m[0][0] + p.y * m[1][0] + p.z * m[2][0] + p.w * m[3][0],
		p.x * m[0][1] + p.y * m[1][1] + p.z * m[2][1] + p.w * m[3][1],
		p.x * m[0][2] + p.y * m[1][2] + p.z * m[2][2] + p.w * m[3][2],
		p.x * m[0][3] + p.y * m[1][3] + p.z * m[2][3] + p.w * m[3][3]
	};
}

float CalculateDepth(const D3DRMMATRIX4D& viewProj, const D3DRMMATRIX4D& worldMatrix)
{
	D3DRMVECTOR4D position = {worldMatrix[3][0], worldMatrix[3][1], worldMatrix[3][2], 1.0f};
	D3DRMVECTOR4D clipPos = TransformPoint4(position, viewProj);
	return (clipPos.z / clipPos.w + 1.0f) * 0.5f;
}

void Direct3DRMViewportImpl::CollectMeshesFromFrame(IDirect3DRMFrame* frame, D3DRMMATRIX4D parentMatrix, bool guide)
{
	Direct3DRMFrameImpl* frameImpl = static_cast<Direct3DRMFrameImpl*>(frame);
	char label[50]{};
	DWORD length = sizeof(label);
	frame->GetName(&length, label);
	guide = guide || SDL_strcmp(label, "@placement-guide") == 0;
	D3DRMMATRIX4D localMatrix;
	memcpy(localMatrix, frameImpl->m_transform, sizeof(D3DRMMATRIX4D));

	D3DRMMATRIX4D worldMatrix;
	D3DRMMatrixMultiply(worldMatrix, parentMatrix, localMatrix);

	Matrix3x3 worldMatrixInvert;
	D3DRMMatrixInvertForNormal(worldMatrixInvert, worldMatrix);

	IDirect3DRMVisualArray* visuals = nullptr;
	frame->GetVisuals(&visuals);
	DWORD n = visuals->GetSize();
	for (DWORD i = 0; i < n; ++i) {
		IDirect3DRMVisual* visual = nullptr;
		visuals->GetElement(i, &visual);

		IDirect3DRMFrame* childFrame = nullptr;
		visual->QueryInterface(IID_IDirect3DRMFrame, (void**) &childFrame);
		if (childFrame) {
			CollectMeshesFromFrame(childFrame, worldMatrix, guide);
			childFrame->Release();
			visual->Release();
			continue;
		}

		Direct3DRMMeshImpl* mesh = nullptr;
		visual->QueryInterface(IID_IDirect3DRMMesh, (void**) &mesh);
		if (mesh) {
			D3DRMMATRIX4D modelViewMatrix;
			MultiplyMatrix(modelViewMatrix, worldMatrix, m_viewMatrix);
			if (sunPass || IsMeshInFrustum(mesh, modelViewMatrix, m_frustumPlanes)) {
				// Animated ROIs can have an auto-generated star prefix and index.
                // Match props only. Leave the pizza mission, shop, signs and dummies alone.
                const char* key=label+(*label=='*');
                auto model=[&](const char* name){
                    auto n=SDL_strlen(name);
                    if(SDL_strncasecmp(key,name,n))return false;
                    const char* s=key+n;
                    if(!*s)return true;
                    const char* index=s;
                    while(*s>='0' && *s<='9')++s;
                    // A generated clone includes the animation name after the index.
                    return s>index && (!*s || label[0]=='*');
                };
                int kit=(*key=='p'||*key=='P')?(model("pizpie")?154:model("pizablok")?155:model("pizbig")?157:0):
                              ((*key=='j'||*key=='J')&&model("juke")?156:0);
                if(model("skate"))kit=172;
                // The plant manager can swap a plant's kind or dye without
                // changing its ROI. All tree LODs share this local height.
                if (model("plant") || model("tree") || model("treewht") ||
                    model("treeyel") || model("treered") || model("treeblk")) {
                    D3DRMBOX box;
                    if (SUCCEEDED(mesh->GetBox(&box)) && SDL_fabsf(box.max.y-2.5625f)<.01f &&
                        SDL_fabsf(box.min.y)<.01f) kit=159;
                }
                const unsigned fitout=guide?0:BuildingFitout(label);
                // The workbench combines a paintable hinge and the glass on
                // CHWINDY1. In the assembled helicopter the glass pivots on
                // CHTRSHLD. Keep decals, custom paint and placement guides intact.
                const bool copterGlass=!guide && (*key=='c'||*key=='C') &&
                    (model("chtrshld") || model("chwindy1")) &&
                    !SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"film.classic",false);
                const bool glazing=(fitout || !SDL_strcmp(label,"gas") || !SDL_strcmp(label,"medoor")) &&
                    !guide && !SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"film.classic",false);
                bool furnished=false;
				DWORD groupCount = mesh->GetGroupCount();
				for (DWORD gi = 0; gi < groupCount; ++gi) {
					const MeshGroup& meshGroup = mesh->GetGroup(gi);

					Appearance appearance = {
						meshGroup.color,
						meshGroup.material ? meshGroup.material->GetPower() : 0.0f,
						meshGroup.texture && !sunPass ? m_renderer->GetTextureId(meshGroup.texture) : NO_TEXTURE_ID,
						meshGroup.quality == D3DRMRENDER_FLAT || meshGroup.quality == D3DRMRENDER_UNLITFLAT
					};

					SDL_strlcpy(appearance.label, label, sizeof(appearance.label));
                    if(!guide)appearance.castReplacement=gi ? -kit : kit;
					if (guide) {
						appearance.finish = 26;
						appearance.color.a = 128; // Always use the depth-tested translucent pass.
					}
                    if (meshGroup.texture) {
                        DWORD len=sizeof(appearance.paint);
                        meshGroup.texture->GetName(&len,appearance.paint);
                    }
                    if(copterGlass && !meshGroup.texture && appearance.color.a<255 &&
                       appearance.color.b>appearance.color.r && appearance.color.b>appearance.color.g){
                        appearance.finish=42; // Same reflective polycarbonate as the opening.
                    }
                    if (glazing) {
                        SetBuildingGlazing(appearance,fitout,meshGroup.vertices.size(),meshGroup.indices.size());
                        // The shop's group zero is translucent. Use the first
                        // solid group instead to write depth before the panes.
                        if (fitout && !furnished && appearance.finish!=42 && appearance.color.a==255) {
                            appearance.castReplacement=int(fitout);
                            furnished=true;
                        }
                        // Queue panes after opaque scenery. The shadow survey
                        // still needs the original, unmodified color bytes.
                        if (!sunPass && appearance.finish==42) appearance.color.a=64;
                    }
                    if (sunPass && (appearance.color.a!=255 || SDL_strstr(appearance.paint,"water"))) continue;
                    if (appearance.color.a != 255) {
						m_deferredDraws.push_back(
							{m_renderer->GetMeshId(mesh, &meshGroup),
							 {},
							 {},
							 {},
							 appearance,
							 CalculateDepth(m_viewProjectionwMatrix, worldMatrix)}
						);
						memcpy(m_deferredDraws.back().modelViewMatrix, modelViewMatrix, sizeof(D3DRMMATRIX4D));
						memcpy(m_deferredDraws.back().worldMatrix, worldMatrix, sizeof(D3DRMMATRIX4D));
						memcpy(m_deferredDraws.back().normalMatrix, worldMatrixInvert, sizeof(Matrix3x3));
					}
					else {
						m_renderer->SubmitDraw(
							m_renderer->GetMeshId(mesh, &meshGroup),
							modelViewMatrix,
							worldMatrix,
							m_viewMatrix,
							worldMatrixInvert,
							appearance
						);
					}
				}
			}
			mesh->Release();
		}
		visual->Release();
	}
	visuals->Release();
}

HRESULT Direct3DRMViewportImpl::RenderScene()
{
	m_backgroundColor = static_cast<Direct3DRMFrameImpl*>(m_rootFrame)->m_backgroundColor;

	// Compute view-projection matrix
	D3DRMMATRIX4D cameraWorld;
	ComputeFrameWorldMatrix(m_camera, cameraWorld);
	const float running=SDL_GetFloatProperty(SDL_GetGlobalProperties(),"rebrick.time",-1.f);
	bool fly=running>=0;
	D3DRMMATRIX4D saved;
	if(fly) {
		static std::vector<float> sequence;
		if(sequence.empty()){
			size_t bytes=0;
			float* data=(float*)SDL_LoadFile((std::string(SDL_GetBasePath())+"Fly.cam").c_str(),&bytes);
			if(data&&bytes%52==0&&bytes<=52*30000)sequence.assign(data,data+bytes/4);
			SDL_free(data);
		}
		if(!sequence.empty()){
			const unsigned last = unsigned(sequence.size()/13-1);
			const float sample = SDL_min(running*60.f, float(last));
			const unsigned index = unsigned(sample);
			const float *a=&sequence[index*13], *b=&sequence[SDL_min(index+1,last)*13];
			// A negative focal length marks the first sample after a cut.
			const float phase = b[12]<0.f ? 0.f : sample-float(index);
			float p[13];
			for (int k=0;k<12;k++) p[k]=a[k]+(b[k]-a[k])*phase;
			p[12]=fabsf(a[12])+(fabsf(b[12])-fabsf(a[12]))*phase;
			// Keep a rigid camera at arbitrary display refresh rates.
			auto unit = [](float* v) {
				float d=1.f/sqrtf(SDL_max(.00001f,v[0]*v[0]+v[1]*v[1]+v[2]*v[2]));
				for(int k=0;k<3;k++) v[k]*=d;
			};
			unit(p+6);
			const float dot=p[0]*p[6]+p[1]*p[7]+p[2]*p[8];
			for(int k=0;k<3;k++) p[k]-=dot*p[6+k];
			unit(p);
			for(int k=0;k<3;k++) p[3+k]=p[6+(k+1)%3]*p[(k+2)%3]-p[6+(k+2)%3]*p[(k+1)%3];
			for(int k=0;k<12;k++)cameraWorld[k/3][k%3]=p[k];
			memcpy(saved,m_projectionMatrix,sizeof(saved));
			const float nearZ=.055f,farZ=1100.f;
			m_projectionMatrix[1][1]=p[12];
			m_projectionMatrix[0][0]=p[12]*m_renderer->GetHeight()/m_renderer->GetWidth();
			m_projectionMatrix[2][2]=farZ/(farZ-nearZ);
			m_projectionMatrix[3][2]=-nearZ*m_projectionMatrix[2][2];
			m_renderer->SetProjection(m_projectionMatrix,nearZ,farZ);
		}else fly=false;
	}
    auto lookProps=SDL_GetGlobalProperties();
    // The observation glass sits in front of the real island.
    // A closer lens towards town keeps the people and traffic readable.
    // Keep the normal front plane. Match the sea horizon to the flight view.
    const int lookout=fly?0:int(SDL_GetNumberProperty(lookProps,"room.lookout",0));
    const float normalBack=m_back;
    const bool islandLens=!fly && !SDL_GetBooleanProperty(lookProps,"isle.fixed",true)
        && !SDL_GetBooleanProperty(lookProps,"isle.race",false);
    if(lookout||islandLens){
        memcpy(saved,m_projectionMatrix,sizeof(saved));
        float magnification=lookout==4?1.52f:1.f;
        m_projectionMatrix[0][0]*=magnification;
        m_projectionMatrix[1][1]*=magnification;
        m_back=SDL_max(1100.f,m_back);
        m_projectionMatrix[2][2]=m_back/(m_back-m_front);
        m_projectionMatrix[3][2]=-m_front*m_projectionMatrix[2][2];
        m_renderer->SetProjection(m_projectionMatrix,m_front,m_back);
    }
    auto restoreLens=[&](){
        if(fly||lookout||islandLens){
            m_back=normalBack;
            memcpy(m_projectionMatrix,saved,sizeof(saved));
            m_renderer->SetProjection(saved,m_front,m_back);
        }
    };
    bool reset=fly||lookout||SDL_GetBooleanProperty(lookProps,"isle.fixed",true);
    if(reset && SDL_GetBooleanProperty(lookProps,"view.look",false)){
        SDL_SetBooleanProperty(lookProps,"view.look",false);
        SDL_SetFloatProperty(lookProps,"view.target",0.f);
        SDL_SetFloatProperty(lookProps,"view.dx",0.f);
        auto* window=SDL_GetKeyboardFocus();
        if(window)SDL_SetWindowRelativeMouseMode(window,false);
    }
    static auto lastMouseTick=SDL_GetTicks();
    auto tick=SDL_GetTicks();float dt=SDL_min(.08f,.001f*(tick-lastMouseTick));lastMouseTick=tick;
    float pitch=SDL_GetFloatProperty(lookProps,"view.pitch",0.f);
    pitch+=(SDL_GetFloatProperty(lookProps,"view.target",0.f)-pitch)*(1.f-SDL_expf(-29.f*dt));
    if(reset||SDL_fabsf(pitch)<.0002f)pitch=0;
    SDL_SetFloatProperty(lookProps,"view.pitch",pitch);
    // Track normals change instantly at the ramp joints. Ease just the
    // rendered pitch over a few frames, keeping steering and the actual
    // driving transform on the native path and leaving mouse aim independent.
    float slopeCorrection=0;
    if(!reset && SDL_GetNumberProperty(lookProps,"view.racing",0)==2 &&
       !SDL_GetBooleanProperty(lookProps,"room.transition",false) &&
       !SDL_GetBooleanProperty(lookProps,"view.directed",false)){
        const float target=SDL_atan2f(cameraWorld[2][1],cameraWorld[1][1]);
        float travel2=0;
        for(int i=0;i<3;i++){
            const float dx=cameraWorld[3][i]-m_trackCenter[i];
            travel2+=dx*dx;
            m_trackCenter[i]=cameraWorld[3][i];
        }
        if(!m_followTrack || travel2>36.f || SDL_fabsf(target-m_trackPitch)>.65f)
            m_trackGrade=m_trackPitch=target;
        else {
            const float k=1.f-SDL_expf(-17.f*dt);
            m_trackGrade+=k*(target-m_trackGrade);
            m_trackPitch+=k*(m_trackGrade-m_trackPitch);
        }
        m_followTrack=true;
        slopeCorrection=m_trackPitch-target;
    }else m_followTrack=false;
    pitch+=slopeCorrection;
    if(pitch!=0.f){
        float c=SDL_cosf(pitch),s=SDL_sinf(pitch);
        for(int k=0;k<3;k++){
            float up=cameraWorld[1][k],fwd=cameraWorld[2][k];
            cameraWorld[1][k]=c*up-s*fwd;cameraWorld[2][k]=c*fwd+s*up;
        }
    }
	D3DRMMatrixInvertOrthogonal(m_viewMatrix, cameraWorld);
	D3DRMMatrixMultiply(m_viewProjectionwMatrix, m_viewMatrix, m_projectionMatrix);

	D3DRMMATRIX4D identity = {{1.f, 0.f, 0.f, 0.f}, {0.f, 1.f, 0.f, 0.f}, {0.f, 0.f, 1.f, 0.f}, {0.f, 0.f, 0.f, 1.f}};

	std::vector<SceneLight> lights;
	CollectLightsFromFrame(m_rootFrame, identity, lights);
	m_renderer->PushLights(lights.data(), lights.size());
    if(m_renderer->BeginSun(cameraWorld)) {
        sunPass=true;
        if(!fly)CollectMeshesFromFrame(m_rootFrame, identity);
        m_renderer->DrawScenery(m_viewMatrix);
        m_renderer->EndSun();
        sunPass=false;
    }
	HRESULT status = m_renderer->BeginFrame();
	if (status != DD_OK) {
        restoreLens();
		return status;
	}

	BuildViewFrustumPlanes();
	m_renderer->SetFrustumPlanes(m_frustumPlanes);

	if(!fly)CollectMeshesFromFrame(m_rootFrame, identity);
    m_renderer->DrawScenery(m_viewMatrix);


	std::sort(
		m_deferredDraws.begin(),
		m_deferredDraws.end(),
		[](const DeferredDrawCommand& a, const DeferredDrawCommand& b) { return a.depth > b.depth; }
	);
	m_renderer->EnableTransparency();
	for (const DeferredDrawCommand& cmd : m_deferredDraws) {
		m_renderer->SubmitDraw(
			cmd.meshId,
			cmd.modelViewMatrix,
			cmd.worldMatrix,
			m_viewMatrix,
			cmd.normalMatrix,
			cmd.appearance
		);
	}
	m_deferredDraws.clear();
    restoreLens();

	return m_renderer->FinalizeFrame();
}

HRESULT Direct3DRMViewportImpl::Render(IDirect3DRMFrame* rootFrame)
{
	if (!m_renderer) {
		return DDERR_GENERIC;
	}
	m_rootFrame = rootFrame;
	return RenderScene();
}

HRESULT Direct3DRMViewportImpl::ForceUpdate(int x, int y, int w, int h)
{
	return DD_OK;
}

HRESULT Direct3DRMViewportImpl::Clear()
{
	if (!m_renderer) {
		return DDERR_GENERIC;
	}

	uint8_t r = (m_backgroundColor >> 16) & 0xFF;
	uint8_t g = (m_backgroundColor >> 8) & 0xFF;
	uint8_t b = m_backgroundColor & 0xFF;
	m_renderer->Clear(r / 255.0f, g / 255.0f, b / 255.0f);

	return DD_OK;
}

HRESULT Direct3DRMViewportImpl::SetCamera(IDirect3DRMFrame* camera)
{
	if (camera) {
		camera->AddRef();
	}
	if (m_camera) {
		m_camera->Release();
	}
	m_camera = camera;
	return DD_OK;
}

HRESULT Direct3DRMViewportImpl::GetCamera(IDirect3DRMFrame** camera)
{
	if (m_camera) {
		m_camera->AddRef();
	}
	*camera = m_camera;
	return DD_OK;
}

HRESULT Direct3DRMViewportImpl::SetProjection(D3DRMPROJECTIONTYPE type)
{
	return DD_OK;
}

D3DRMPROJECTIONTYPE Direct3DRMViewportImpl::GetProjection()
{
	return D3DRMPROJECTIONTYPE::PERSPECTIVE;
}

HRESULT Direct3DRMViewportImpl::SetFront(D3DVALUE z)
{
	m_front = z;
	UpdateProjectionMatrix();
	return DD_OK;
}

D3DVALUE Direct3DRMViewportImpl::GetFront()
{
	return m_front;
}

HRESULT Direct3DRMViewportImpl::SetBack(D3DVALUE z)
{
	m_back = z;
	UpdateProjectionMatrix();
	return DD_OK;
}

D3DVALUE Direct3DRMViewportImpl::GetBack()
{
	return m_back;
}

HRESULT Direct3DRMViewportImpl::SetField(D3DVALUE field)
{
	m_field = field;
	UpdateProjectionMatrix();
	return DD_OK;
}

void Direct3DRMViewportImpl::UpdateProjectionMatrix()
{
	float virtualAspect = (float) m_virtualWidth / (float) m_virtualHeight;
	float windowAspect = (float) m_renderer->GetWidth() / (float) m_renderer->GetHeight();

	float base_f = m_front / m_field;
	float f_v = base_f * virtualAspect;
	float f_h = base_f;
	if (windowAspect >= virtualAspect) {
		f_h *= virtualAspect / windowAspect;
	}
	else {
		f_v *= windowAspect / virtualAspect;
	}

	float depth = m_back - m_front;

	D3DRMMATRIX4D projection = {
		{f_h, 0, 0, 0},
		{0, f_v, 0, 0},
		{0, 0, m_back / depth, 1},
		{0, 0, (-m_front * m_back) / depth, 0},
	};
	memcpy(m_projectionMatrix, projection, sizeof(D3DRMMATRIX4D));

	m_renderer->SetProjection(projection, m_front, m_back);

	D3DRMMATRIX4D inverseProjectionMatrix = {
		{1.0f / f_h, 0, 0, 0},
		{0, 1.0f / f_v, 0, 0},
		{0, 0, 0, depth / (-m_front * m_back)},
		{0, 0, 1, -(m_back / depth) * depth / (-m_front * m_back)},
	};
	memcpy(m_inverseProjectionMatrix, inverseProjectionMatrix, sizeof(D3DRMMATRIX4D));
}

D3DVALUE Direct3DRMViewportImpl::GetField()
{
	return m_field;
}

inline float FromNDC(float ndcCoord, float dim)
{
	return (ndcCoord * 0.5f + 0.5f) * dim;
}

inline void MultiplyMatrixVec4(D3DRMVECTOR4D& out, const D3DRMMATRIX4D& mat, const D3DRMVECTOR4D& vec)
{
	out.x = mat[0][0] * vec.x + mat[1][0] * vec.y + mat[2][0] * vec.z + mat[3][0] * vec.w;
	out.y = mat[0][1] * vec.x + mat[1][1] * vec.y + mat[2][1] * vec.z + mat[3][1] * vec.w;
	out.z = mat[0][2] * vec.x + mat[1][2] * vec.y + mat[2][2] * vec.z + mat[3][2] * vec.w;
	out.w = mat[0][3] * vec.x + mat[1][3] * vec.y + mat[2][3] * vec.z + mat[3][3] * vec.w;
}

HRESULT Direct3DRMViewportImpl::Transform(D3DRMVECTOR4D* screen, D3DVECTOR* world)
{
	D3DRMVECTOR4D worldVec = {world->x, world->y, world->z, 1.0f};
	D3DRMVECTOR4D viewVec, projVec;

	MultiplyMatrixVec4(viewVec, m_viewMatrix, worldVec);
	MultiplyMatrixVec4(projVec, m_projectionMatrix, viewVec);

	*screen = projVec;

	float invW = 1.0f / projVec.w;
	float ndcX = projVec.x * invW;
	float ndcY = projVec.y * invW;

	screen->x = FromNDC(ndcX, m_virtualWidth);
	screen->y = FromNDC(-ndcY, m_virtualHeight); // Y-flip

	// Undo perspective divide for screen-space coords
	screen->x *= projVec.z;
	screen->y *= projVec.w;

	return DD_OK;
}

HRESULT Direct3DRMViewportImpl::InverseTransform(D3DVECTOR* world, D3DRMVECTOR4D* screen)
{
	// Convert to screen coordinates
	float screenX = screen->x / screen->z;
	float screenY = screen->y / screen->w;

	// Convert screen coordinates to NDC
	float ndcX = screenX / m_virtualWidth * 2.0f - 1.0f;
	float ndcY = 1.0f - (screenY / m_virtualHeight) * 2.0f;

	D3DRMVECTOR4D clipVec = {ndcX * screen->w, ndcY * screen->w, screen->z, screen->w};

	D3DRMVECTOR4D viewVec;
	MultiplyMatrixVec4(viewVec, m_inverseProjectionMatrix, clipVec);

	D3DRMMATRIX4D inverseViewMatrix;
	D3DRMMatrixInvertOrthogonal(inverseViewMatrix, m_viewMatrix);

	D3DRMVECTOR4D worldVec;
	MultiplyMatrixVec4(worldVec, inverseViewMatrix, viewVec);

	// Perspective divide
	if (worldVec.w != 0.0f) {
		world->x = worldVec.x / worldVec.w;
		world->y = worldVec.y / worldVec.w;
		world->z = worldVec.z / worldVec.w;
	}
	else {
		world->x = worldVec.x;
		world->y = worldVec.y;
		world->z = worldVec.z;
	}

	return DD_OK;
}

struct Ray {
	D3DVECTOR origin;
	D3DVECTOR direction;
};

// Ray-box intersection: slab method
bool RayIntersectsBox(const Ray& ray, const D3DRMBOX& box, float& outT)
{
	float tmin = -FLT_MAX;
	float tmax = FLT_MAX;

	for (int i = 0; i < 3; ++i) {
		float origin = (&ray.origin.x)[i];
		float dir = (&ray.direction.x)[i];
		float minB = (&box.min.x)[i];
		float maxB = (&box.max.x)[i];

		if (fabs(dir) < 1e-6f) {
			if (origin < minB || origin > maxB) {
				return false;
			}
		}
		else {
			float invD = 1.0f / dir;
			float t1 = (minB - origin) * invD;
			float t2 = (maxB - origin) * invD;
			if (t1 > t2) {
				std::swap(t1, t2);
			}
			if (t1 > tmin) {
				tmin = t1;
			}
			if (t2 < tmax) {
				tmax = t2;
			}
			if (tmin > tmax) {
				return false;
			}
			if (tmax < 0) {
				return false;
			}
		}
	}

	outT = tmin >= 0 ? tmin : tmax; // closest positive hit
	return true;
}

// Convert screen (x,y) in viewport to picking ray in world space
Ray BuildPickingRay(
	float x,
	float y,
	int width,
	int height,
	const D3DRMMATRIX4D& view,
	float front,
	float field,
	float aspect
)
{
	float nx = (2.0f * x) / width - 1.0f;
	float ny = 1.0f - (2.0f * y) / height;

	float f = front / field;

	// Ray in view space at near plane:
	D3DVECTOR rayDirView = {nx / f, ny / (f * aspect), 1.0f};

	// RenderScene adds free-look and track pitch after reading the camera frame.
	// Invert that same view so the hit test follows the picture, including
	// when aiming above or below the horizon. Input is already in 640x480
	// logical coordinates, so don't apply the widescreen offset twice.
	D3DRMMATRIX4D cameraWorld;
	D3DRMMatrixInvertOrthogonal(cameraWorld, view);

	// Transform ray origin (camera position) and direction to world space
	D3DVECTOR rayOriginWorld = {cameraWorld[3][0], cameraWorld[3][1], cameraWorld[3][2]};
	// Multiply direction by rotation part of matrix only (3x3 upper-left)
	D3DVECTOR rayDirWorld = {
		rayDirView.x * cameraWorld[0][0] + rayDirView.y * cameraWorld[1][0] + rayDirView.z * cameraWorld[2][0],
		rayDirView.x * cameraWorld[0][1] + rayDirView.y * cameraWorld[1][1] + rayDirView.z * cameraWorld[2][1],
		rayDirView.x * cameraWorld[0][2] + rayDirView.y * cameraWorld[1][2] + rayDirView.z * cameraWorld[2][2]
	};

	return Ray{rayOriginWorld, Normalize(rayDirWorld)};
}

bool RayIntersectsTriangle(
	const Ray& ray,
	const D3DVECTOR& v0,
	const D3DVECTOR& v1,
	const D3DVECTOR& v2,
	float& outDist
)
{
	const float EPSILON = 1e-6f;
	D3DVECTOR edge1 = {v1.x - v0.x, v1.y - v0.y, v1.z - v0.z};
	D3DVECTOR edge2 = {v2.x - v0.x, v2.y - v0.y, v2.z - v0.z};

	D3DVECTOR h = CrossProduct(ray.direction, edge2);
	float a = DotProduct(edge1, h);
	if (fabs(a) < EPSILON) {
		return false;
	}

	float f = 1.0f / a;
	D3DVECTOR s = {ray.origin.x - v0.x, ray.origin.y - v0.y, ray.origin.z - v0.z};
	float u = f * DotProduct(s, h);
	if (u < 0.0f || u > 1.0f) {
		return false;
	}

	D3DVECTOR q = CrossProduct(s, edge1);
	float v = f * DotProduct(ray.direction, q);
	if (v < 0.0f || u + v > 1.0f) {
		return false;
	}

	float t = f * DotProduct(edge2, q);
	if (t > EPSILON) {
		outDist = t;
		return true;
	}
	return false;
}

bool RayIntersectsMeshTriangles(
	const Ray& ray,
	Direct3DRMMeshImpl& mesh,
	const D3DRMMATRIX4D& worldMatrix,
	float& outDistance
)
{
	DWORD groupCount = mesh.GetGroupCount();
	bool hit = false;
	for (DWORD gi = 0; gi < groupCount; ++gi) {
		const MeshGroup& meshGroup = mesh.GetGroup(gi);

		// Iterate over each face and do ray-triangle tests
		for (DWORD fi = 0; fi < meshGroup.indices.size(); fi += 3) {
			DWORD i0 = meshGroup.indices[fi + 0];
			DWORD i1 = meshGroup.indices[fi + 1];
			DWORD i2 = meshGroup.indices[fi + 2];

			// Transform vertices to world space
			D3DVECTOR tri[3];
			for (int j = 0; j < 3; ++j) {
				const D3DVECTOR& v = meshGroup.vertices[(j == 0 ? i0 : (j == 1 ? i1 : i2))].position;
				tri[j] = TransformPoint(v, worldMatrix);
			}

			float dist;
			// A mesh can have a rear face before its front face in index order.
			if (RayIntersectsTriangle(ray, tri[0], tri[1], tri[2], dist) && dist < outDistance) {
				outDistance = dist;
				hit = true;
			}
		}
	}
	return hit;
}

inline D3DVECTOR TransformVector(const D3DRMMATRIX4D& mat, const D3DVECTOR& vec)
{
	return {
		vec.x * mat[0][0] + vec.y * mat[1][0] + vec.z * mat[2][0] + mat[3][0],
		vec.x * mat[0][1] + vec.y * mat[1][1] + vec.z * mat[2][1] + mat[3][1],
		vec.x * mat[0][2] + vec.y * mat[1][2] + vec.z * mat[2][2] + mat[3][2]
	};
}

D3DRMBOX ComputeTransformedAABB(const D3DRMBOX& box, const D3DRMMATRIX4D& mat)
{
	D3DVECTOR corners[8] = {
		{box.min.x, box.min.y, box.min.z},
		{box.min.x, box.min.y, box.max.z},
		{box.min.x, box.max.y, box.min.z},
		{box.min.x, box.max.y, box.max.z},
		{box.max.x, box.min.y, box.min.z},
		{box.max.x, box.min.y, box.max.z},
		{box.max.x, box.max.y, box.min.z},
		{box.max.x, box.max.y, box.max.z}
	};

	D3DVECTOR transformed = TransformVector(mat, corners[0]);
	D3DRMBOX worldBox = {transformed, transformed};

	for (int i = 1; i < 8; ++i) {
		D3DVECTOR v = TransformVector(mat, corners[i]);
		worldBox.min.x = std::min(worldBox.min.x, v.x);
		worldBox.min.y = std::min(worldBox.min.y, v.y);
		worldBox.min.z = std::min(worldBox.min.z, v.z);
		worldBox.max.x = std::max(worldBox.max.x, v.x);
		worldBox.max.y = std::max(worldBox.max.y, v.y);
		worldBox.max.z = std::max(worldBox.max.z, v.z);
	}
	return worldBox;
}

HRESULT Direct3DRMViewportImpl::Pick(float x, float y, LPDIRECT3DRMPICKEDARRAY* pickedArray)
{
	if (!m_rootFrame) {
		return DDERR_GENERIC;
	}

	std::vector<PickRecord> hits;

	Ray pickRay = BuildPickingRay(
		x,
		y,
		m_virtualWidth,
		m_virtualHeight,
		m_viewMatrix,
		m_front,
		m_field,
		(float) m_virtualWidth / (float) m_virtualHeight
	);

	std::function<void(IDirect3DRMFrame*, std::vector<IDirect3DRMFrame*>&)> recurse;
	recurse = [&](IDirect3DRMFrame* frame, std::vector<IDirect3DRMFrame*>& path) {
		path.push_back(frame);

		IDirect3DRMVisualArray* visuals = nullptr;
		frame->GetVisuals(&visuals);
		DWORD count = visuals->GetSize();
		for (DWORD i = 0; i < count; ++i) {
			IDirect3DRMVisual* visual = nullptr;
			visuals->GetElement(i, &visual);

			IDirect3DRMFrame* subFrame = nullptr;
			visual->QueryInterface(IID_IDirect3DRMFrame, (void**) &subFrame);
			if (subFrame) {
				recurse(subFrame, path);
				subFrame->Release();
				visual->Release();
				continue;
			}

			Direct3DRMMeshImpl* mesh = nullptr;
			visual->QueryInterface(IID_IDirect3DRMMesh, (void**) &mesh);
			if (mesh) {
				D3DRMBOX box;
				mesh->GetBox(&box);
				// Transform box corners to world space
				D3DRMMATRIX4D worldMatrix;
				ComputeFrameWorldMatrix(frame, worldMatrix);
				D3DRMBOX worldBox = ComputeTransformedAABB(box, worldMatrix);

				float boxDist = FLT_MAX;

				// Check box first as an optimization
				if (RayIntersectsBox(pickRay, worldBox, boxDist)) {
					float meshDist = FLT_MAX;

					if (RayIntersectsMeshTriangles(pickRay, *mesh, worldMatrix, meshDist)) {
						auto* arr = new Direct3DRMFrameArrayImpl();
						for (IDirect3DRMFrame* f : path) {
							arr->AddElement(f);
						}

						PickRecord rec = {visual, arr, {meshDist}};
						hits.push_back(rec);
					}
				}
				mesh->Release();
			}
			visual->Release();
		}
		visuals->Release();
		path.pop_back(); // Pop after recursion
	};

	std::vector<IDirect3DRMFrame*> framePath;
	recurse(m_rootFrame, framePath);

	std::sort(hits.begin(), hits.end(), [](const PickRecord& a, const PickRecord& b) {
		return a.desc.dist < b.desc.dist;
	});

	*pickedArray = new Direct3DRMPickedArrayImpl(hits.data(), hits.size());
	for (PickRecord& hit : hits) {
		hit.frameArray->Release();
	}

	return D3DRM_OK;
}

void Direct3DRMViewportImpl::CloseDevice()
{
	m_renderer = nullptr;
}
