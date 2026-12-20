// Match the little-endian record schema in snapshot.py. Export each
// mesh once, before the gameplay renderer substitutes any scenery.
if (inSun && SDL_GetNumberProperty(SDL_GetGlobalProperties(), "take", 0) == 4 &&
    m_meshs[meshId].meshGroup) {
    static FILE* stream = fopen("snapshot.dat", "wb");
    if (!stream) return;
    auto& mesh = *m_meshs[meshId].meshGroup;
    char names[128] = {};
    SDL_strlcpy(names, appearance.label, 64);
    SDL_strlcpy(names + 64, appearance.paint, 64);
    fwrite(names, sizeof(names), 1, stream);
    fwrite(worldMatrix, 64, 1, stream);
    fwrite(&appearance.color, 4, 1, stream);
    const unsigned nv = unsigned(mesh.vertices.size()), ni = unsigned(mesh.indices.size());
    fwrite(&nv, 4, 1, stream);
    fwrite(&ni, 4, 1, stream);
    static_assert(sizeof(mesh.vertices[0]) == 32, "Update snapshot.py for this vertex format");
    fwrite(mesh.vertices.data(), 32, nv, stream);
    for (auto i : mesh.indices) {
        const unsigned id = unsigned(i);
        fwrite(&id, 4, 1, stream);
    }
    SDL_Surface* img = nullptr;
    if (mesh.texture) {
        auto* surface = static_cast<DirectDrawSurfaceImpl*>(
            static_cast<Direct3DRMTextureImpl*>(mesh.texture)->m_surface);
        if (surface) img = SDL_ConvertSurface(surface->m_surface, SDL_PIXELFORMAT_RGBA32);
    }
    const int width = img ? img->w : 0, height = img ? img->h : 0;
    fwrite(&width, 4, 1, stream);
    fwrite(&height, 4, 1, stream);
    if (img) {
        for (int i = 0; i < height; i++)
            fwrite(static_cast<char*>(img->pixels) + i * img->pitch, width * 4, 1, stream);
        SDL_DestroySurface(img);
    }
    fflush(stream);
}
