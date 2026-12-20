#include "ShaderIndex.h"
#include "d3drmrenderer.h"
#include "d3drmrenderer_sdl3gpu.h"
#include "ddraw_impl.h"
#include "mathutils.h"
#include "meshutils.h"
#include "miniwin.h"
#include <miniwin/RoomControls.h>

#include <SDL3/SDL.h>
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstddef>
#include "SunPS.h"
#include "SignalVS.h"
#include "SignalPS.h"
#include <string>
#include <cstring>

struct ScopedSurface {
	SDL_Surface* ptr = nullptr;
	~ScopedSurface()
	{
		if (ptr) {
			SDL_DestroySurface(ptr);
		}
	}
	void release() { ptr = nullptr; }
};

struct ScopedTexture {
	SDL_GPUDevice* dev;
	SDL_GPUTexture* ptr = nullptr;
	~ScopedTexture()
	{
		if (ptr) {
			SDL_ReleaseGPUTexture(dev, ptr);
		}
	}
	void release() { ptr = nullptr; }
};

struct ScopedTransferBuffer {
	SDL_GPUDevice* dev;
	SDL_GPUTransferBuffer* ptr = nullptr;
	~ScopedTransferBuffer()
	{
		if (ptr) {
			SDL_ReleaseGPUTransferBuffer(dev, ptr);
		}
	}
	void release() { ptr = nullptr; }
};

struct ScopedDevice {
	SDL_GPUDevice* ptr = nullptr;
	~ScopedDevice()
	{
		if (ptr) {
			SDL_DestroyGPUDevice(ptr);
		}
	}
	void release() { ptr = nullptr; }
};

struct ScopedPipeline {
	SDL_GPUDevice* dev;
	SDL_GPUGraphicsPipeline* ptr = nullptr;
	~ScopedPipeline()
	{
		if (ptr) {
			SDL_ReleaseGPUGraphicsPipeline(dev, ptr);
		}
	}
	void release() { ptr = nullptr; }
};

struct ScopedSampler {
	SDL_GPUDevice* dev;
	SDL_GPUSampler* ptr = nullptr;
	~ScopedSampler()
	{
		if (ptr) {
			SDL_ReleaseGPUSampler(dev, ptr);
		}
	}
	void release() { ptr = nullptr; }
};

struct ScopedShader {
	SDL_GPUDevice* dev;
	SDL_GPUShader* ptr = nullptr;
	~ScopedShader()
	{
		if (ptr) {
			SDL_ReleaseGPUShader(dev, ptr);
		}
	}
	void release() { ptr = nullptr; }
};

static SDL_GPUGraphicsPipeline* InitializeGraphicsPipeline(
	SDL_GPUDevice* device,
	SDL_Window* window,
	bool depthTest,
	bool depthWrite, SDL_GPUSampleCount samples, bool sun=false, bool signal=false
)
{
	const SDL_GPUShaderCreateInfo* vertexCreateInfo = GetVertexShaderCode(VertexShaderId::PositionColor, device);
	if (!vertexCreateInfo) {
		return nullptr;
	}
	auto vertexConfig=*vertexCreateInfo;
    if(signal){
        vertexConfig.code=SignalVS;
        vertexConfig.code_size=sizeof(SignalVS);
        vertexConfig.num_uniform_buffers=1;
    }
	ScopedShader vertexShader{device, SDL_CreateGPUShader(device, &vertexConfig)};
	if (!vertexShader.ptr) {
		return nullptr;
	}

	const SDL_GPUShaderCreateInfo* fragmentCreateInfo = GetFragmentShaderCode(FragmentShaderId::SolidColor, device);
	if (!fragmentCreateInfo) {
		return nullptr;
	}
	auto config=*fragmentCreateInfo;
    if(sun){
        config.code=SunPS;
        config.code_size=sizeof(SunPS);
        config.num_samplers=config.num_uniform_buffers=0;
    } else if(signal){
        config.code=SignalPS;
        config.code_size=sizeof(SignalPS);
        config.num_samplers=config.num_uniform_buffers=1;
    } else config.num_samplers=2;
    ScopedShader fragmentShader{device, SDL_CreateGPUShader(device, &config)};
	if (!fragmentShader.ptr) {
		return nullptr;
	}

	SDL_GPUVertexBufferDescription vertexBufferDescs[1] = {};
	vertexBufferDescs[0].slot = 0;
	vertexBufferDescs[0].pitch = sizeof(D3DRMVERTEX);
	vertexBufferDescs[0].input_rate = SDL_GPU_VERTEXINPUTRATE_VERTEX;

	SDL_GPUVertexAttribute vertexAttrs[3] = {};
	vertexAttrs[0].location = 0;
	vertexAttrs[0].buffer_slot = 0;
	vertexAttrs[0].format = SDL_GPU_VERTEXELEMENTFORMAT_FLOAT3;
	vertexAttrs[0].offset = offsetof(D3DRMVERTEX, position);

	vertexAttrs[1].location = 1;
	vertexAttrs[1].buffer_slot = 0;
	vertexAttrs[1].format = SDL_GPU_VERTEXELEMENTFORMAT_FLOAT3;
	vertexAttrs[1].offset = offsetof(D3DRMVERTEX, normal);

	vertexAttrs[2].location = 2;
	vertexAttrs[2].buffer_slot = 0;
	vertexAttrs[2].format = SDL_GPU_VERTEXELEMENTFORMAT_FLOAT2;
	vertexAttrs[2].offset = offsetof(D3DRMVERTEX, texCoord);

	SDL_GPUVertexInputState vertexInputState = {};
	vertexInputState.vertex_buffer_descriptions = vertexBufferDescs;
	vertexInputState.num_vertex_buffers = SDL_arraysize(vertexBufferDescs);
	vertexInputState.vertex_attributes = vertexAttrs;
	vertexInputState.num_vertex_attributes = SDL_arraysize(vertexAttrs);

	SDL_GPUColorTargetDescription colorTargets = {};
	colorTargets.format = SDL_GetGPUSwapchainTextureFormat(device, window);
	if (depthTest && depthWrite) {
		colorTargets.blend_state.enable_blend = false;
	}
	else {
		colorTargets.blend_state.enable_blend = true;
		colorTargets.blend_state.src_color_blendfactor = SDL_GPU_BLENDFACTOR_SRC_ALPHA;
		colorTargets.blend_state.dst_color_blendfactor = SDL_GPU_BLENDFACTOR_ONE_MINUS_SRC_ALPHA;
		colorTargets.blend_state.color_blend_op = SDL_GPU_BLENDOP_ADD;
		colorTargets.blend_state.src_alpha_blendfactor = SDL_GPU_BLENDFACTOR_ONE;
		colorTargets.blend_state.dst_alpha_blendfactor = SDL_GPU_BLENDFACTOR_ZERO;
		colorTargets.blend_state.alpha_blend_op = SDL_GPU_BLENDOP_ADD;
		colorTargets.blend_state.enable_color_write_mask = false;
	}

	SDL_GPURasterizerState rasterizerState = {};
	rasterizerState.fill_mode = SDL_GPU_FILLMODE_FILL;
	rasterizerState.cull_mode = SDL_GPU_CULLMODE_BACK;
	rasterizerState.front_face = SDL_GPU_FRONTFACE_CLOCKWISE;
	rasterizerState.enable_depth_clip = true;

	SDL_GPUGraphicsPipelineCreateInfo pipelineCreateInfo = {};
	pipelineCreateInfo.multisample_state.sample_count = samples;
    pipelineCreateInfo.vertex_shader = vertexShader.ptr;
	pipelineCreateInfo.fragment_shader = fragmentShader.ptr;
	pipelineCreateInfo.vertex_input_state = vertexInputState;
	pipelineCreateInfo.primitive_type = SDL_GPU_PRIMITIVETYPE_TRIANGLELIST;
	pipelineCreateInfo.rasterizer_state = rasterizerState;
	pipelineCreateInfo.depth_stencil_state.compare_op = SDL_GPU_COMPAREOP_GREATER;
	pipelineCreateInfo.depth_stencil_state.write_mask = 0xff;
	pipelineCreateInfo.depth_stencil_state.enable_depth_test = depthTest;
	pipelineCreateInfo.depth_stencil_state.enable_depth_write = depthWrite;
	pipelineCreateInfo.depth_stencil_state.enable_stencil_test = false;
	pipelineCreateInfo.target_info.color_target_descriptions = &colorTargets;
	pipelineCreateInfo.target_info.num_color_targets = 1;
	pipelineCreateInfo.target_info.depth_stencil_format = SDL_GPU_TEXTUREFORMAT_D32_FLOAT;
	pipelineCreateInfo.target_info.has_depth_stencil_target = true;

	if(signal){
        pipelineCreateInfo.rasterizer_state.cull_mode=SDL_GPU_CULLMODE_NONE;
        pipelineCreateInfo.depth_stencil_state.enable_depth_write=true;
    }
    if(sun) {
        pipelineCreateInfo.rasterizer_state.cull_mode=SDL_GPU_CULLMODE_NONE;
        pipelineCreateInfo.target_info.color_target_descriptions=nullptr;
        pipelineCreateInfo.target_info.num_color_targets=0;
    }
    return SDL_CreateGPUGraphicsPipeline(device, &pipelineCreateInfo);
}

