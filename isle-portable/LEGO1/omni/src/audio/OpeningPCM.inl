// The real-time openings can run without a legacy Smacker presenter.
// Read only the two matching PCM actions from the owner's local INTRO.SI.
// Keep the original movie groups for skip/finish messages and the stock fallback.
#include <SDL3/SDL_iostream.h>
#include <SDL3/SDL_properties.h>
#include <string>
#include <vector>

namespace {
struct OpeningPCM {
    std::vector<Uint8> data;
    ma_audio_buffer pcm{};
    ma_sound voice{};
    bool loaded = false;
    bool playing = false;

    void close()
    {
        SDL_SetNumberProperty(SDL_GetGlobalProperties(), "isle.intro.pcm", 0);
        if (loaded) {
            ma_sound_uninit(&voice);
            ma_audio_buffer_uninit(&pcm);
        }
        loaded = playing = false;
        data.clear();
    }

    bool read(Uint32 id, Uint32& rate, Uint32& channels)
    {
        SDL_IOStream* input = nullptr;
        for (const char* root : {MxOmni::GetHD(), MxOmni::GetCD()}) {
            if (root && *root)
                input = SDL_IOFromFile((std::string(root) + "/LEGO/Scripts/INTRO.SI").c_str(), "rb");
            if (input) break;
        }
        if (!input) return false;
        const auto length = SDL_GetIOSize(input);
        if (length < 26 || length > 256*1024*1024) { SDL_CloseIO(input); return false; }
        std::vector<Uint8> bytes(size_t(length), 0);
        const auto n = SDL_ReadIO(input, bytes.data(), bytes.size());
        SDL_CloseIO(input);
        if (n != bytes.size()) return false;
        auto u16 = [](const Uint8* p) { return Uint32(p[0]) | (Uint32(p[1])<<8); };
        auto u32 = [&](const Uint8* p) { return u16(p) | (u16(p+2)<<16); };
        Uint32 expected=0;
        for (size_t i=0;i+22<=n;++i) {
            const Uint8* p=bytes.data()+i;
            if (p[0]!='M' || SDL_memcmp(p,"MxCh",4)!=0 || u32(p+10)!=id) continue;
            const auto size=u32(p+4);
            if (size < 14 || size > n-i-8) continue;
            const Uint8* chunk=p+22;
            const Uint32 count=size-14;
            if (u32(p+14)==0xffffffffu) {
                if (count<20 || expected || u16(chunk)!=1 || u16(chunk+14)!=16) return false;
                rate=u32(chunk+4);
                channels=u16(chunk+2);
                expected=u32(chunk+16);
                if (!expected || expected>32*1024*1024 || rate<8000 || rate>96000 ||
                    !channels || channels>2 || u16(chunk+12)!=channels*2) return false;
                data.reserve(expected);
            } else if (expected) {
                if (u16(p+8)&2) break;
                if (count>expected-data.size()+1) return false;
                data.insert(data.end(),chunk,chunk+SDL_min(count,expected-Uint32(data.size())));
            }
            i+=size+7;
        }
        // The RIFF count includes the 4-byte length field. A final odd
        // payload byte is not a complete 16-bit sample (logo action 7).
        if (!expected || data.size()+5<expected || data.empty()) return false;
        data.resize(data.size()/(2*channels)*(2*channels));
        return !data.empty();
    }
};
OpeningPCM opening;
}

void MxSoundManager::StopOpening()
{
    AUTOLOCK(m_criticalSection);
    opening.close();
}

void MxSoundManager::StartOpening(MxU32 id)
{
    AUTOLOCK(m_criticalSection);
    opening.close();
    Uint32 hz=0, channels=0;
    if (!m_stream || (id!=7 && id!=11) || !opening.read(id,hz,channels)) {
        SDL_Log("Opening %u using native presenter audio",unsigned(id));
        return;
    }
    auto config=ma_audio_buffer_config_init(ma_format_s16,channels,opening.data.size()/(channels*2),opening.data.data(),nullptr);
    config.sampleRate=hz;
    if (ma_audio_buffer_init(&config,&opening.pcm)!=MA_SUCCESS) return;
    if (ma_sound_init_from_data_source(GetEngine(),&opening.pcm,MA_SOUND_FLAG_NO_SPATIALIZATION,nullptr,&opening.voice)!=MA_SUCCESS) {
        ma_audio_buffer_uninit(&opening.pcm);
        return;
    }
    opening.loaded=true;
    ma_sound_set_volume(&opening.voice,GetAttenuation(GetVolume()));
    if (ma_sound_start(&opening.voice)!=MA_SUCCESS) { opening.close(); return; }
    opening.playing=true;
    SDL_SetNumberProperty(SDL_GetGlobalProperties(),"isle.intro.pcm",id);
    SDL_Log("Opening %u PCM %u Hz %u frames",unsigned(id),hz,Uint32(opening.data.size()/(2*channels)));
}
