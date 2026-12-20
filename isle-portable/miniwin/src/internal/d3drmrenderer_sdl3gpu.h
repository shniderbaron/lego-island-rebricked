#pragma once

#include "d3drmrenderer.h"
#include "d3drmtexture_impl.h"
#include "ddraw_impl.h"
#include "ddsurface_impl.h"

#include <SDL3/SDL.h>
#include <vector>
#include <miniwin/TownTraffic.h>

DEFINE_GUID(SDL3_GPU_GUID, 0x682656F3, 0x0000, 0x0000, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x01);

typedef struct {
	D3DRMMATRIX4D projection;
	D3DRMMATRIX4D worldViewMatrix;
	D3DRMMATRIX4D normalMatrix;
} ViewportUniforms;
static_assert(sizeof(ViewportUniforms) % 16 == 0);
static_assert(sizeof(ViewportUniforms) == 192);

struct FragmentShadingData {
	SceneLight lights[3];
	int lightCount;
	float shininess;
	SDL_Color color;
	int useTexture;
    D3DRMMATRIX4D view;
    float sky[4];
    D3DRMMATRIX4D sun;
    float params[4]; // material, time, outdoor, shadow
    float lens[4];
    D3DRMMATRIX4D camera;
    float sunlight[4],skyTime[4], vehicleBeams[14][4];
    float flames[8][4], blockers[8][4], spirits[18][4];
    float windows[8][4], crypt[4];
    D3DRMMATRIX4D sources[3];
};
static_assert(sizeof(FragmentShadingData) % 16 == 0);
static_assert(sizeof(FragmentShadingData) == 1536);

struct SDL3TextureCache {
	Direct3DRMTextureImpl* texture;
	Uint32 version;
	SDL_GPUTexture* gpuTexture;
};

struct SDL3MeshCache {
	const MeshGroup* meshGroup;
	int version;
	SDL_GPUBuffer* vertexBuffer;
	SDL_GPUBuffer* indexBuffer;
	size_t indexCount;
};

class Direct3DRMSDL3GPURenderer : public Direct3DRMRenderer {
public:
	static Direct3DRMRenderer* Create(DWORD width, DWORD height, DWORD samples, float aniso);
	~Direct3DRMSDL3GPURenderer() override;
	void PushLights(const SceneLight* vertices, size_t count) override;
	Uint32 GetTextureId(IDirect3DRMTexture* texture, bool isUI, float scaleX, float scaleY) override;
	Uint32 GetMeshId(IDirect3DRMMesh* mesh, const MeshGroup* meshGroup) override;
	void SetProjection(const D3DRMMATRIX4D& projection, D3DVALUE front, D3DVALUE back) override;
	void SetFrustumPlanes(const Plane* frustumPlanes) override;
	bool BeginSun(const D3DRMMATRIX4D&) override;
    void EndSun() override;
    void DrawScenery(const D3DRMMATRIX4D&) override;
    HRESULT BeginFrame() override;
	void EnableTransparency() override;
	void SubmitDraw(
		DWORD meshId,
		const D3DRMMATRIX4D& modelViewMatrix,
		const D3DRMMATRIX4D& worldMatrix,
		const D3DRMMATRIX4D& viewMatrix,
		const Matrix3x3& normalMatrix,
		const Appearance& appearance
	) override;
	HRESULT FinalizeFrame() override;
	void Resize(int width, int height, const ViewportTransform& viewportTransform) override;
	void Clear(float r, float g, float b) override;
	void Flip() override;
	void Draw2DImage(Uint32 textureId, const SDL_Rect& srcRect, const SDL_Rect& dstRect, FColor color) override;
	void Download(SDL_Surface* target, const SDL_Rect& rect) override;
	void SetDither(bool dither) override;

private:
	Direct3DRMSDL3GPURenderer(
		DWORD width,
		DWORD height,
		SDL_GPUDevice* device,
		SDL_GPUGraphicsPipeline* opaquePipeline,
		SDL_GPUGraphicsPipeline* transparentPipeline,
		SDL_GPUGraphicsPipeline* uiPipeline,
		SDL_GPUSampler* sampler,
		SDL_GPUSampler* uiSampler,
		SDL_GPUTransferBuffer* uploadBuffer,
		int uploadBufferSize, SDL_GPUSampleCount samples
	);
	void StartRenderPass(float r, float g, float b, bool clear);
	void WaitForPendingUpload();
	void AddTextureDestroyCallback(Uint32 id, IDirect3DRMTexture* texture);
	SDL_GPUTransferBuffer* GetUploadBuffer(size_t size);
	SDL_GPUTexture* CreateTextureFromSurface(SDL_Surface* surface, bool world = false);
	void AddMeshDestroyCallback(Uint32 id, IDirect3DRMMesh* mesh);
	SDL3MeshCache UploadMesh(const MeshGroup& meshGroup);