Direct3DRMRenderer* Direct3DRMSDL3GPURenderer::Create(DWORD width, DWORD height, DWORD requested, float aniso)
{
	ScopedDevice device{SDL_CreateGPUDevice(
		SDL_GPU_SHADERFORMAT_SPIRV | SDL_GPU_SHADERFORMAT_DXBC | SDL_GPU_SHADERFORMAT_DXIL | SDL_GPU_SHADERFORMAT_MSL,
#ifdef DEBUG
		true,
#else
		false,
#endif
		nullptr
	)};
	if (!device.ptr) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_CreateGPUDevice failed (%s)", SDL_GetError());
		return nullptr;
	}

	if (!DDWindow) {
		SDL_Log("No window handler");
		return nullptr;
	}

	if (!SDL_ClaimWindowForGPUDevice(device.ptr, DDWindow)) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_ClaimWindowForGPUDevice: %s", SDL_GetError());
		return nullptr;
	}

	auto samples = requested >= 8 ? SDL_GPU_SAMPLECOUNT_8 : requested >= 4 ? SDL_GPU_SAMPLECOUNT_4 :
        requested >= 2 ? SDL_GPU_SAMPLECOUNT_2 : SDL_GPU_SAMPLECOUNT_1;
    while (samples != SDL_GPU_SAMPLECOUNT_1 &&
           (!SDL_GPUTextureSupportsSampleCount(device.ptr, SDL_GetGPUSwapchainTextureFormat(device.ptr, DDWindow), samples) ||
            !SDL_GPUTextureSupportsSampleCount(device.ptr, SDL_GPU_TEXTUREFORMAT_D32_FLOAT, samples))) {
        samples = static_cast<SDL_GPUSampleCount>(int(samples)-1);
    }
    SDL_Log("Remastered renderer %s, %dx MSAA, %.1fx anisotropy, DXIL lighting %s",
        SDL_GetGPUDeviceDriver(device.ptr), 1 << int(samples), SDL_clamp(aniso,1.0f,16.0f),
        (SDL_GetGPUShaderFormats(device.ptr)&SDL_GPU_SHADERFORMAT_DXIL) ? "on" : "off");
    ScopedPipeline opaquePipeline{device.ptr, InitializeGraphicsPipeline(device.ptr, DDWindow, true, true, samples)};
	if (!opaquePipeline.ptr) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "InitializeGraphicsPipeline for opaquePipeline");
		return nullptr;
	}

	ScopedPipeline transparentPipeline{device.ptr, InitializeGraphicsPipeline(device.ptr, DDWindow, true, false, samples)};
	if (!transparentPipeline.ptr) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "InitializeGraphicsPipeline for transparentPipeline");
		return nullptr;
	}

	ScopedPipeline uiPipeline{device.ptr, InitializeGraphicsPipeline(device.ptr, DDWindow, false, false, samples)};
	if (!uiPipeline.ptr) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "InitializeGraphicsPipeline for uiPipeline");
		return nullptr;
	}

	// Setup texture CPU-to-GPU transfer
	SDL_GPUTransferBufferCreateInfo uploadBufferInfo = {};
	uploadBufferInfo.usage = SDL_GPU_TRANSFERBUFFERUSAGE_UPLOAD;
	int uploadBufferSize = 640 * 480 * 4; // Largest known game texture
	uploadBufferInfo.size = uploadBufferSize;
	ScopedTransferBuffer uploadBuffer{device.ptr, SDL_CreateGPUTransferBuffer(device.ptr, &uploadBufferInfo)};
	if (!uploadBuffer.ptr) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_CreateGPUTransferBuffer filed for upload buffer (%s)", SDL_GetError());
		return nullptr;
	}

	SDL_GPUSamplerCreateInfo samplerInfo = {};
	samplerInfo.enable_anisotropy = aniso > 1.0f;
    samplerInfo.max_anisotropy = SDL_clamp(aniso, 1.0f, 16.0f);
    samplerInfo.max_lod = 16.0f;
    samplerInfo.mip_lod_bias = -0.20f;
    samplerInfo.min_filter = SDL_GPU_FILTER_LINEAR;
	samplerInfo.mag_filter = SDL_GPU_FILTER_LINEAR;
	samplerInfo.mipmap_mode = SDL_GPU_SAMPLERMIPMAPMODE_LINEAR;
	samplerInfo.address_mode_u = SDL_GPU_SAMPLERADDRESSMODE_REPEAT;
	samplerInfo.address_mode_v = SDL_GPU_SAMPLERADDRESSMODE_REPEAT;
	samplerInfo.address_mode_w = SDL_GPU_SAMPLERADDRESSMODE_REPEAT;
	ScopedSampler sampler{device.ptr, SDL_CreateGPUSampler(device.ptr, &samplerInfo)};
	if (!sampler.ptr) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "Failed to create sampler: %s", SDL_GetError());
		return nullptr;
	}

	SDL_GPUSamplerCreateInfo uiSamplerInfo = {};
	uiSamplerInfo.min_filter = SDL_GPU_FILTER_LINEAR;
	uiSamplerInfo.mag_filter = SDL_GPU_FILTER_LINEAR;
	uiSamplerInfo.mipmap_mode = SDL_GPU_SAMPLERMIPMAPMODE_LINEAR;
	uiSamplerInfo.address_mode_u = SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
	uiSamplerInfo.address_mode_v = SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
	uiSamplerInfo.address_mode_w = SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
	ScopedSampler uiSampler{device.ptr, SDL_CreateGPUSampler(device.ptr, &uiSamplerInfo)};
	if (!uiSampler.ptr) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "Failed to create sampler: %s", SDL_GetError());
		return nullptr;
	}

	auto renderer = new Direct3DRMSDL3GPURenderer(
		width,
		height,
		device.ptr,
		opaquePipeline.ptr,
		transparentPipeline.ptr,
		uiPipeline.ptr,
		sampler.ptr,
		uiSampler.ptr,
		uploadBuffer.ptr,
		uploadBufferSize, samples
	);

	// Release resources so they don't get cleaned up
	device.release();
	opaquePipeline.release();
	transparentPipeline.release();
	uiPipeline.release();
	sampler.release();
	uiSampler.release();
	uploadBuffer.release();

	return renderer;
}

Direct3DRMSDL3GPURenderer::Direct3DRMSDL3GPURenderer(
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
)
	: m_device(device), m_opaquePipeline(opaquePipeline), m_transparentPipeline(transparentPipeline),
	  m_uiPipeline(uiPipeline), m_sampler(sampler), m_uiSampler(uiSampler), m_uploadBuffer(uploadBuffer),
	  m_uploadBufferSize(uploadBufferSize)
{
	m_samples = samples;
    m_width = width;
	m_height = height;
	m_virtualWidth = width;
	m_virtualHeight = height;
	SDL_Surface* dummySurface = SDL_CreateSurface(1, 1, SDL_PIXELFORMAT_RGBA32);
	if (!dummySurface) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "Failed to create surface: %s", SDL_GetError());
		return;
	}
	if (!SDL_LockSurface(dummySurface)) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "Failed to lock surface: %s", SDL_GetError());
		SDL_DestroySurface(dummySurface);
		return;
	}
	((Uint32*) dummySurface->pixels)[0] = 0xFFFFFFFF;
	SDL_UnlockSurface(dummySurface);

	m_dummyTexture = CreateTextureFromSurface(dummySurface);
	if (!m_dummyTexture) {
		SDL_DestroySurface(dummySurface);
		SDL_LogError(LOG_CATEGORY_MINIWIN, "Failed to create surface: %s", SDL_GetError());
		return;
	}
	SDL_DestroySurface(dummySurface);

	ViewportTransform viewportTransform = {1.0f, 0.0f, 0.0f};
	Resize(m_width, m_height, viewportTransform);

	m_uiMesh.vertices = {
		{{0.0f, 0.0f, 0.0f}, {0, 0, -1}, {0.0f, 0.0f}},
		{{1.0f, 0.0f, 0.0f}, {0, 0, -1}, {1.0f, 0.0f}},
		{{1.0f, 1.0f, 0.0f}, {0, 0, -1}, {1.0f, 1.0f}},
		{{0.0f, 1.0f, 0.0f}, {0, 0, -1}, {0.0f, 1.0f}}
	};
	m_uiMesh.indices = {0, 1, 2, 0, 2, 3};
	m_uiMeshCache = UploadMesh(m_uiMesh);
    InitSignal();
    SDL_GPUTextureCreateInfo sm{};
    sm.type=SDL_GPU_TEXTURETYPE_2D;
    sm.format=SDL_GPU_TEXTUREFORMAT_D32_FLOAT;
    sm.usage=SDL_GPU_TEXTUREUSAGE_DEPTH_STENCIL_TARGET|SDL_GPU_TEXTUREUSAGE_SAMPLER;
    sm.width=sm.height=2048;
    sm.layer_count_or_depth=sm.num_levels=1;
    sunMap=SDL_CreateGPUTexture(m_device,&sm);
    SDL_GPUSamplerCreateInfo sci{};
    sci.min_filter=sci.mag_filter=SDL_GPU_FILTER_LINEAR;
    sci.address_mode_u=sci.address_mode_v=sci.address_mode_w=SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
    sci.enable_compare=true;
    sci.compare_op=SDL_GPU_COMPAREOP_GREATER_OR_EQUAL;
    sunSampler=SDL_CreateGPUSampler(m_device,&sci);
    sunPipeline=InitializeGraphicsPipeline(m_device,DDWindow,true,true,SDL_GPU_SAMPLECOUNT_1,true);
    if(!sunPipeline||!sunMap||!sunSampler) SDL_LogError(SDL_LOG_CATEGORY_APPLICATION,"Sun initialization failed: %s",SDL_GetError());
    else {
        SDL_Log("Sun shadows online at 2048 x 2048");
        // Stage geometry and texture uploads before the title music starts.
        LoadScenery();
    }
}

Direct3DRMSDL3GPURenderer::~Direct3DRMSDL3GPURenderer()
{
	assert(m_refCount == 0);
    if(brakeStream)SDL_DestroyAudioStream(brakeStream);
    SDL_SetBooleanProperty(SDL_GetGlobalProperties(),"brand.ready",false);
    for(auto& mesh:moldCache) {
        if(mesh.vertexBuffer)SDL_ReleaseGPUBuffer(m_device,mesh.vertexBuffer);
        if(mesh.indexBuffer)SDL_ReleaseGPUBuffer(m_device,mesh.indexBuffer);
    }
    if(brandPlate)SDL_ReleaseGPUTexture(m_device,brandPlate);
    if(signalPipeline)SDL_ReleaseGPUGraphicsPipeline(m_device,signalPipeline);
    auto global=SDL_GetGlobalProperties();
    if(SDL_GetPointerProperty(global,"town.traffic",nullptr)==&town)
        SDL_ClearProperty(global,"town.traffic");
    if(sunMap) SDL_ReleaseGPUTexture(m_device,sunMap);
    if(sunPipeline) SDL_ReleaseGPUGraphicsPipeline(m_device,sunPipeline);
    if(sunSampler) SDL_ReleaseGPUSampler(m_device,sunSampler);
    if(coastMap) SDL_ReleaseGPUTexture(m_device,coastMap);
    for(unsigned idx:castTextures) {
        if(m_textures[idx].gpuTexture) SDL_ReleaseGPUTexture(m_device,m_textures[idx].gpuTexture);
        m_textures[idx]={};
    }
    for(auto& part:parts){
        if(part.slot>=m_meshs.size())continue;
        auto& c=m_meshs[part.slot];
        if(c.vertexBuffer) SDL_ReleaseGPUBuffer(m_device,c.vertexBuffer);
        if(c.indexBuffer) SDL_ReleaseGPUBuffer(m_device,c.indexBuffer);
        c={};
    }
    for(auto& obj:detail) {
        auto& c=m_meshs[obj.slot];
        if(c.vertexBuffer) SDL_ReleaseGPUBuffer(m_device,c.vertexBuffer);
        if(c.indexBuffer) SDL_ReleaseGPUBuffer(m_device,c.indexBuffer);
        c={};
    }
	if (m_msColor) SDL_ReleaseGPUTexture(m_device, m_msColor);
    SDL_ReleaseGPUBuffer(m_device, m_uiMeshCache.vertexBuffer);
	SDL_ReleaseGPUBuffer(m_device, m_uiMeshCache.indexBuffer);
	SDL_ReleaseWindowFromGPUDevice(m_device, DDWindow);
	if (m_downloadBuffer) {
		SDL_ReleaseGPUTransferBuffer(m_device, m_downloadBuffer);
	}
	if (m_uploadBuffer) {
		SDL_ReleaseGPUTransferBuffer(m_device, m_uploadBuffer);
	}
	SDL_ReleaseGPUSampler(m_device, m_sampler);
	SDL_ReleaseGPUSampler(m_device, m_uiSampler);
	if (m_dummyTexture) {
		SDL_ReleaseGPUTexture(m_device, m_dummyTexture);
	}
	if (m_depthTexture) {
		SDL_ReleaseGPUTexture(m_device, m_depthTexture);
	}
	if (m_transferTexture) {
		SDL_ReleaseGPUTexture(m_device, m_transferTexture);
	}
	SDL_ReleaseGPUGraphicsPipeline(m_device, m_opaquePipeline);
	SDL_ReleaseGPUGraphicsPipeline(m_device, m_transparentPipeline);
	SDL_ReleaseGPUGraphicsPipeline(m_device, m_uiPipeline);
	if (m_uploadFence) {
		SDL_ReleaseGPUFence(m_device, m_uploadFence);
	}
	SDL_DestroyGPUDevice(m_device);
}

