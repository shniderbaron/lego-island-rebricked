// The existing F12 readback gives us the resolved game window. lineup.py
// expects one 1280 x 720 BGRA frame per camera position, in capture.raw.
const size_t size = size_t(m_width) * m_height * 4;
void* converted = bgra ? nullptr : SDL_malloc(size);
if (bgra || (converted &&
    SDL_ConvertPixels(m_width, m_height, SDL_PIXELFORMAT_RGBA32, pixels, m_width * 4,
                      SDL_PIXELFORMAT_BGRA32, converted, m_width * 4))) {
    const Sint64 row = SDL_GetNumberProperty(SDL_GetGlobalProperties(), "take", 0);
    SDL_IOStream* output = SDL_IOFromFile("capture.raw", row == 1 ? "wb" : "ab");
    if (output) {
        SDL_WriteIO(output, bgra ? pixels : converted, size);
        SDL_CloseIO(output);
    }
}
SDL_free(converted);
SDL_SetNumberProperty(SDL_GetGlobalProperties(), "take", 0);