	bool outside=false,inSun=false,drawIsland=false,loadedScenery=false;
    SDL_GPUGraphicsPipeline* sunPipeline=nullptr;
    SDL_GPUGraphicsPipeline* signalPipeline=nullptr;
    SDL_GPUTexture* brandPlate=nullptr;
    MeshGroup mold[2];
    SDL3MeshCache moldCache[2]{};
    float guideAlpha=0,guideLens[2]{};
    Uint64 guideTick=0;
    void InitSignal();
    void RenderSignal(float logoTime);
    SDL_GPUTexture* sunMap=nullptr;
    SDL_GPUSampler* sunSampler=nullptr;
    SDL_GPUTexture* coastMap=nullptr;
    struct Detail { MeshGroup mesh; unsigned slot; Appearance app{}; float x,z,r; };
    std::vector<Detail> detail;
    struct ActorPart { MeshGroup mesh; unsigned slot; Appearance app{}; };
    struct ActorTrack {
        unsigned mode,first,count,frames;
        float start,end;
        float reach=0.f;
        std::vector<float> poses;
    };
    std::vector<ActorPart> parts;
    std::vector<ActorTrack> tracks;
    std::vector<unsigned> castTextures;
    unsigned octanWide=~0u, octanSquare=~0u;
    float crossingTime[4]={0,3,7,12};
    float previousCastTime=-1.f;
    bool crossingBusy[4]={};
    Town::Fleet town;
    SDL_AudioStream* brakeStream=nullptr;
    void TickTraffic(float,const D3DRMMATRIX4D&);
    bool TrafficModel(const ActorTrack&,D3DRMMATRIX4D&);
    void ObserveTraffic(float,float);
    struct WakeTrail {
        float x=0,z=0,last=-1,remainder=0;
        unsigned id=0;
    } watercraft[16]{};
    struct Splash {
        float born=-10,x=0,z=0,dx=0,dz=0,scale=0,side=0;
    } spray[192]{};
    unsigned nextSplash=0;
    void ObserveWake(const char*,const D3DRMMATRIX4D&);
    void DrawWakes(const D3DRMMATRIX4D&,float);
    void LoadCast();
    void PilotView(int deck);
    int paintedRoom=0, lastRoom=0, latchedKey=0, latchedCell=0;
    D3DRMMATRIX4D previewLens{};
    Uint64 roomTick=0, releaseAt=0;
    bool heldKey=false;
    float hoverAmount[428]{},pressAmount[428]{};
    bool RoomView(int set,SDL_GPUTexture* plate,const SDL_Rect& rect);
    void Solar(const D3DRMMATRIX4D& cam);
    int panel=0,flightLights=0,previousCourse=0;
    float dashProgress[3]={},dashLid=0.f,tireAngle=0.f;
    Uint32 thrownActors[2][2]{};
    bool bikeSubmitted[2]{}, bikeLocated=false;
    bool roadReady=false;
    float bikePosition[3]{}, bikeAngle=0.f;
    bool DrawBicycle(const D3DRMMATRIX4D& world,const D3DRMMATRIX4D& view);
    bool parkedMotoSubmitted[2]{};
    bool DrawParkedMotorcycle(const D3DRMMATRIX4D& world,const D3DRMMATRIX4D& view);
    float stick=0,thrust=0,press=0,phase=0;
    unsigned nativeBeams=0;
    float rideRoll=0.f;
    Uint64 pilotTick=0;
    void DrawCast(const D3DRMMATRIX4D&,bool);
    bool onCourse=false;
    void CastleLights();
    void DrawFortress(const D3DRMMATRIX4D&);
    void LoadScenery();
    MeshGroup m_uiMesh;
	SDL3MeshCache m_uiMeshCache;
	D3DVALUE m_front;
	D3DVALUE m_back;
	ViewportUniforms m_uniforms{};
	FragmentShadingData m_fragmentShadingData{};
	D3DDEVICEDESC m_desc;
	D3DRMMATRIX4D m_projection;
	std::vector<SDL3TextureCache> m_textures;
	std::vector<SDL3MeshCache> m_meshs;
	SDL_GPUDevice* m_device;
	SDL_GPUGraphicsPipeline* m_opaquePipeline;
	SDL_GPUGraphicsPipeline* m_transparentPipeline;
	SDL_GPUGraphicsPipeline* m_uiPipeline;
	SDL_GPUTexture* m_transferTexture = nullptr;
	SDL_GPUTexture* m_depthTexture = nullptr;
    SDL_GPUTexture* m_msColor = nullptr;
    SDL_GPUSampleCount m_samples;
	SDL_GPUTexture* m_dummyTexture;
	int m_uploadBufferSize;
	SDL_GPUTransferBuffer* m_uploadBuffer;
	SDL_GPUTransferBuffer* m_downloadBuffer = nullptr;
	SDL_GPUBuffer* m_vertexBuffer = nullptr;
	SDL_GPUSampler* m_sampler;
	SDL_GPUSampler* m_uiSampler;
	SDL_GPUCommandBuffer* m_cmdbuf = nullptr;
	SDL_GPURenderPass* m_renderPass = nullptr;
	SDL_GPUFence* m_uploadFence = nullptr;
};