void Direct3DRMSDL3GPURenderer::PushLights(const SceneLight* lights, size_t count)
{
	if (count > 3) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "Unsupported number of lights (%d)", static_cast<int>(count));
		count = 3;
	}
	int lightCount = std::min(static_cast<int>(count), 3);
	memcpy(&m_fragmentShadingData.lights, lights, sizeof(SceneLight) * lightCount);
	m_fragmentShadingData.lightCount = lightCount;
}

void Direct3DRMSDL3GPURenderer::SetFrustumPlanes(const Plane* frustumPlanes)
{
}

void Direct3DRMSDL3GPURenderer::SetProjection(const D3DRMMATRIX4D& projection, D3DVALUE front, D3DVALUE back)
{
	m_front = front;
	m_back = back;
	memcpy(&m_projection, projection, sizeof(D3DRMMATRIX4D));

	// The Windows shader uses per-sample hardware depth, near=1 and far=0.
    if (SDL_GetGPUShaderFormats(m_device) & SDL_GPU_SHADERFORMAT_DXIL) {
        for (int i = 0; i < 4; ++i)
            m_projection[i][2] = projection[i][3] - projection[i][2];
        if (projection[2][3] == 1.0f && projection[3][3] == 0.0f && back > front && front > 0.0f) {
            m_projection[2][2] = -front / (back - front);
            m_projection[3][2] = (front * back) / (back - front);
        }
        return;
    }
    // The fragment shader writes 1 / clip.w to SV_Depth. Scale the clip-space output so that
	// this becomes front / viewZ, which stays within SV_Depth's [0, 1] clamp range for the
	// entire [front, back] frustum instead of saturating at 1.0 for geometry closer than one
	// world unit. Uniformly scaling all four clip components leaves the NDC unchanged.
	if (front > 0.0f) {
		for (int row = 0; row < 4; ++row) {
			for (int col = 0; col < 4; ++col) {
				m_projection[row][col] /= front;
			}
		}
	}
}

void Direct3DRMSDL3GPURenderer::WaitForPendingUpload()
{
	if (!m_uploadFence) {
		return;
	}
	bool success = SDL_WaitForGPUFences(m_device, true, &m_uploadFence, 1);
	SDL_ReleaseGPUFence(m_device, m_uploadFence);
	m_uploadFence = nullptr;
	if (!success) {
		return;
	}
}

void Direct3DRMSDL3GPURenderer::AddTextureDestroyCallback(Uint32 id, IDirect3DRMTexture* texture)
{
	RegisterDestroyCallback(texture, id, [](Direct3DRMRenderer* renderer, Uint32 textureId) {
		auto* self = static_cast<Direct3DRMSDL3GPURenderer*>(renderer);
		auto& cache = self->m_textures[textureId];
		if (cache.gpuTexture) {
			SDL_ReleaseGPUTexture(self->m_device, cache.gpuTexture);
			cache.gpuTexture = nullptr;
			cache.texture = nullptr;
		}
	});
}


// Upsample opaque artwork with a two-pass scale2x edge rule. Never apply it to movies or HUD layers.
static SDL_Surface* ScaleDecal(SDL_Surface* s)
{
    auto* out = SDL_CreateSurface(2*s->w, 2*s->h, SDL_PIXELFORMAT_RGBA32);
    if (!out) return nullptr;
    auto pixel = [&](int x, int y) {
        x = SDL_clamp(x,0,s->w-1);
        y = SDL_clamp(y,0,s->h-1);
        return reinterpret_cast<Uint32*>(static_cast<Uint8*>(s->pixels)+s->pitch*y)[x];
    };
    for (int y=0; y<s->h; y++) {
        auto* row = reinterpret_cast<Uint32*>(static_cast<Uint8*>(out->pixels)+2*y*out->pitch);
        auto* next = row + out->pitch/4;
        for (int x=0; x<s->w; x++) {
            Uint32 c=pixel(x,y), n=pixel(x,y-1), w=pixel(x-1,y), e=pixel(x+1,y), b=pixel(x,y+1);
            bool edge = n!=b && w!=e;
            row[x*2] = edge && n==w ? n : c;
            row[x*2+1] = edge && n==e ? n : c;
            next[x*2] = edge && b==w ? b : c;
            next[x*2+1] = edge && b==e ? b : c;
        }
    }
    return out;
}

SDL_GPUTexture* Direct3DRMSDL3GPURenderer::CreateTextureFromSurface(SDL_Surface* surface, bool world)
{
	ScopedSurface surf{SDL_ConvertSurface(surface, SDL_PIXELFORMAT_RGBA32)};
	if (!surf.ptr) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_ConvertSurface (%s)", SDL_GetError());
		return nullptr;
	}

	if (world && surf.ptr->w >= 4 && surf.ptr->h >= 4) {
        for (int i=0; i<2 && surf.ptr->w<=256 && surf.ptr->h<=256; i++) {
            auto* hi = ScaleDecal(surf.ptr);
            if (!hi) break;
            SDL_DestroySurface(surf.ptr);
            surf.ptr = hi;
        }
    }
    const Uint32 dataSize = surf.ptr->pitch * surf.ptr->h;

	SDL_GPUTextureCreateInfo textureInfo = {};
	textureInfo.type = SDL_GPU_TEXTURETYPE_2D;
	textureInfo.format = SDL_GPU_TEXTUREFORMAT_R8G8B8A8_UNORM;
	textureInfo.usage = SDL_GPU_TEXTUREUSAGE_SAMPLER;
	textureInfo.width = surf.ptr->w;
	textureInfo.height = surf.ptr->h;
	textureInfo.layer_count_or_depth = 1;
	textureInfo.num_levels = 1;
    if (world) {
        textureInfo.usage |= SDL_GPU_TEXTUREUSAGE_COLOR_TARGET;
        for (int dim = SDL_max(surf.ptr->w,surf.ptr->h); dim>1; dim/=2) ++textureInfo.num_levels;
    }
	ScopedTexture texture{m_device, SDL_CreateGPUTexture(m_device, &textureInfo)};
	if (!texture.ptr) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_CreateGPUTexture (%s)", SDL_GetError());
		return nullptr;
	}
	SDL_GPUTransferBuffer* transferBuffer = GetUploadBuffer(dataSize);

	if (!transferBuffer) return nullptr;
    void* transferData = SDL_MapGPUTransferBuffer(m_device, transferBuffer, false);
	if (!transferData) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_MapGPUTransferBuffer (%s)", SDL_GetError());
		return nullptr;
	}
	memcpy(transferData, surf.ptr->pixels, dataSize);
	SDL_UnmapGPUTransferBuffer(m_device, transferBuffer);

	SDL_GPUTextureTransferInfo transferRegionInfo = {};
	transferRegionInfo.transfer_buffer = transferBuffer;
    transferRegionInfo.pixels_per_row = surf.ptr->pitch / 4;
	SDL_GPUTextureRegion textureRegion = {};
	textureRegion.texture = texture.ptr;
	textureRegion.w = surf.ptr->w;
	textureRegion.h = surf.ptr->h;
	textureRegion.d = 1;

	SDL_GPUCommandBuffer* cmdbuf = SDL_AcquireGPUCommandBuffer(m_device);
	if (!cmdbuf) {
		SDL_LogError(
			LOG_CATEGORY_MINIWIN,
			"SDL_AcquireGPUCommandBuffer in CreateTextureFromSurface failed (%s)",
			SDL_GetError()
		);
		return nullptr;
	}
	SDL_GPUCopyPass* pass = SDL_BeginGPUCopyPass(cmdbuf);
	SDL_UploadToGPUTexture(pass, &transferRegionInfo, &textureRegion, false);
	SDL_EndGPUCopyPass(pass);
    if (textureInfo.num_levels > 1) SDL_GenerateMipmapsForGPUTexture(cmdbuf, texture.ptr);
    m_uploadFence = SDL_SubmitGPUCommandBufferAndAcquireFence(cmdbuf);

	auto texptr = texture.ptr;

	// Release texture ownership so caller can manage it safely
	texture.release();

	return texptr;
}

Uint32 Direct3DRMSDL3GPURenderer::GetTextureId(IDirect3DRMTexture* iTexture, bool isUI, float scaleX, float scaleY)
{
	auto texture = static_cast<Direct3DRMTextureImpl*>(iTexture);
	auto surface = static_cast<DirectDrawSurfaceImpl*>(texture->m_surface);
	SDL_Surface* surf = surface->m_surface;

	for (Uint32 i = 0; i < m_textures.size(); ++i) {
		auto& tex = m_textures[i];
		if (tex.texture == texture) {
			if (tex.version != texture->m_version) {
				SDL_ReleaseGPUTexture(m_device, tex.gpuTexture);
				tex.gpuTexture = CreateTextureFromSurface(surf, !isUI);
				if (!tex.gpuTexture) {
					return NO_TEXTURE_ID;
				}
				tex.version = texture->m_version;
			}
			return i;
		}
	}

	SDL_GPUTexture* newTex = CreateTextureFromSurface(surf, !isUI);
	if (!newTex) {
		return NO_TEXTURE_ID;
	}

	for (Uint32 i = 0; i < m_textures.size(); ++i) {
		auto& tex = m_textures[i];
		if (!tex.texture && !tex.gpuTexture) {
			tex = {texture, texture->m_version, newTex};
			AddTextureDestroyCallback(i, texture);
			return i;
		}
	}

	m_textures.push_back({texture, texture->m_version, newTex});
	AddTextureDestroyCallback((Uint32) (m_textures.size() - 1), texture);
	return (Uint32) (m_textures.size() - 1);
}

