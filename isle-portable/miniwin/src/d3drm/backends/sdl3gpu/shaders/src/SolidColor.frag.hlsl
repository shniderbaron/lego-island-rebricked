#include "Common.hlsl"
struct FS_Output { float4 Color : SV_Target0; };
cbuffer FragmentShadingData : register(b0, space3)
{
    SceneLight lights[3];
    int lightCount;
    float Shininess;
    uint ColorRaw;
    int UseTexture;
    float4x4 view;
    float4 sky;
};
Texture2D<float4> Albedo : register(t0, space2);
SamplerState Film : register(s0, space2);
float3 unit(float3 v) { return v * rsqrt(max(dot(v,v),0.000001)); }
FS_Output main(FS_Input i)
{
    FS_Output o;
    if (UseTexture == 3) {
        float y = saturate(i.Position.y / max(1.,Shininess));
        float3 horizon = lerp(sky.rgb,float3(.90,.97,1.),.60);
        float3 zenith = sky.rgb * float3(.69,.86,1.03);
        o.Color = float4(lerp(zenith,horizon,smoothstep(-.12,.56,y)),1.);
        return o;
    }
    float4 base = float4(ColorRaw & 255, (ColorRaw >> 8) & 255, (ColorRaw >> 16) & 255, ColorRaw >> 24) / 255.;
    if (UseTexture == 2) {
        float4 ui = Albedo.SampleLevel(Film, i.TexCoord, 0);
        o.Color = float4(ui.rgb * base.rgb, ui.a * base.a);
        return o;
    }
    if (UseTexture == 1) {
        float4 tex = Albedo.Sample(Film, i.TexCoord);
        base *= tex;
    }
    float3 n = unit(i.Normal);
    // The legacy vertex path passes camera-space position and world-space normals.
    float3 v = unit(mul(-i.WorldPosition, (float3x3)view));
    float3 p = mul(i.WorldPosition - mul(view,float4(0,0,0,1)).xyz, (float3x3)view);
    float3 indirect = 0, key = 0, gloss = 0;
    float rough = saturate(Shininess / 32.);
    for (int l=0; l<lightCount; ++l) {
        float3 c = lights[l].color.rgb;
        if (lights[l].direction.w == 0 && lights[l].position.w == 0) {
            indirect += c;
            continue;
        }
        float3 direction = unit(lights[l].direction.w == 1 ? -lights[l].direction.xyz : lights[l].position.xyz-p);
        float ndl = saturate(dot(n,direction));
        key += c * ndl;
        float highlight = pow(saturate(dot(n,unit(direction+v))), lerp(46.,106.,rough));
        gloss += highlight * (0.15+0.37*rough) * c * saturate(ndl*5.);
    }
    float hemi = saturate(n.y*.5+.5);
    float3 bounce = lerp(float3(.98,.84,.76),float3(.87,.955,1.1),hemi);
    float3 light = indirect*bounce + key*float3(1.055,1.015,.96);
    // The original art already contains painted highlights and shadows. Keep
    // bright surfaces below clipping and give backlit faces some skylight.
    float outside = (sky.b > sky.r+.15 && sky.g > sky.r+.09) ? 1. : 0.;
    float3 softened = .32*bounce + .49*light;
    softened = softened / max(1., max(softened.r,max(softened.g,softened.b)) / 1.03);
    light = lerp(light,softened,outside);
    light = max(light,0.32*bounce) + float3(.022,.032,.044)*hemi;
    if (lightCount == 0) light = 1.;
    float fresnel = pow(1.0-saturate(abs(dot(n,v))),4.);
    float3 refl = float3(.70,.85,1.) * fresnel * (.04+.065*hemi);
    float3 rgb = base.rgb * light + (gloss + refl) * (UseTexture == 1 ? .52 : 1.);
    // Soft shoulder on bright bricks preserves saturated colors without hard white clipping.
    float3 extra = max(0.,rgb-.86);
    rgb = min(rgb,.86)+extra/(1.+extra*6.);
    float distanceFade = .25*smoothstep(28.,140.,length(i.WorldPosition));
    rgb = lerp(rgb,lerp(sky.rgb,float3(.90,.97,1.),outside*.6),distanceFade*sky.w);
    o.Color = float4(saturate(rgb),base.a);
    return o;
}
