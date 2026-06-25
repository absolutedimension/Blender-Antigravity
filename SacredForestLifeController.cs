using UnityEngine;

/// <summary>
/// Drives "alive" motion across every Sacred Forest material via global
/// shader uniforms — lightweight (one Update, no per-object work).
///
/// Globals it sets every frame (read by carpet shader & any other forest
/// shader that opts in):
///   • _LifeTime  — seconds since the controller enabled (synchronised
///                  for all materials so their animations stay in lock-step)
///   • _LifePulse — slow heart-beat in [0..1], two superimposed sines
///   • _LifeBeat  — short ramp impulse triggered every <see cref="beatInterval"/>
///                  (think a quiet drum at the centre of the forest)
///
/// Also gently animates emission strength on selected mesh renderers
/// (path / leaves / fireflies / moon halo) by setting their
/// `_EmissionStrength` material float — works against URP/Lit emissive
/// materials *and* the carpet shader's `_BeatIntensity` slider.
/// </summary>
[DisallowMultipleComponent]
public sealed class SacredForestLifeController : MonoBehaviour
{
    [Header("Pulse")]
    [Tooltip("Period (s) of the slow background heartbeat.")]
    public float pulsePeriod = 6.5f;

    [Tooltip("Period (s) of the secondary harmonic — superimposed on top.")]
    public float pulsePeriodFast = 2.7f;

    [Tooltip("How strongly emission tracks the pulse on path/leaves/fireflies.")]
    [Range(0f, 1f)] public float emissionPulseDepth = 0.35f;

    [Header("Beat")]
    [Tooltip("Interval (s) between forest 'breaths'.")]
    public float beatInterval = 5.0f;

    [Tooltip("How long each beat decays.")]
    public float beatDecay = 0.9f;

    [Header("Renderers to pulse (auto-discovered if empty)")]
    public Renderer[] pulseRenderers;

    // Internal
    static readonly int ID_LifeTime  = Shader.PropertyToID("_LifeTime");
    static readonly int ID_LifePulse = Shader.PropertyToID("_LifePulse");
    static readonly int ID_LifeBeat  = Shader.PropertyToID("_LifeBeat");
    static readonly int ID_Emission  = Shader.PropertyToID("_EmissionStrength");
    static readonly int ID_Emission2 = Shader.PropertyToID("_EmissionIntensity"); // some URP variants

    float _t0;
    float _nextBeat;
    float _beatLevel;

    // Cache base emission per material, set on enable so we modulate around it.
    System.Collections.Generic.Dictionary<Material, float> _baseEmission;

    void OnEnable()
    {
        _t0 = Time.time;
        _nextBeat = beatInterval;
        _beatLevel = 0f;

        if (pulseRenderers == null || pulseRenderers.Length == 0)
            DiscoverEmissiveRenderers();

        CacheBaseEmissions();
    }

    void OnDisable()
    {
        // Restore emissions
        if (_baseEmission != null)
        {
            foreach (var kv in _baseEmission)
            {
                if (kv.Key == null) continue;
                if (kv.Key.HasProperty(ID_Emission))  kv.Key.SetFloat(ID_Emission,  kv.Value);
                if (kv.Key.HasProperty(ID_Emission2)) kv.Key.SetFloat(ID_Emission2, kv.Value);
            }
            _baseEmission.Clear();
        }
        Shader.SetGlobalFloat(ID_LifeBeat, 0f);
        Shader.SetGlobalFloat(ID_LifePulse, 0f);
    }

    void Update()
    {
        float t = Time.time - _t0;
        Shader.SetGlobalFloat(ID_LifeTime, t);

        // Two-sine heartbeat in [0..1]
        float a = 0.5f + 0.5f * Mathf.Sin(t * (Mathf.PI * 2f / pulsePeriod));
        float b = 0.5f + 0.5f * Mathf.Sin(t * (Mathf.PI * 2f / pulsePeriodFast) + 1.3f);
        float pulse = Mathf.Clamp01(0.6f * a + 0.4f * b);
        Shader.SetGlobalFloat(ID_LifePulse, pulse);

        // Beat
        if (t >= _nextBeat)
        {
            _beatLevel = 1f;
            _nextBeat = t + beatInterval;
        }
        _beatLevel = Mathf.Max(0f, _beatLevel - Time.deltaTime / beatDecay);
        Shader.SetGlobalFloat(ID_LifeBeat, _beatLevel);

        // Modulate emission on selected materials around their base values
        if (_baseEmission != null && emissionPulseDepth > 0f)
        {
            float k = 1f + emissionPulseDepth * (pulse - 0.5f) * 2f
                        + 0.5f * emissionPulseDepth * _beatLevel;
            foreach (var kv in _baseEmission)
            {
                var mat = kv.Key;
                if (mat == null) continue;
                float baseV = kv.Value;
                if (mat.HasProperty(ID_Emission))  mat.SetFloat(ID_Emission,  baseV * k);
                if (mat.HasProperty(ID_Emission2)) mat.SetFloat(ID_Emission2, baseV * k);
            }
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    void DiscoverEmissiveRenderers()
    {
        var found = new System.Collections.Generic.List<Renderer>();
        foreach (var r in GetComponentsInChildren<Renderer>(includeInactive: true))
        {
            if (r == null) continue;
            // Heuristic: name contains a known emissive keyword
            string n = r.gameObject.name.ToLowerInvariant();
            if (n.Contains("path")     || n.Contains("leaf")  ||
                n.Contains("firefly")  || n.Contains("flower")||
                n.Contains("crystal")  || n.Contains("glow")  ||
                n.Contains("moon")     || n.Contains("strand")||
                n.Contains("blossom")  || n.Contains("lily"))
            {
                found.Add(r);
            }
        }
        pulseRenderers = found.ToArray();
    }

    void CacheBaseEmissions()
    {
        _baseEmission = new System.Collections.Generic.Dictionary<Material, float>();
        if (pulseRenderers == null) return;
        foreach (var r in pulseRenderers)
        {
            if (r == null) continue;
            foreach (var mat in r.sharedMaterials)
            {
                if (mat == null || _baseEmission.ContainsKey(mat)) continue;
                if (mat.HasProperty(ID_Emission))
                    _baseEmission[mat] = mat.GetFloat(ID_Emission);
                else if (mat.HasProperty(ID_Emission2))
                    _baseEmission[mat] = mat.GetFloat(ID_Emission2);
                else
                    _baseEmission[mat] = 0f;
            }
        }
    }
}