SDL3MeshCache Direct3DRMSDL3GPURenderer::UploadMesh(const MeshGroup& meshGroup)
{
	std::vector<D3DRMVERTEX> finalVertices;
	std::vector<Uint16> finalIndices;

	if (meshGroup.quality == D3DRMRENDER_FLAT || meshGroup.quality == D3DRMRENDER_UNLITFLAT) {
		std::vector<uint16_t> newIndices;
		FlattenSurfaces(
			meshGroup.vertices.data(),
			meshGroup.vertices.size(),
			meshGroup.indices.data(),
			meshGroup.indices.size(),
			true,
			finalVertices,
			newIndices
		);

		finalIndices.assign(newIndices.begin(), newIndices.end());
	}
	else {
		finalVertices = meshGroup.vertices;
		finalIndices.assign(meshGroup.indices.begin(), meshGroup.indices.end());
	}

	SDL_GPUBufferCreateInfo vertexBufferCreateInfo = {};
	vertexBufferCreateInfo.usage = SDL_GPU_BUFFERUSAGE_VERTEX;
	vertexBufferCreateInfo.size = sizeof(D3DRMVERTEX) * finalVertices.size();
	SDL_GPUBuffer* vertexBuffer = SDL_CreateGPUBuffer(m_device, &vertexBufferCreateInfo);
	if (!vertexBuffer) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_CreateGPUBuffer failed (%s)", SDL_GetError());
		return {};
	}

	SDL_GPUBufferCreateInfo indexBufferCreateInfo = {};
	indexBufferCreateInfo.usage = SDL_GPU_BUFFERUSAGE_INDEX;
	indexBufferCreateInfo.size = sizeof(Uint16) * finalIndices.size();
	SDL_GPUBuffer* indexBuffer = SDL_CreateGPUBuffer(m_device, &indexBufferCreateInfo);
	if (!indexBuffer) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "Failed to create index buffer (%s)", SDL_GetError());
		return {};
	}

	size_t verticesSize = sizeof(D3DRMVERTEX) * finalVertices.size();
	size_t indicesSize = sizeof(Uint16) * finalIndices.size();

	SDL_GPUTransferBuffer* uploadBuffer = GetUploadBuffer(verticesSize + indicesSize);
	if (!uploadBuffer) {
		return {};
	}
	auto* transferData = static_cast<Uint8*>(SDL_MapGPUTransferBuffer(m_device, uploadBuffer, false));
	if (!transferData) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "Transfer buffer mapping failed (%s)", SDL_GetError());
		return {};
	}
	memcpy(transferData, finalVertices.data(), verticesSize);
	memcpy(transferData + verticesSize, finalIndices.data(), indicesSize);
	SDL_UnmapGPUTransferBuffer(m_device, uploadBuffer);

	SDL_GPUTransferBufferLocation transferLocation = {uploadBuffer};

	// Upload vertex + index data to GPU
	SDL_GPUCommandBuffer* cmdbuf = SDL_AcquireGPUCommandBuffer(m_device);
	if (!cmdbuf) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_AcquireGPUCommandBuffer failed (%s)", SDL_GetError());
		return {};
	}

	SDL_GPUCopyPass* copyPass = SDL_BeginGPUCopyPass(cmdbuf);

	SDL_GPUBufferRegion vertexRegion = {};
	vertexRegion.buffer = vertexBuffer;
	vertexRegion.size = verticesSize;
	SDL_UploadToGPUBuffer(copyPass, &transferLocation, &vertexRegion, false);

	SDL_GPUTransferBufferLocation indexTransferLocation = {};
	indexTransferLocation.transfer_buffer = uploadBuffer;
	indexTransferLocation.offset = verticesSize;
	SDL_GPUBufferRegion indexRegion = {};
	indexRegion.buffer = indexBuffer;
	indexRegion.size = indicesSize;
	SDL_UploadToGPUBuffer(copyPass, &indexTransferLocation, &indexRegion, false);

	SDL_EndGPUCopyPass(copyPass);
	m_uploadFence = SDL_SubmitGPUCommandBufferAndAcquireFence(cmdbuf);

	return {&meshGroup, meshGroup.version, vertexBuffer, indexBuffer, finalIndices.size()};
}

void Direct3DRMSDL3GPURenderer::AddMeshDestroyCallback(Uint32 id, IDirect3DRMMesh* mesh)
{
	RegisterDestroyCallback(mesh, id, [](Direct3DRMRenderer* renderer, Uint32 meshId) {
		auto* self = static_cast<Direct3DRMSDL3GPURenderer*>(renderer);
		auto& cache = self->m_meshs[meshId];
		SDL_ReleaseGPUBuffer(self->m_device, cache.vertexBuffer);
		SDL_ReleaseGPUBuffer(self->m_device, cache.indexBuffer);
		cache.meshGroup = nullptr;
	});
}

Uint32 Direct3DRMSDL3GPURenderer::GetMeshId(IDirect3DRMMesh* mesh, const MeshGroup* meshGroup)
{
	for (Uint32 i = 0; i < m_meshs.size(); ++i) {
		auto& cache = m_meshs[i];
		if (cache.meshGroup == meshGroup) {
			if (cache.version != meshGroup->version) {
				SDL_ReleaseGPUBuffer(m_device, cache.vertexBuffer);
				SDL_ReleaseGPUBuffer(m_device, cache.indexBuffer);
				cache = std::move(UploadMesh(*meshGroup));
			}
			return i;
		}
	}

	auto newCache = UploadMesh(*meshGroup);

	for (Uint32 i = 0; i < m_meshs.size(); ++i) {
		auto& cache = m_meshs[i];
		if (!cache.meshGroup) {
			cache = std::move(newCache);
			AddMeshDestroyCallback(i, mesh);
			return i;
		}
	}

	m_meshs.push_back(std::move(newCache));
	AddMeshDestroyCallback((Uint32) (m_meshs.size() - 1), mesh);
	return (Uint32) (m_meshs.size() - 1);
}

void PackNormalMatrix(const Matrix3x3& normalMatrix3x3, D3DRMMATRIX4D& packedNormalMatrix4x4)
{
	for (int row = 0; row < 3; ++row) {
		for (int col = 0; col < 3; ++col) {
			packedNormalMatrix4x4[col][row] = normalMatrix3x3[row][col];
		}
		packedNormalMatrix4x4[3][row] = 0.0f;
	}
	for (int col = 0; col < 4; ++col) {
		packedNormalMatrix4x4[col][3] = 0.0f;
	}
}

SDL_GPUTransferBuffer* Direct3DRMSDL3GPURenderer::GetUploadBuffer(size_t size)
{
	WaitForPendingUpload();
	if (m_uploadBufferSize < size) {
		SDL_ReleaseGPUTransferBuffer(m_device, m_uploadBuffer);

		SDL_GPUTransferBufferCreateInfo transferCreateInfo = {};
		transferCreateInfo.usage = SDL_GPU_TRANSFERBUFFERUSAGE_UPLOAD;
		transferCreateInfo.size = size;
		m_uploadBuffer = SDL_CreateGPUTransferBuffer(m_device, &transferCreateInfo);
		if (!m_uploadBuffer) {
			m_uploadBufferSize = 0;
			SDL_LogError(
				LOG_CATEGORY_MINIWIN,
				"SDL_CreateGPUTransferBuffer failed for updating upload buffer (%s)",
				SDL_GetError()
			);
		}
		m_uploadBufferSize = size;
	}

	return m_uploadBuffer;
}

void Direct3DRMSDL3GPURenderer::StartRenderPass(float r, float g, float b, bool clear)
{
	if (m_cmdbuf != nullptr) {
		if (m_renderPass) { SDL_EndGPURenderPass(m_renderPass); m_renderPass = nullptr; }
        SDL_CancelGPUCommandBuffer(m_cmdbuf);
	}
	m_cmdbuf = SDL_AcquireGPUCommandBuffer(m_device);
	if (!m_cmdbuf) {
		SDL_LogError(
			LOG_CATEGORY_MINIWIN,
			"SDL_AcquireGPUCommandBuffer in StartRenderPass failed (%s)",
			SDL_GetError()
		);
		return;
	}

	// Clear color and depth targets
	SDL_GPUColorTargetInfo colorTargetInfo = {};
	colorTargetInfo.texture = m_msColor ? m_msColor : m_transferTexture;
    if (m_msColor) {
        colorTargetInfo.resolve_texture = m_transferTexture;
        colorTargetInfo.store_op = SDL_GPU_STOREOP_RESOLVE_AND_STORE;
    }
    if (clear) {
        auto& sky = m_fragmentShadingData.sky;
        sky[0]=r; sky[1]=g; sky[2]=b; sky[3]=(r+g+b > 0.25f ? 1.f : 0.f);
    }
	colorTargetInfo.clear_color = {r, g, b, 1.0f};
	colorTargetInfo.load_op = clear ? SDL_GPU_LOADOP_CLEAR : SDL_GPU_LOADOP_LOAD;

	SDL_GPUDepthStencilTargetInfo depthStencilTargetInfo = {};
	depthStencilTargetInfo.texture = m_depthTexture;
	depthStencilTargetInfo.clear_depth = 0.0f;
	depthStencilTargetInfo.load_op = clear ? SDL_GPU_LOADOP_CLEAR : SDL_GPU_LOADOP_LOAD;
	depthStencilTargetInfo.store_op = SDL_GPU_STOREOP_STORE;

	m_renderPass = SDL_BeginGPURenderPass(m_cmdbuf, &colorTargetInfo, 1, &depthStencilTargetInfo);
}

#include "Sunlight.inl"
void Direct3DRMSDL3GPURenderer::Clear(float r, float g, float b)
{
    if(SDL_GetFloatProperty(SDL_GetGlobalProperties(),"rebrick.time",-1.f)>=0.f){
        r=.28f;g=.68f;b=1.f;
    }
	if(SDL_GetFloatProperty(SDL_GetGlobalProperties(),"brand.time",-1.f)>=0.f)r=g=b=0;
	StartRenderPass(r, g, b, true);
    auto& fs=m_fragmentShadingData;
    fs.params[1]=float(SDL_GetTicks()%3600000)*.001f;
    fs.lens[0]=float(m_width); fs.lens[1]=float(m_height);
    const auto& vt=m_viewportTransform;
    paintedRoom=0;
    panel=0;flightLights=0;
    SDL_memset(thrownActors,0,sizeof(thrownActors));
    bikeSubmitted[0]=bikeSubmitted[1]=false;
    parkedMotoSubmitted[0]=parkedMotoSubmitted[1]=false;
    if (!sunPipeline && m_renderPass && vt.scale > 0.f && b > r+.15f && g > r+.09f &&
        SDL_GetFloatProperty(SDL_GetGlobalProperties(),"rebrick.time",-1.f)<0.f &&
        (SDL_GetGPUShaderFormats(m_device) & SDL_GPU_SHADERFORMAT_DXIL) &&
        !SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"isle.fixed",false)) {
        int x=(int)std::ceil(vt.offsetX/vt.scale)+1, y=(int)std::ceil(vt.offsetY/vt.scale)+1;
        Draw2DImage(NO_TEXTURE_ID,{0,0,640,480},{-x,-y,640+2*x,480+2*y},{0,0,0,-1.f});
    }
}

