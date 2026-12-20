// SubmitDraw, colour pass only. A visible placement guide is always queued
// by the retained-mode viewport in the transparent pass (finish 26).
// Reuse its exact vertex/index buffers, even for compound parts. The copy
// has its own depth-tested opaque appearance. Resume the normal guide below.
if (appearance.finish == 26 && paintedRoom >= 11 && paintedRoom <= 14 &&
    previewLens[2][3] > 0.f && mesh.meshGroup && mesh.indexCount) {
    const auto props = SDL_GetGlobalProperties();
    const float radius = SDL_GetFloatProperty(props, "room.preview.radius", 0.f);
    if (radius > .0001f) {
        const float center[3] = {
            SDL_GetFloatProperty(props, "room.preview.x", 0.f),
            SDL_GetFloatProperty(props, "room.preview.y", 0.f),
            SDL_GetFloatProperty(props, "room.preview.z", 0.f)
        };
        // Coordinates are the optical centres in buildKit.py. The last
        // column is the radius of the largest ball inside each bezel,
        // allowing for perspective on the outer edge of the room.
        struct Display { float x, y, front, radius; };
        static constexpr Display displays[] = {
            {72.5f, 69.5f, 67.f, 21.5f}, {104.f, 51.f, 61.f, 24.f},
            {71.f, 79.f, 52.f, 38.f}, {76.5f, 115.f, 88.f, 12.4f}
        };
        const auto& d = displays[paintedRoom - 11];
        const float depth = SDL_expf(-d.front / 680.f);
        const float scale = d.radius * depth / radius;
        const float yaw = float(SDL_GetTicks() % 5000) * (6.283185307f / 5000.f);
        const float c = SDL_cosf(yaw), s = SDL_sinf(yaw);
        // Tilt down slightly to reveal top studs even on horizontal plates.
        const float tilt = .31f, u = SDL_cosf(tilt), v = SDL_sinf(tilt);
        D3DRMMATRIX4D turn = {
            {scale*c, -scale*s*v, -scale*s*u, 0},
            {0, scale*u, -scale*v, 0},
            {scale*s, scale*c*v, scale*c*u, 0},
            {(d.x-320.f)*depth, (196.f-d.y)*depth, 680.f*depth, 1}
        };
        for (int i = 0; i < 3; ++i)
            for (int j = 0; j < 3; ++j) turn[3][j] -= center[i]*turn[i][j];

        ViewportUniforms preview{};
        SDL_memcpy(preview.projection, previewLens, sizeof(previewLens));
        D3DRMMatrixMultiply(preview.worldViewMatrix, worldMatrix, turn);
        Matrix3x3 normals;
        D3DRMMatrixInvertForNormal(normals, preview.worldViewMatrix);
        PackNormalMatrix(normals, preview.normalMatrix);

        // Guard against stale ROI bounds during a part swap. This tests
        // coordinates before the QA camera pan, in the local display lens.
        const float halfW[] = {43.f, 40.f, 50.f, 32.f};
        const float halfH[] = {26.f, 29.f, 50.f, 15.f};
        bool inside = true;
        for (auto idx : mesh.meshGroup->indices) {
            const auto& p = mesh.meshGroup->vertices[idx].position;
            const auto a = TransformPoint({p.x, p.y, p.z}, preview.worldViewMatrix);
            if (!(a.z > 1.f)) { inside = false; break; }
            const float dx = 320.f + 680.f*a.x/a.z - d.x;
            const float dy = 196.f - 680.f*a.y/a.z - d.y;
            if (SDL_fabsf(dx) > halfW[paintedRoom-11] ||
                SDL_fabsf(dy) > halfH[paintedRoom-11] ||
                (paintedRoom == 13 && dx*dx + dy*dy > 2500.f)) {
                inside = false;
                break;
            }
        }
        if (inside) {
            auto shade = m_fragmentShadingData;
            shade.useTexture = 7;
            shade.shininess = 0.f;
            shade.color = {249, 59, 43, 255};
            shade.params[0] = float(paintedRoom);
            shade.params[2] = shade.params[3] = 0.f;
            SDL_memset(shade.sunlight, 0, sizeof(shade.sunlight));
            SDL_GPUSampler* sampler = m_sampler;
            SDL_GPUTextureSamplerBinding sources[2] = {{m_dummyTexture,sampler},{sunMap,sunSampler}};
            SDL_GPUBufferBinding vb = {mesh.vertexBuffer}, ib = {mesh.indexBuffer};
            SDL_BindGPUGraphicsPipeline(m_renderPass, m_opaquePipeline);
            SDL_BindGPUFragmentSamplers(m_renderPass, 0, sources, 2);
            SDL_PushGPUVertexUniformData(m_cmdbuf, 0, &preview, sizeof(preview));
            SDL_PushGPUFragmentUniformData(m_cmdbuf, 0, &shade, sizeof(shade));
            SDL_BindGPUVertexBuffers(m_renderPass, 0, &vb, 1);
            SDL_BindGPUIndexBuffer(m_renderPass, &ib, SDL_GPU_INDEXELEMENTSIZE_16BIT);
            SDL_DrawGPUIndexedPrimitives(m_renderPass, static_cast<Uint32>(mesh.indexCount), 1, 0, 0, 0);
            SDL_BindGPUGraphicsPipeline(m_renderPass, m_transparentPipeline);
        }
    }
}
