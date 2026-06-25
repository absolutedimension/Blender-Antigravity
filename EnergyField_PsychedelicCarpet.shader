// EnergyField / PsychedelicCarpet
//
// Animated kaleidoscopic spawn-rune carpet for Sacred Forest.
// URP, mobile-tuned for Quest 3.  Same family as EnergyField/Kaleidoscope —
// IQ cosine palette + FBM noise + n-fold mirror fold — but configured for a
// flat ground-projected disc with radial alpha falloff.
//
// Usage:
//   Material → shader = "EnergyField/PsychedelicCarpet"
//   Drop on a flat circular MeshRenderer (lying in XZ plane, normal up).
//   Mesh UVs should be 0..1 over the disc bounding square (default UV
//   generators do this automatically for Quad/Plane primitives).

Shader "EnergyField/PsychedelicCarpet"
{
    Properties
    {
        [Header(Pattern)]
        _MirrorCount   ("Mirror Count",  Range(2, 16))  = 8
        _Iterations    ("FBM Iterations",Range(1, 6))   = 4
        _Scale         ("Pattern Scale", Range(0.3, 5)) = 1.6
        _Speed         ("Anim Speed",    Range(0, 2))   = 0.35
        _SwirlSpeed    ("Swirl Speed",   Range(-2, 2))  = 0.25
        _Warp          ("Domain Warp",   Range(0, 2))   = 0.45

        [Header(IQ Cosine Palette)]
        _ColorA ("A (offset)", Color) = (0.5, 0.5, 0.5, 1)
        _ColorB ("B (amp)",    Color) = (0.5, 0.5, 0.5, 1)
        _ColorC ("C (freq)",   Color) = (1.0, 1.0, 1.0, 1)
        _ColorD ("D (phase)",  Color) = (0.0, 0.33, 0.67, 1)

        [Header(Glow)]
        _Brightness   ("Brightness",   Range(0, 8))   = 3.0
        _CenterBoost  ("Center Boost", Range(0, 4))   = 1.6
        _EdgeFade     ("Edge Fade",    Range(0.5, 6)) = 2.4
        _RimGlow      ("Rim Glow",     Range(0, 2))   = 0.6

        [Header(Audio Sync (optional))]
        _BeatIntensity ("Beat (driven)", Range(0,2)) = 0
        _Pulse         ("Pulse (driven)",Range(0,2)) = 0
    }

    SubShader
    {
        Tags
        {
            "RenderType"      = "Transparent"
            "Queue"           = "Transparent"
            "RenderPipeline"  = "UniversalPipeline"
            "IgnoreProjector" = "True"
        }
        LOD 100
        Cull Off
        ZWrite Off
        Blend SrcAlpha One                          // additive — glows on dark ground

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma vertex   vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ DOTS_INSTANCING_ON

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float  _MirrorCount;
                float  _Iterations;
                float  _Scale;
                float  _Speed;
                float  _SwirlSpeed;
                float  _Warp;
                float4 _ColorA;
                float4 _ColorB;
                float4 _ColorC;
                float4 _ColorD;
                float  _Brightness;
                float  _CenterBoost;
                float  _EdgeFade;
                float  _RimGlow;
                float  _BeatIntensity;
                float  _Pulse;
            CBUFFER_END

            // Globals driven by SacredForestLifeController
            float _LifeTime;     // seconds since spawn
            float _LifePulse;    // 0..1 slow heartbeat
            float _LifeBeat;     // 0..1 fast beat (audio-reactive optional)

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv         : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionHCS : SV_POSITION;
                float2 uv          : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            // ────────────────── Hash + value-noise FBM ──────────────────
            float hash21(float2 p)
            {
                p = frac(p * float2(123.34, 345.45));
                p += dot(p, p + 34.345);
                return frac(p.x * p.y);
            }

            float vnoise(float2 p)
            {
                float2 i = floor(p);
                float2 f = frac(p);
                float a = hash21(i);
                float b = hash21(i + float2(1, 0));
                float c = hash21(i + float2(0, 1));
                float d = hash21(i + float2(1, 1));
                float2 u = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(a, b, u.x), lerp(c, d, u.x), u.y);
            }

            float fbm(float2 p, int oct)
            {
                float v = 0.0;
                float amp = 0.5;
                for (int i = 0; i < 6; i++)
                {
                    if (i >= oct) break;
                    v   += amp * vnoise(p);
                    p   *= 2.02;
                    amp *= 0.5;
                }
                return v;
            }

            // IQ cosine palette
            float3 palette(float t, float3 a, float3 b, float3 c, float3 d)
            {
                return a + b * cos(6.28318 * (c * t + d));
            }

            // ────────────────────── Vertex / Fragment ───────────────────
            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);
                OUT.positionHCS = TransformObjectToHClip(IN.positionOS.xyz);
                OUT.uv          = IN.uv;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);

                // Centered UV in [-1, 1]
                float2 uv = IN.uv * 2.0 - 1.0;
                float  r  = length(uv);

                // Discard outside the disc
                if (r > 1.0) return half4(0,0,0,0);

                float t = (_LifeTime > 0.0 ? _LifeTime : _Time.y) * _Speed;

                // Polar
                float ang = atan2(uv.y, uv.x);
                ang += t * _SwirlSpeed;

                // n-fold mirror fold (kaleidoscope)
                float n = max(2.0, _MirrorCount);
                float seg = 6.28318 / n;
                ang = abs(((ang % seg + seg) % seg) - seg * 0.5);

                // Reproject to cartesian for noise sampling
                float2 p = float2(cos(ang), sin(ang)) * r * _Scale;

                // Domain warp
                float2 q = p + _Warp * float2(
                    fbm(p * 1.7 + t * 0.6,    int(_Iterations)),
                    fbm(p * 1.9 - t * 0.55,   int(_Iterations))
                );

                // Main FBM
                float v = fbm(q + t * 0.45, int(_Iterations));

                // Palette mapped on FBM + radial term
                float3 col = palette(
                    v + r * 0.6 + t * 0.08,
                    _ColorA.rgb, _ColorB.rgb, _ColorC.rgb, _ColorD.rgb
                );

                // Brightness & center boost
                float center = saturate(1.0 - r);
                col *= _Brightness * (1.0 + _CenterBoost * pow(center, 3.0));

                // Soft rim
                float rim = pow(saturate(1.0 - abs(r - 0.92) * 8.0), 2.0);
                col += rim * _RimGlow * _ColorD.rgb * 2.0;

                // Pulse / beat from C# globals + per-material props
                float pulse = saturate(_Pulse + _LifePulse + 0.4 * _LifeBeat + 0.4 * _BeatIntensity);
                col *= 1.0 + 0.45 * pulse;

                // Radial alpha — disc fades smoothly into surroundings
                float alpha = pow(saturate(1.0 - r), _EdgeFade);

                return half4(col, alpha);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