HRESULT Direct3DRMSDL3GPURenderer::BeginFrame()
{
	if (!m_renderPass) {
		StartRenderPass(0, 0, 0, false);
	}
	SDL_BindGPUGraphicsPipeline(m_renderPass, m_opaquePipeline);
	memcpy(&m_uniforms.projection, m_projection, sizeof(D3DRMMATRIX4D));
    if(onCourse && m_front>0 && m_projection[2][3]==1.f && m_back<650.f && (SDL_GetGPUShaderFormats(m_device) & SDL_GPU_SHADERFORMAT_DXIL)){
        m_uniforms.projection[2][2]=-m_front/(650.f-m_front);
        m_uniforms.projection[3][2]=650.f*m_front/(650.f-m_front);
    }

	return DD_OK;
}

void Direct3DRMSDL3GPURenderer::EnableTransparency()
{
	SDL_BindGPUGraphicsPipeline(m_renderPass, m_transparentPipeline);
}

void Direct3DRMSDL3GPURenderer::SubmitDraw(
	DWORD meshId,
	const D3DRMMATRIX4D& modelViewMatrix,
	const D3DRMMATRIX4D& worldMatrix,
	const D3DRMMATRIX4D& viewMatrix,
	const Matrix3x3& normalMatrix,
	const Appearance& appearance
)
{
	if(!meshId && m_meshs.empty())return;
    // The island sea sheet crosses the descending shaft at y=-1.875.
    // Through the checkered jump it flashes blue, then white when the
    // underground lights take over. The outer cliff also crosses the
    // shaft at x=-100. Both belong outside the covered race portals.
    if(onCourse && appearance.paint[0] &&
       (!SDL_strcmp(appearance.label,"isle_hi") || !SDL_strcmp(appearance.label,"isle_lo"))){
        const auto& eye=m_fragmentShadingData.camera[3];
        const bool inside=eye[0]<-38.25f ||
            (eye[0]<-37.375f && eye[2]>-37.94f && eye[2]<-32.31f);
        if(inside && (!SDL_strcasecmp(appearance.paint,"water2x.gif") ||
                      !SDL_strcasecmp(appearance.paint,"rockx.gif")))return;
    }
    // The disc's one-stud posts have an off-center local origin. Shift
    // every piece, including the clear lens and the shadow pass, together.
    // A palm has a 2x2 foot instead and straddles four grid centers.
    if(!SDL_strncmp(appearance.label,"plant",5) && !appearance.castReplacement){
        const int id=SDL_atoi(appearance.label+5);
        const bool post=id>=16 && id<=19;
        const bool palm=(id>=12 && id<=15)||id==24||(id>=50 && id<=68);
        if((post || palm) && worldMatrix[1][1]>.98f && worldMatrix[1][1]<1.02f){
            D3DRMMATRIX4D model,mv;
            SDL_memcpy(model,worldMatrix,sizeof(model));
            auto surface=appearance;
            SDL_strlcpy(surface.label,"~plant",sizeof(surface.label));
            if(post){
                static const float offset[4][3]={
                    {.125f,0.f,.075f},{.075f,0.f,0.f},{-.075f,0.f,-.1375f},{.0125f,0.f,.125f}
                };
                for(int k=0;k<3;k++)model[3][k]+=offset[id-16][k];
                if(surface.color.r==236 && surface.color.g==167 && surface.color.b==0)surface.finish=82;
            }else{
                // Preserve scale and bank on sloping lawns. Align only the
                // mounting yaw. The trunk and fronds keep their local pose.
                const float angle=SDL_atan2f(worldMatrix[0][2],worldMatrix[0][0]);
                const float quarter=1.57079633f;
                const float delta=quarter*SDL_roundf(angle/quarter)-angle;
                const float c=SDL_cosf(delta),s=SDL_sinf(delta);
                for(int k=0;k<3;k++){
                    model[0][k]=c*worldMatrix[0][k]+s*worldMatrix[2][k];
                    model[2][k]=c*worldMatrix[2][k]-s*worldMatrix[0][k];
                }
                for(int k=0;k<=2;k+=2)model[3][k]=.3125f*SDL_roundf(worldMatrix[3][k]*3.2f);
                // Keep the sockets seated on the northeastern slopes.
                if(id==51 || id==52)model[3][1]+=.047f;
                if(id==57)model[3][1]+=.558f;
            }
            D3DRMMatrixMultiply(mv,model,viewMatrix);
            Matrix3x3 normal;
            D3DRMMatrixInvertForNormal(normal,model);
            SubmitDraw(meshId,mv,model,viewMatrix,normal,surface);
            return;
        }
    }
    // The Octan tower splits its two round bricks across the white side
    // and cap groups. Both the opening and live race submit these same
    // groups, including to the shadow pass. Preserve all the other masonry.
    if(appearance.label[0]=='r' && !SDL_strcmp(appearance.label,"racej") &&
       !appearance.paint[0] && appearance.color.r==250 && appearance.color.g==250 &&
       appearance.color.b==250 && appearance.color.a==255){
        const auto* g=m_meshs[meshId].meshGroup;
        const bool sides=g && g->vertices.size()==148 && g->indices.size()==432;
        const bool caps=g && g->vertices.size()==385 && g->indices.size()==939;
        if(sides || caps){
            for(const auto& a:tracks){
                if(a.mode!=158 || a.count!=4)continue;
                for(unsigned j=sides?0:1; j<a.count; j+=2){
                    const auto& p=parts[a.first+j];
                    auto app=p.app;
                    app.finish=j<2?13:16;
                    SubmitDraw(p.slot,modelViewMatrix,worldMatrix,viewMatrix,normalMatrix,app);
                }
                return;
            }
        }
    }
    if(DrawMoldedLeg(m_meshs[meshId],appearance,outside,tracks,parts,[&](DWORD slot,const Appearance& leg){
        SubmitDraw(slot,modelViewMatrix,worldMatrix,viewMatrix,normalMatrix,leg);
    }))return;
    if(!SDL_strcmp(appearance.label,"bike") && DrawBicycle(worldMatrix,viewMatrix))return;
    if(!SDL_strcmp(appearance.label,"motobk") && DrawParkedMotorcycle(worldMatrix,viewMatrix))return;
    // Keep the native pose, picking, script visibility and animation. If
    // the kit is absent, the disc mesh remains a fully functional fallback.
    if(appearance.castReplacement){
        const unsigned kit=unsigned(SDL_abs(appearance.castReplacement));
        for(const auto& actor:tracks){
            if(actor.mode!=kit)continue;
            if(appearance.castReplacement>0){
                for(unsigned i=actor.first;i<actor.first+actor.count;i++){
                    const auto& piece=parts[i];
                    auto surface=piece.app;
                    // Retain plant dyes and any scripted transparency on the live ROI.
                    if(kit==159){
                        const auto& c=appearance.color;
                        if(c.g<=c.r || c.g<=c.b)surface.color=c;
                        surface.color.a=c.a;
                    }
                    SubmitDraw(piece.slot,modelViewMatrix,worldMatrix,viewMatrix,normalMatrix,surface);
                }
            }
            // Building fitouts supplement the original shell and picking mesh.
            if(kit>=190 && kit<=198)break;
            return;
        }
    }
    // The Act 3 launcher owns the trajectory, size, collision and lifetime.
    // Each original model has several material groups. Submit the replacement
    // once per actor to both the depth and color passes, including after landing.
    const char* ammo=appearance.label;
    if((ammo[0]=='p'||ammo[0]=='d') && SDL_strncmp(ammo+1,"ammo",4)==0 &&
       ammo[5]>='0' && ammo[5]<='9'){
        unsigned slot=unsigned(SDL_atoi(ammo+5)), ring=ammo[0]=='d'?1u:0u;
        if(slot<20){
            auto& mask=thrownActors[inSun?1:0][ring];
            if(mask&(1u<<slot))return;
            for(const auto& track:tracks){
                if(track.mode!=152u+ring)continue;
                mask|=1u<<slot;
                for(unsigned k=track.first;k<track.first+track.count;++k){
                    auto& p=parts[k];
                    SubmitDraw(p.slot,modelViewMatrix,worldMatrix,viewMatrix,normalMatrix,p.app);
                }
                return;
            }
        }
    }
    if(inSun){
        if(SDL_strstr(appearance.label,"isle_"))drawIsland=true;
        if(worldMatrix[3][1]<-.4f && appearance.label[0]!='~')ObserveWake(appearance.label,worldMatrix);
        if(SDL_strstr(appearance.label,"body")||SDL_strstr(appearance.label,"bike")||
           SDL_strstr(appearance.label,"moto")||SDL_strstr(appearance.label,"bugy")||
           SDL_strstr(appearance.label,"rcuser")||SDL_strstr(appearance.label,"skate"))
            ObserveTraffic(worldMatrix[3][0],worldMatrix[3][2]);
        const char* label=appearance.label;
        if(SDL_strstr(label,"~rc")||SDL_strstr(label,"ambody")||SDL_strstr(label,"twbody")||
           SDL_strcmp(label,"rcuser")==0||SDL_strstr(label,"dunebugy")||SDL_strstr(label,"rcblack")||SDL_strstr(label,"rcgreen")){
            // One vehicle can submit several painted surfaces. Merge by
            // chassis position, never by its distance to the current camera.
            auto& beams=m_fragmentShadingData.vehicleBeams;
            const unsigned index=Town::Count+nativeBeams;
            bool duplicate=false;
            for(unsigned i=Town::Count;i<index;++i){
                float dx=worldMatrix[3][0]-beams[i][0],dz=worldMatrix[3][2]-beams[i][2];
                if(dx*dx+dz*dz<.64f){duplicate=true;break;}
            }
            if(!duplicate && index<SDL_arraysize(beams)){
                auto& beam=beams[index];
                for(int k=0;k<3;k++)beam[k]=worldMatrix[3][k];
                beam[1]+=.63f;
                beam[3]=4.f+SDL_atan2f(-worldMatrix[2][2],-worldMatrix[2][0]);
                ++nativeBeams;
            }
        }
        if(appearance.finish==19 || appearance.finish==42) return;
        auto& m=m_meshs[meshId];
        if (!m.indexCount)return;
        if(m_fragmentShadingData.crypt[1]>0.f){
            // Leave translucent light sources out of their own occluder map.
            if(appearance.finish==68||appearance.finish==70||appearance.finish==71)return;
            SDL_GPUBufferBinding vb={m.vertexBuffer},ib={m.indexBuffer};
            SDL_BindGPUVertexBuffers(m_renderPass,0,&vb,1);
            SDL_BindGPUIndexBuffer(m_renderPass,&ib,SDL_GPU_INDEXELEMENTSIZE_16BIT);
            memcpy(m_uniforms.worldViewMatrix,worldMatrix,sizeof(D3DRMMATRIX4D));
            for(int j=0;j<3;++j){
                if(j==0 && m_fragmentShadingData.crypt[3]<.5f)continue;
                if(j>0 && m_fragmentShadingData.flames[j-1][3]<=0.f)break;
                SDL_GPUViewport tile={float((j%2)*1024),float((j/2)*1024),1024,1024,0,1};
                SDL_SetGPUViewport(m_renderPass,&tile);
                memcpy(m_uniforms.projection,m_fragmentShadingData.sources[j],sizeof(D3DRMMATRIX4D));
                SDL_PushGPUVertexUniformData(m_cmdbuf,0,&m_uniforms,sizeof(m_uniforms));
                SDL_DrawGPUIndexedPrimitives(m_renderPass,VisibleMeshIndices(m,appearance,outside,onCourse),1,0,0,0);
            }
            return;
        }
        memcpy(m_uniforms.worldViewMatrix,worldMatrix,sizeof(D3DRMMATRIX4D));
        SDL_PushGPUVertexUniformData(m_cmdbuf,0,&m_uniforms,sizeof(m_uniforms));
        SDL_GPUBufferBinding vb={m.vertexBuffer},ib={m.indexBuffer};
        SDL_BindGPUVertexBuffers(m_renderPass,0,&vb,1);
        SDL_BindGPUIndexBuffer(m_renderPass,&ib,SDL_GPU_INDEXELEMENTSIZE_16BIT);
        SDL_DrawGPUIndexedPrimitives(m_renderPass,VisibleMeshIndices(m,appearance,outside,onCourse),1,0,0,0);
        return;
    }
    m_fragmentShadingData.params[0]=float(islandFinish(appearance));
    if(onCourse && appearance.textureId==NO_TEXTURE_ID && SDL_abs(int(appearance.color.r)-147)<=1 &&
       SDL_abs(int(appearance.color.g)-198)<=1 && SDL_abs(int(appearance.color.b)-166)<=1)
        m_fragmentShadingData.params[0]=70.f;
    memcpy(&m_uniforms.worldViewMatrix, modelViewMatrix, sizeof(D3DRMMATRIX4D));
	PackNormalMatrix(normalMatrix, m_uniforms.normalMatrix);
    memcpy(m_fragmentShadingData.view, viewMatrix, sizeof(D3DRMMATRIX4D));
	m_fragmentShadingData.color = appearance.color;
	m_fragmentShadingData.shininess = appearance.shininess;
	bool useTexture = appearance.textureId != NO_TEXTURE_ID;
	m_fragmentShadingData.useTexture = appearance.textureId != NO_TEXTURE_ID;

    auto& mesh = m_meshs[meshId];
    #include "RoomPreview.inl"
    if(paintedRoom>=11 && paintedRoom<=14 && !useTexture){
        // Keep the original collision surface, shelf animation and depth.
        // Shade only the receiving plates, never the parts sitting on them.
        const auto& c=appearance.color;
        if(mesh.indexCount==6 && c.r==c.g && c.r==c.b && c.r>45 &&
            (!SDL_strcmp(appearance.label,"dbflor")||!SDL_strcmp(appearance.label,"chflor")||
             !SDL_strcmp(appearance.label,"jsfloor")||!SDL_strcmp(appearance.label,"rcbcovr0"))){
            m_fragmentShadingData.useTexture=8;
        }
        if(mesh.indexCount==18 && !SDL_strncmp(appearance.label,"shelf0",6))
            m_fragmentShadingData.useTexture=9;
        if(m_fragmentShadingData.useTexture>=8 && mesh.meshGroup){
            // Recover local plate coordinates from the eye-space interpolant.
            // 'view' is unused by the bay shader and reset on every draw.
            float lo[3]={1e20f,1e20f,1e20f},hi[3]={-1e20f,-1e20f,-1e20f};
            for(auto idx:mesh.meshGroup->indices){
                const auto& v=mesh.meshGroup->vertices[idx].position;
                const float p[3]={v.x,v.y,v.z};
                for(int j=0;j<3;++j){
                    lo[j]=SDL_min(lo[j],p[j]);hi[j]=SDL_max(hi[j],p[j]);
                }
            }
            int across=0;
            float horizontal=-1.f;
            for(int j=0;j<3;++j){
                float width=(hi[j]-lo[j])*SDL_fabsf(modelViewMatrix[j][0]);
                if(width>horizontal){ horizontal=width;across=j; }
            }
            int along=(across+1)%3, other=(across+2)%3;
            if(hi[other]-lo[other]>hi[along]-lo[along])along=other;
            auto& basis=m_fragmentShadingData.view;
            for(int k=0;k<2;++k){
                const int j=k?along:across;
                const float* axis=modelViewMatrix[j];
                const float span=SDL_max(.00001f,hi[j]-lo[j]);
                float scale=1.f/(span*SDL_max(1.e-10f,axis[0]*axis[0]+axis[1]*axis[1]+axis[2]*axis[2]));
                basis[3][k]=-lo[j]/span;
                for(int a=0;a<3;++a){
                    basis[a][k]=scale*axis[a];
                    basis[3][k]-=modelViewMatrix[3][a]*basis[a][k];
                }
                if(k && axis[2]>0.f){
                    for(int a=0;a<4;++a)basis[a][k]=-basis[a][k];
                    basis[3][k]+=1.f;
                }
                basis[k][2]=span;
            }
            basis[2][2]=float(paintedRoom);
        }
    }

	// Render the graphics
	// The native interactive model and opening cast use one restored decal.
    unsigned printId=appearance.textureId;
    if(useTexture && appearance.paint[0]){
        if(octanWide<m_textures.size() && !SDL_strcasecmp(appearance.paint,"octan01.gif"))printId=octanWide;
        else if(octanSquare<m_textures.size() && !SDL_strcasecmp(appearance.paint,"octsq01.gif"))printId=octanSquare;
    }
    SDL_GPUTexture* texture = useTexture ? m_textures[printId].gpuTexture : m_dummyTexture;
	const int finish=int(m_fragmentShadingData.params[0]);
    if((finish==1||finish==2||finish==3||finish==10) && coastMap)texture=coastMap;
    SDL_GPUTextureSamplerBinding bindings[2]={{texture,m_sampler},{sunMap,sunSampler}};
    SDL_BindGPUFragmentSamplers(m_renderPass,0,bindings,2);
    if (m_fragmentShadingData.params[0] == 30.f && m_uniforms.projection[3][2] > 0.f) {
        // RC-ENTR and RC-EXIT repeat the island's portal walls, floors and
        // ceilings. Prefer the race lining whenever both are resident.
        // Scale just the reciprocal-Z term of this reversed-depth draw.
        // Coverage, shading coordinates and the next draw stay unchanged.
        auto portal = m_uniforms;
        portal.projection[3][2] *= 1.001f;
        SDL_PushGPUVertexUniformData(m_cmdbuf, 0, &portal, sizeof(portal));
    }
    else SDL_PushGPUVertexUniformData(m_cmdbuf, 0, &m_uniforms, sizeof(m_uniforms));
	SDL_PushGPUFragmentUniformData(m_cmdbuf, 0, &m_fragmentShadingData, sizeof(m_fragmentShadingData));
	SDL_GPUBufferBinding vertexBufferBinding = {mesh.vertexBuffer};
	SDL_BindGPUVertexBuffers(m_renderPass, 0, &vertexBufferBinding, 1);
	SDL_GPUBufferBinding indexBufferBinding = {mesh.indexBuffer};
	SDL_BindGPUIndexBuffer(m_renderPass, &indexBufferBinding, SDL_GPU_INDEXELEMENTSIZE_16BIT);
	SDL_DrawGPUIndexedPrimitives(m_renderPass, VisibleMeshIndices(mesh,appearance,outside,onCourse), 1, 0, 0, 0);
}

