// Sample the brick colours and title plate from the player's local intro at startup.
// No source frames, artwork or sound data are included in this file.
#include <smacker.h>

static char brickPrint[60][60];

static bool FillBrandPlate(Uint8* rgba, int pitch, int size)
{
    SDL_IOStream* stream = SDL_IOFromFile("GameData/LEGO/Scripts/INTRO.SI", "rb");
    if (!stream) return false;
    const Sint64 length = SDL_GetIOSize(stream);
    if (length < 26 || length > 256 * 1024 * 1024) {
        SDL_CloseIO(stream);
        return false;
    }
    std::vector<Uint8> bytes(static_cast<size_t>(SDL_min(length, Sint64(16 * 1024 * 1024))), 0);
    const size_t n = SDL_ReadIO(stream, bytes.data(), bytes.size());
    SDL_CloseIO(stream);
    if (n != bytes.size() || size < 2 || !rgba) return false;
    const auto read32 = [](const Uint8* p) {
        return Uint32(p[0]) | Uint32(p[1]) << 8 | Uint32(p[2]) << 16 | Uint32(p[3]) << 24;
    };
    // Reassemble action 6 from interleaved MxCh packets.
    std::vector<Uint8> movie;
    for (size_t i = 0; i + 22 <= n; ++i) {
        const auto p = bytes.data() + i;
        if (p[0] != 'M' || SDL_memcmp(p, "MxCh", 4) || read32(p + 10) != 6) continue;
        Uint32 len = read32(p + 4);
        if (len < 14 || len > n - i - 8) return false;
        if (p[8] & 2) break;
        if (movie.size() + len - 14 > 12 * 1024 * 1024) return false;
        movie.insert(movie.end(), p + 22, p + 8 + len);
        i += len + 7;
    }
    if (movie.size() < 104 || SDL_memcmp(movie.data(), "SMK2", 4) ||
        read32(movie.data() + 4) != 320 || read32(movie.data() + 8) != 240 ||
        read32(movie.data() + 12) <= 110 || read32(movie.data() + 12) > 240) return false;
    smk clip = smk_open_memory(movie.data(), static_cast<unsigned long>(movie.size()));
    if (!clip) return false;
    struct CloseMovie {
        smk handle;
        ~CloseMovie() { smk_close(handle); }
    } closer{clip};
    smk_enable_video(clip, 1);
    for (int t = 0; t <= 110; ++t) {
        int status = t ? smk_next(clip) : smk_first(clip);
        if (status != SMK_MORE && status != SMK_LAST) return false;
        if (t != 110) continue;
        const auto pal = smk_get_palette(clip);
        const auto pix = smk_get_video(clip);
        if (!pal || !pix) return false;
        auto rgb = [&](int x, int y) { return pal + 3 * pix[y * 320 + x]; };
        // The final title is evenly lit. Average over each projected stud so
        // specular highlights in the earlier animation cannot skew the colours.
        for (int y = 0; y < 60; ++y) {
            for (int x = 0; x < 60; ++x) {
                const int cx = 73 + (2 * x + 1) * 167 / 120;
                const int cy = 37 + (2 * y + 1) * 163 / 120;
                int r = 0, g = 0, b = 0;
                for (int j = cy - 1; j <= cy + 1; ++j) {
                    for (int i = cx - 1; i <= cx + 1; ++i) {
                        const auto p = rgb(i, j);
                        r += p[0]; g += p[1]; b += p[2];
                    }
                }
                brickPrint[y][x] = (x == 0 || y == 0 || x == 59 || y == 59) ? 'B' :
                    b > 115 * 9 ? 'W' : g > 85 * 9 && b < 65 * 9 ? 'Y' :
                    r > 80 * 9 && r * 5 > g * 9 ? 'R' : 'B';
            }
        }
        for (int y = 0; y < size; ++y) {
            const float v = 40 + y * 157.f / (size - 1);
            const int iy = int(v);
            const float fy = v - iy;
            auto dst = rgba + y * pitch;
            for (int x = 0; x < size; ++x, dst += 4) {
                const float u = 78 + x * 156.f / (size - 1);
                const int ix = int(u);
                const float fx = u - ix;
                for (int c = 0; c < 3; ++c) {
                    const float a = rgb(ix, iy)[c] * (1 - fx) + rgb(ix + 1, iy)[c] * fx;
                    const float b = rgb(ix, iy + 1)[c] * (1 - fx) + rgb(ix + 1, iy + 1)[c] * fx;
                    dst[c] = Uint8(a * (1 - fy) + b * fy + 0.5f);
                }
                dst[3] = 255;
            }
        }
    }
    return true;
}