inline static void Direct3DRMSDL3GPU_EnumDevice(LPD3DENUMDEVICESCALLBACK cb, void* ctx)
{
#ifdef SDL_PLATFORM_ANDROID
	// [library:3d]
	// On Android, SDL binds an EGLSurface to the window's ANativeWindow as soon as the window is
	// created with SDL_WINDOW_OPENGL. vkCreateAndroidSurfaceKHR then fails with
	// VK_ERROR_NATIVE_WINDOW_IN_USE_KHR for that same window, so SDL_ClaimWindowForGPUDevice() can
	// never succeed. Do not advertise a device we would not be able to render into: the game picks
	// the first enumerated device it considers usable and does not fall back to another one.
	if (!DDWindow || (SDL_GetWindowFlags(DDWindow) & SDL_WINDOW_OPENGL)) {
		return;
	}
#endif

	SDL_GPUDevice* device = SDL_CreateGPUDevice(
		SDL_GPU_SHADERFORMAT_SPIRV | SDL_GPU_SHADERFORMAT_DXBC | SDL_GPU_SHADERFORMAT_DXIL | SDL_GPU_SHADERFORMAT_MSL,
		false,
		nullptr
	);
	if (!device) {
		return;
	}
	SDL_DestroyGPUDevice(device);

	D3DDEVICEDESC halDesc = {};
	halDesc.dcmColorModel = D3DCOLOR_RGB;
	halDesc.dwFlags = D3DDD_DEVICEZBUFFERBITDEPTH;
	halDesc.dwDeviceZBufferBitDepth = DDBD_32;
	halDesc.dwDeviceRenderBitDepth = DDBD_32;
	halDesc.dpcTriCaps.dwTextureCaps = D3DPTEXTURECAPS_PERSPECTIVE;
	halDesc.dpcTriCaps.dwShadeCaps = D3DPSHADECAPS_ALPHAFLATBLEND;
	halDesc.dpcTriCaps.dwTextureFilterCaps = D3DPTFILTERCAPS_LINEAR;

	D3DDEVICEDESC helDesc = {};

	EnumDevice(cb, ctx, "SDL3 GPU HAL", &halDesc, &helDesc, SDL3_GPU_GUID);
}