HRESULT Direct3DRMSDL3GPURenderer::FinalizeFrame()
{
    const float t=SDL_GetFloatProperty(SDL_GetGlobalProperties(),"rebrick.time",-1.f);
    if(t>80.75f && m_renderPass){
        Draw2DImage(NO_TEXTURE_ID,{0,0,640,480},{-1500,-900,3640,2280},
                    {0.f,0.f,0.f,SDL_clamp((t-80.75f)/1.24f,0.f,1.f)});
    }
	return DD_OK;
}

void Direct3DRMSDL3GPURenderer::Resize(int width, int height, const ViewportTransform& viewportTransform)
{
	if (width <= 0 || height <= 0) return;
    if (m_renderPass) { SDL_EndGPURenderPass(m_renderPass); m_renderPass = nullptr; }
    if (m_cmdbuf) { SDL_SubmitGPUCommandBuffer(m_cmdbuf); m_cmdbuf = nullptr; }
    m_width = width;
    m_height = height;
    m_viewportTransform = viewportTransform;

	if (m_transferTexture) {
		SDL_ReleaseGPUTexture(m_device, m_transferTexture);
	}
	SDL_GPUTextureCreateInfo textureInfo = {};
	textureInfo.type = SDL_GPU_TEXTURETYPE_2D;
	textureInfo.format = SDL_GetGPUSwapchainTextureFormat(m_device, DDWindow);
	textureInfo.usage = SDL_GPU_TEXTUREUSAGE_COLOR_TARGET | SDL_GPU_TEXTUREUSAGE_SAMPLER;
	textureInfo.width = m_width;
	textureInfo.height = m_height;
	textureInfo.layer_count_or_depth = 1;
	textureInfo.num_levels = 1;
	textureInfo.sample_count = SDL_GPU_SAMPLECOUNT_1;
	m_transferTexture = SDL_CreateGPUTexture(m_device, &textureInfo);
	if (!m_transferTexture) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_CreateGPUTexture for backbuffer failed (%s)", SDL_GetError());
		return;
	}

	if (m_depthTexture) {
		SDL_ReleaseGPUTexture(m_device, m_depthTexture);
	}
	if (m_msColor) { SDL_ReleaseGPUTexture(m_device,m_msColor); m_msColor=nullptr; }
    textureInfo.sample_count = m_samples;
    textureInfo.usage = SDL_GPU_TEXTUREUSAGE_COLOR_TARGET;
    if (m_samples != SDL_GPU_SAMPLECOUNT_1) {
        m_msColor = SDL_CreateGPUTexture(m_device,&textureInfo);
        if (!m_msColor) { SDL_LogError(LOG_CATEGORY_MINIWIN,"MSAA target: %s", SDL_GetError()); return; }
    }
    SDL_GPUTextureCreateInfo depthTexInfo = textureInfo;
	depthTexInfo.format = SDL_GPU_TEXTUREFORMAT_D32_FLOAT;
	depthTexInfo.usage = SDL_GPU_TEXTUREUSAGE_DEPTH_STENCIL_TARGET;
	m_depthTexture = SDL_CreateGPUTexture(m_device, &depthTexInfo);
	if (!m_depthTexture) {
		SDL_LogError(LOG_CATEGORY_MINIWIN, "SDL_CreateGPUTexture for depth buffer (%s)", SDL_GetError());
		return;
	}

	// Setup texture GPU-to-CPU transfer
	SDL_GPUTransferBufferCreateInfo downloadBufferInfo = {};
	downloadBufferInfo.usage = SDL_GPU_TRANSFERBUFFERUSAGE_DOWNLOAD;
	downloadBufferInfo.size = m_width * m_height * 4;
	if (m_downloadBuffer) SDL_ReleaseGPUTransferBuffer(m_device,m_downloadBuffer);
    m_downloadBuffer = SDL_CreateGPUTransferBuffer(m_device, &downloadBufferInfo);
	if (!m_downloadBuffer) {
		SDL_LogError(
			LOG_CATEGORY_MINIWIN,
			"SDL_CreateGPUTransferBuffer filed for download buffer (%s)",
			SDL_GetError()
		);
		return;
	}
}

