// The first helper reads six frames from measure.txt. The second reads
// the fourteen straight-on and profile views prepared by lineup.py.
{
    const auto props = SDL_GetGlobalProperties();
    if (SDL_GetNumberProperty(props, "film.run", 0)) {
        static const char* route = SDL_getenv("ROUTE");
        static SDL_IOStream* input = route ? SDL_IOFromFile(route, "rb") : nullptr;
        static int frame = 0;
        char line[256] = {};
        size_t n = 0;
        while (input && n + 1 < sizeof(line) && SDL_ReadIO(input, line + n, 1) == 1) {
            if (line[n++] == '\n') break;
        }
        float x, y, z, u, v, w, focal, seconds, hour = 10;
        if (std::sscanf(line, "%f %f %f %f %f %f %f %f %f", &x, &y, &z,
                       &u, &v, &w, &focal, &seconds, &hour) >= 8) {
            float dx = u - x, dy = v - y, dz = w - z;
            const float len = SDL_sqrtf(dx*dx + dy*dy + dz*dz);
            dx /= len; dy /= len; dz /= len;
            const float d = SDL_sqrtf(dx*dx + dz*dz);
            D3DRMMATRIX4D m = {
                {dz/d, 0, -dx/d, 0}, {-dx*dy/d, d, -dz*dy/d, 0},
                {dx, dy, dz, 0}, {x, y, z, 1}
            };
            memcpy(cameraWorld, m, sizeof(m));
            m_projectionMatrix[1][1] = focal;
            m_projectionMatrix[0][0] = focal * m_renderer->GetHeight() / m_renderer->GetWidth();
            m_renderer->SetProjection(m_projectionMatrix, m_front, m_back);
            SDL_SetBooleanProperty(props, "view.directed", true);
            SDL_SetNumberProperty(props, "take", ++frame);
            SDL_SetFloatProperty(props, "sun.shot", hour);
            SDL_SetFloatProperty(props, "view.pitch", 0);
            SDL_SetFloatProperty(props, "view.target", 0);
#ifdef RB_PORTRAIT
            SDL_SetFloatProperty(props, "rebrick.time", seconds);
#endif
        }
        else {
            if (input) SDL_CloseIO(input);
            input = nullptr;
            SDL_SetNumberProperty(props, "take", 0);
            SDL_SetBooleanProperty(props, "film.done", true);
        }
    }
}