#include "Signal.inl"

void Direct3DRMSDL3GPURenderer::Flip()
{
	if (!m_cmdbuf) {
		return;
	}
    SDL_SetBooleanProperty(SDL_GetGlobalProperties(),"dash.active",false);
    const float logoTime=SDL_GetFloatProperty(SDL_GetGlobalProperties(),"brand.time",-1.f);
    if(m_renderPass && signalPipeline)RenderSignal(logoTime);
    if(logoTime<0.f && m_renderPass&&!tracks.empty()&&SDL_GetFloatProperty(SDL_GetGlobalProperties(),"rebrick.time",-1.f)<0.f &&
       !SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"isle.fixed",false)){
        auto props=SDL_GetGlobalProperties();
        int deck=panel;
        if(SDL_GetNumberProperty(props,"view.cockpit",0)>0&&drawIsland)deck=int(SDL_GetNumberProperty(props,"view.cockpit",0));
        if(deck>=4 && !roadReady)deck=0;
        if(deck || SDL_GetBooleanProperty(props,"view.cycling",false) ||
           SDL_GetBooleanProperty(props,"view.motorcycling",false) || SDL_GetNumberProperty(props,"view.carry",0) ||
           (drawIsland&&SDL_GetFloatProperty(props,"view.pitch",0)<-.19f))PilotView(deck);
        if(!panel) previousCourse=0;
        panel=0;
    }
    // Draw last so a nearby handlebar cannot cover its own aiming hint.
    // This is a color fill, never another pickable sprite.
    if(auto probe=RoomControls::aimProbe()){
        RoomControls::aimProbe()=nullptr;
        if(m_renderPass && probe(320,240)){
            auto dot=[&](int x,int y,FColor color){
                Draw2DImage(NO_TEXTURE_ID,{}, {320-x,240-y,2*x,2*y},color);
            };
            const FColor edge={0.f,.16f,.27f,1.f}, cyan={.06f,.91f,1.f,1.f};
            dot(3,2,edge); dot(2,3,edge);
            dot(2,1,cyan); dot(1,2,cyan);
        }
    }
    if (m_renderPass && !paintedRoom && !SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"room.transition",false) && SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"isle.fixed",false)) {
        const auto& vt=m_viewportTransform;
        auto cover=[&](int x, int y, int w, int h) {
            Draw2DImage(NO_TEXTURE_ID,{0,0,w,h},{x,y,w,h},{0.f,0.f,0.f,-2.f});
        };
        if (vt.scale > 0 && vt.offsetX > .49f) {
            int side = (int)std::ceil(vt.offsetX/vt.scale)+1;
            cover(-side,-1,side,482); cover(640,-1,side,482);
        }
        if (vt.scale > 0 && vt.offsetY > .49f) {
            int side = (int)std::ceil(vt.offsetY/vt.scale)+1;
            cover(-1,-side,642,side); cover(-1,480,642,side);
        }
    }
    if (m_renderPass) {
        SDL_EndGPURenderPass(m_renderPass);
        m_renderPass = nullptr;
    }

    // Retain full width through the transition manager’s read-back frames.
    // Clear() resets paintedRoom when the next 3D scene begins.
    // F12 captures the resolved color target, including game UI and no desktop pixels.
    if (SDL_GetBooleanProperty(SDL_GetGlobalProperties(), "isle.capture", false)) {
        SDL_SetBooleanProperty(SDL_GetGlobalProperties(), "isle.capture", false);
        SDL_GPUTextureRegion src{};
        src.texture = m_transferTexture; src.w = m_width; src.h = m_height; src.d = 1;
        SDL_GPUTextureTransferInfo dst{};
        dst.transfer_buffer = m_downloadBuffer;
        SDL_GPUCopyPass* pass = SDL_BeginGPUCopyPass(m_cmdbuf);
        SDL_DownloadFromGPUTexture(pass, &src, &dst);
        SDL_EndGPUCopyPass(pass);
        SDL_GPUFence* fence = SDL_SubmitGPUCommandBufferAndAcquireFence(m_cmdbuf);
        if (fence && SDL_WaitForGPUFences(m_device, true, &fence, 1)) {
            void* pixels = SDL_MapGPUTransferBuffer(m_device, m_downloadBuffer, false);
            if (pixels) {
                bool bgra = SDL_GetGPUSwapchainTextureFormat(m_device,DDWindow) == SDL_GPU_TEXTUREFORMAT_B8G8R8A8_UNORM;
                SDL_Surface* image = SDL_CreateSurfaceFrom(m_width,m_height,
                    bgra ? SDL_PIXELFORMAT_XRGB8888 : SDL_PIXELFORMAT_XBGR8888,pixels,m_width*4);
                if (image) {
                    SDL_CreateDirectory("Screenshots");
                    SDL_Time t = 0;
                    SDL_GetCurrentTime(&t);
                    char filename[128];
                    SDL_snprintf(filename,sizeof(filename),"Screenshots/Island-%lld.png",(long long)(t/1000000));
                    if (!SDL_SavePNG(image,filename)) SDL_Log("Could not save screenshot: %s",SDL_GetError());
                    SDL_DestroySurface(image);
                }
                SDL_UnmapGPUTransferBuffer(m_device,m_downloadBuffer);
            }
        }
        if (fence) SDL_ReleaseGPUFence(m_device,fence);
        m_cmdbuf=SDL_AcquireGPUCommandBuffer(m_device);
        if (!m_cmdbuf) return;
    }
    SDL_GPUTexture* swapchainTexture;
	if (!SDL_WaitAndAcquireGPUSwapchainTexture(m_cmdbuf, DDWindow, &swapchainTexture, nullptr, nullptr) ||
		!swapchainTexture) {
		SDL_SubmitGPUCommandBuffer(m_cmdbuf);
        m_cmdbuf = nullptr;
		return;
	}

	SDL_GPUBlitInfo blit = {};
	blit.source.texture = m_transferTexture;
	blit.source.w = m_width;
	blit.source.h = m_height;
	blit.destination.texture = swapchainTexture;
	blit.destination.w = m_width;
	blit.destination.h = m_height;
	blit.load_op = SDL_GPU_LOADOP_DONT_CARE;
	blit.flip_mode = SDL_FLIP_NONE;
	blit.filter = SDL_GPU_FILTER_NEAREST;
	blit.cycle = false;
	SDL_BlitGPUTexture(m_cmdbuf, &blit);
	SDL_SubmitGPUCommandBuffer(m_cmdbuf);
	m_cmdbuf = nullptr;
}

#include "Interiors.inl"
void Direct3DRMSDL3GPURenderer::Draw2DImage(
	Uint32 textureId,
	const SDL_Rect& srcRect,
	const SDL_Rect& dstRect,
	FColor color
)
{
	if (!m_renderPass) {
		StartRenderPass(0, 0, 0, false);
	}
	SDL_BindGPUGraphicsPipeline(m_renderPass, m_uiPipeline);

	SDL_GPUTexture* tex;
	SDL_Rect expandedDstRect;
    int jetMargin=-1;
    bool album=false;
	if (textureId == NO_TEXTURE_ID) {
		expandedDstRect = dstRect;
		tex = m_dummyTexture;
	}
	else {
		SDL3TextureCache& cache = m_textures[textureId];
		tex = cache.gpuTexture;
		auto surface = static_cast<DirectDrawSurfaceImpl*>(cache.texture->m_surface);
		float scaleX = static_cast<float>(dstRect.w) / srcRect.w;
		float scaleY = static_cast<float>(dstRect.h) / srcRect.h;
		expandedDstRect = {
			static_cast<int>(std::round(dstRect.x - srcRect.x * scaleX)),
			static_cast<int>(std::round(dstRect.y - srcRect.y * scaleY)),
			static_cast<int>(std::round(static_cast<float>(surface->m_surface->w) * scaleX)),
			static_cast<int>(std::round(static_cast<float>(surface->m_surface->h) * scaleY)),
		};
        if(!tracks.empty() && (SDL_GetGPUShaderFormats(m_device)&SDL_GPU_SHADERFORMAT_DXIL)){
            const int w=surface->m_surface->w,h=surface->m_surface->h;
            // PutFrame is called only for an enabled, visible sprite. The
            // pizza can follow the ordinary board hand on the same frame.
            auto props=SDL_GetGlobalProperties();
            // Only suppress the original presenters for complete ride kits.
            // Older packs still need their own controls and instruments.
            const int street=int(SDL_GetNumberProperty(props,"view.roadSprite",0));
            if(street && roadReady && street==RoomControls::road().vehicle &&
               !SDL_GetBooleanProperty(props,"isle.fixed",false) && SDL_GetFloatProperty(props,"rebrick.time",-1.f)<0.f)
                return;
            const bool moto=SDL_GetBooleanProperty(props,"view.motoSprite",false);
            if((moto || SDL_GetBooleanProperty(props,"view.bikeSprite",false)) && !panel &&
               SDL_GetFloatProperty(props,"rebrick.time",-1.f)<0.f && !SDL_GetBooleanProperty(props,"isle.fixed",false)){
                const char* riding=moto?"view.motorcycling":"view.cycling";
                if(SDL_GetBooleanProperty(props,riding,false))return;
                const unsigned first=PlayerRigFirst+10*SDL_clamp((int)SDL_GetNumberProperty(props,"view.actor",1)-1,0,4);
                unsigned ready=0;
                for(const auto& a:tracks){
                    if(!a.count)continue;
                    if(a.mode==first)ready|=1;
                    if(a.mode==(moto?177u:171u))ready|=a.poses[11]<0.f?2:4;
                    if(a.mode==(moto?175u:173u))ready|=8;
                    if(a.mode==(moto?176u:174u))ready|=16;
                    if(moto && a.mode==178)ready|=32;
                    if(moto && a.mode==179)ready|=64;
                    if(moto && a.mode==181)ready|=128;
                }
                if(ready==(moto?255u:31u)){
                    SDL_SetBooleanProperty(props,riding,true);
                    return;
                }
            }
            const int grip=int(SDL_GetNumberProperty(props,"view.skateSprite",0));
            if(grip && !panel && SDL_GetFloatProperty(props,"rebrick.time",-1.f)<0.f &&
               !SDL_GetBooleanProperty(props,"isle.fixed",false) && !SDL_GetNumberProperty(props,"view.cockpit",0)){
                const unsigned first=PlayerRigFirst+10*SDL_clamp((int)SDL_GetNumberProperty(props,"view.actor",1)-1,0,4);
                unsigned ready=0;
                for(const auto& a:tracks){
                    if(!a.count)continue;
                    if(a.mode==first)ready|=1;
                    if(a.mode==first+5)ready|=2;
                    if(a.mode==first+7)ready|=4;
                    if(a.mode==154)ready|=8;
                    if(ready==15)break;
                }
                if(ready==15){
                    if(grip==1 || !SDL_GetNumberProperty(props,"view.carry",0))
                        SDL_SetNumberProperty(props,"view.carry",grip);
                    return;
                }
            }
            if(w==640 && h==480 && expandedDstRect.w==640 && expandedDstRect.h==480){
                const int set=int(SDL_GetNumberProperty(SDL_GetGlobalProperties(),"isle.room",0));
                if(set && RoomView(set,tex,expandedDstRect))return;
            }
            // A mapped button's idle image is often a hidden mask. Suppress
            // only children of a control that has an actual modeled replacement.
            auto* ui=static_cast<RoomControls*>(SDL_GetPointerProperty(SDL_GetGlobalProperties(),"room.frame",nullptr));
            // Keep the game state and input masks running. A visible set owns
            // every fixture, including its open/pressed/animated state.
            if(ui && ui->painted && ui->sprite>=0){
                const int id=ui->sprite, r=ui->room;
                if(r==1 || r==2 || (r>=4 && r<=10) || r==15 || r==16 || r==19 || r>=20)return;
                if(r==3){
                    // Live player name tiles and the individual character
                    // introduction movies use the original user data.
                    const bool name=expandedDstRect.y>=36 && expandedDstRect.y<78 && w<=30 && h<36;
                    const bool program=id>=87 && id<=131 && h>=95;
                    if(!name && !program)return;
                }
                if(r==18 && !(id>=6 && id<=34 && (expandedDstRect.x>=336 || expandedDstRect.y<84)))return;
                if(r==17 && !(id>=3 && id<=28))return;
                if(r>=11 && r<=14){
                    // Only the selected part's optional decal chooser carries
                    // runtime data. The preview is drawn from its own mesh.
                    const bool decal=(r==11 && id>=92 && id<=104) ||
                        (r==12 && id>=92 && id<=133) || (r==13 && id>=94 && id<=141) ||
                        (r==14 && id>=94 && id<=135);
                    if(!decal || w>166 || h>208)return;
                }
            }
            const int flight=(int)SDL_GetNumberProperty(SDL_GetGlobalProperties(),"view.cockpit",0);
            if(w==640 && h==196 && dstRect.y==284)panel=1;
            if(w==640 && h==172 && dstRect.y==308)panel=2;
            if(w==464 && h==159 && dstRect.x==89 && dstRect.y==321)panel=3;
            if(panel==3 && w==8 && h==8 && dstRect.y>=358 && dstRect.y<=369)++flightLights;
            if(flight==3 && w>=560 && h>=85 && dstRect.y>=135)panel=3;
            // Free-roam buggy and jet controls are separate presenters from the racing dashboards.
            if((flight==1||(flight==2 && !roadReady))&&dstRect.y>=205&&dstRect.y+h>=318&&w>6&&h>5){
                panel=flight;
                return;
            }
            if(panel && w>=560 && dstRect.y>=135)return;
            // Locator and map layers may be submitted before the background.
            const int race=int(SDL_GetNumberProperty(SDL_GetGlobalProperties(),"view.racing",0));
            const int px=expandedDstRect.x,py=expandedDstRect.y;
            if((flight==1||(flight==2 && !roadReady))&&w==4&&h==25&&py>=400)return;
            if((race==1||panel==1) && (
                (py>=180 && px>=380 && ((w==165&&h==33)||(w==172&&h==134)||(w==158&&h==34)||
                    (w>=9&&w<=12&&h>=9&&h<=12&&py<=350))) ||
                (py>=284 && ((w==18&&h==40)||(w==57&&h==19)||(w==48&&h==47)))))return;
            if((race==2||panel==2) && (
                (py>=208 && px>=340 && ((w==146&&h==26)||(w==150&&h==118)||(w==139&&h==27)||
                    (w>=8&&w<=10&&h>=8&&h<=10&&py<=366))) ||
                (py>=308 && ((w==17&&h==39)||(w==61&&h==14)||(w==39&&h==37)||((w==54||w==55)&&h==54)))))return;
            if((panel==3||flight==3) && py>=280 && (w==464||w==70||w==62||w==8||w==60||w==56||
                (w==64&&h==29)||(w==68&&(h==35||h==34))||(w==57&&h==44)))return;
        }
        // Only the full jet-ski plate. The animated gauges and hit masks
        // remain separate, unscaled 640x480 controls in the original space.
        if (surface->m_surface->w==640 && surface->m_surface->h==196 &&
            dstRect.x==0 && dstRect.y==284 && dstRect.w==640 && dstRect.h==196 &&
            srcRect.x==0 && srcRect.y==0 && srcRect.w==640 && srcRect.h==196) {
            const float scale=m_viewportTransform.scale;
            jetMargin=scale>0.f ? SDL_clamp((int)std::ceil(.5f*m_width/scale-320.f),0,256) : 0;
            expandedDstRect.x-=jetMargin;
            expandedDstRect.w+=2*jetMargin;
        }
	}

	Create2DTransformMatrix(
		expandedDstRect,
		m_viewportTransform.scale,
		m_viewportTransform.offsetX,
		m_viewportTransform.offsetY,
		m_uniforms.worldViewMatrix
	);

	CreateOrthographicProjection((float) m_width, (float) m_height, m_uniforms.projection);

	SceneLight fullBright = {{1, 1, 1, 1}, {0, 0, 0}, 0, {0, 0, 0}, 0};
	memcpy(&m_fragmentShadingData.lights, &fullBright, sizeof(SceneLight));
	m_fragmentShadingData.lightCount = 1;
	m_fragmentShadingData.color.r = static_cast<Uint8>(color.r * 255);
	m_fragmentShadingData.color.g = static_cast<Uint8>(color.g * 255);
	m_fragmentShadingData.color.b = static_cast<Uint8>(color.b * 255);
	m_fragmentShadingData.color.a = static_cast<Uint8>(SDL_clamp(color.a,0.f,1.f) * 255);
	m_fragmentShadingData.shininess = 0.0f;
	m_fragmentShadingData.useTexture = 2;
    if(jetMargin>=0) {
        m_fragmentShadingData.useTexture=5;
        m_fragmentShadingData.shininess=float(jetMargin);
    }
    if (textureId!=NO_TEXTURE_ID && srcRect.w>=450 && srcRect.h>=325 && SDL_GetBooleanProperty(SDL_GetGlobalProperties(),"isle.fixed",false))
        m_fragmentShadingData.shininess = -float(srcRect.w);
    if (textureId == NO_TEXTURE_ID && color.a < 0.f) {
        m_fragmentShadingData.useTexture = color.a < -2.5f ? 6 : color.a < -1.5f ? 4 : 3;
        m_fragmentShadingData.shininess = (float)m_height;
    }

	SDL_GPUTextureSamplerBinding bindings[2]={{tex,m_uiSampler},{sunMap,sunSampler}};
    SDL_BindGPUFragmentSamplers(m_renderPass,0,bindings,2);
	SDL_PushGPUVertexUniformData(m_cmdbuf, 0, &m_uniforms, sizeof(m_uniforms));
	SDL_PushGPUFragmentUniformData(m_cmdbuf, 0, &m_fragmentShadingData, sizeof(m_fragmentShadingData));
	SDL_GPUBufferBinding vertexBufferBinding = {m_uiMeshCache.vertexBuffer};
	SDL_BindGPUVertexBuffers(m_renderPass, 0, &vertexBufferBinding, 1);
	SDL_GPUBufferBinding indexBufferBinding = {m_uiMeshCache.indexBuffer};
	SDL_BindGPUIndexBuffer(m_renderPass, &indexBufferBinding, SDL_GPU_INDEXELEMENTSIZE_16BIT);

	SDL_Rect scissor;
	scissor.x = static_cast<int>(std::round(dstRect.x * m_viewportTransform.scale + m_viewportTransform.offsetX));
	scissor.y = static_cast<int>(std::round(dstRect.y * m_viewportTransform.scale + m_viewportTransform.offsetY));
	scissor.w = static_cast<int>(std::round(dstRect.w * m_viewportTransform.scale));
	scissor.h = static_cast<int>(std::round(dstRect.h * m_viewportTransform.scale));
    if(jetMargin>=0){ scissor.x=0;scissor.w=m_width; }
    if(album){
        scissor.x=int(SDL_roundf(m_viewportTransform.offsetX+147*m_viewportTransform.scale));
        scissor.w=int(SDL_roundf(332*m_viewportTransform.scale));
    }

	SDL_Rect fullViewport = {0, 0, m_width, m_height};
	if (SDL_GetRectIntersection(&scissor, &fullViewport, &scissor)) {
		SDL_SetGPUScissor(m_renderPass, &scissor);
		SDL_DrawGPUIndexedPrimitives(m_renderPass, m_uiMeshCache.indexCount, 1, 0, 0, 0);
	}

	SDL_SetGPUScissor(m_renderPass, &fullViewport);
}

void Direct3DRMSDL3GPURenderer::SetDither(bool dither)
{
}

void Direct3DRMSDL3GPURenderer::Download(SDL_Surface* target, const SDL_Rect& rect)
{
	if (!m_cmdbuf) {
		StartRenderPass(0, 0, 0, false);
	}
	if (m_renderPass) {
		SDL_EndGPURenderPass(m_renderPass);
		m_renderPass = nullptr;
	}

	const SDL_Rect srcRect = ToWindowRect(rect);
	const int width = srcRect.w;
	const int height = srcRect.h;

	SDL_GPUTextureRegion region = {};
	region.texture = m_transferTexture;
	region.x = srcRect.x;
	region.y = srcRect.y;
	region.w = width;
	region.h = height;
	region.d = 1;

	SDL_GPUTextureTransferInfo transferInfo = {};
	transferInfo.transfer_buffer = m_downloadBuffer;

	SDL_GPUCopyPass* copyPass = SDL_BeginGPUCopyPass(m_cmdbuf);
	SDL_DownloadFromGPUTexture(copyPass, &region, &transferInfo);
	SDL_EndGPUCopyPass(copyPass);

	WaitForPendingUpload();

	SDL_GPUFence* fence = SDL_SubmitGPUCommandBufferAndAcquireFence(m_cmdbuf);
	m_cmdbuf = nullptr;

	if (!fence || !SDL_WaitForGPUFences(m_device, true, &fence, 1)) {
		SDL_ReleaseGPUFence(m_device, fence);
		return;
	}
	SDL_ReleaseGPUFence(m_device, fence);

	void* downloadedData = SDL_MapGPUTransferBuffer(m_device, m_downloadBuffer, false);
	if (!downloadedData) {
		return;
	}

	SDL_Surface* renderedImage =
		SDL_CreateSurfaceFrom(width, height, SDL_PIXELFORMAT_XRGB8888, downloadedData, width * 4);

	SDL_BlitSurfaceScaled(renderedImage, nullptr, target, nullptr, SDL_SCALEMODE_NEAREST);
	SDL_DestroySurface(renderedImage);
	SDL_UnmapGPUTransferBuffer(m_device, m_downloadBuffer);
}
