using UnityEngine;

/// <summary>
/// Swaps the active Skybox while the Sacred Forest environment is visible.
///
/// Drop this on SacredForest_Root.  Whenever the root is enabled
/// (spawn / journey-end), <c>RenderSettings.skybox</c> is replaced with
/// <see cref="forestSkybox"/>; when the root is disabled (journey-start
/// via the existing <c>hideDuringJourney[]</c> mechanism) the original
/// skybox is restored — so each journey's own skybox override (Dance's
/// StarryNight, Cosmic's default, …) still works untouched.
///
/// Pattern mirrors <c>CosmicJourneyController.skyboxOverride</c> but
/// inverted: forest is the *base* environment, journeys are transient.
/// </summary>
[DisallowMultipleComponent]
public sealed class SacredForestEnvironmentController : MonoBehaviour
{
    [Tooltip("Skybox shown while Sacred Forest is the active environment. " +
             "Recommended: Assets/_App/DanceJourney/StarryNight_Skybox.mat " +
             "(EnergyField/StarryNight shader).")]
    public Material forestSkybox;

    [Tooltip("Ambient light tint while the forest is active (cool moonlit blue).")]
    public Color forestAmbient = new Color(0.10f, 0.16f, 0.30f, 1f);

    [Tooltip("Optional: directional 'moonlight' transform to enable/disable " +
             "alongside the forest. Leave null if the GLB has no light.")]
    public Light moonLight;

    Material  _stashedSkybox;
    Color     _stashedAmbient;
    AmbientMode _stashedAmbientMode;
    bool      _stashed;

    void OnEnable()
    {
        // Save current world settings so we can restore on disable
        _stashedSkybox      = RenderSettings.skybox;
        _stashedAmbient     = RenderSettings.ambientLight;
        _stashedAmbientMode = RenderSettings.ambientMode;
        _stashed            = true;

        if (forestSkybox != null) RenderSettings.skybox = forestSkybox;

        RenderSettings.ambientMode  = AmbientMode.Flat;
        RenderSettings.ambientLight = forestAmbient;

        if (moonLight != null) moonLight.enabled = true;

        DynamicGI.UpdateEnvironment();
    }

    void OnDisable()
    {
        if (!_stashed) return;
        RenderSettings.skybox       = _stashedSkybox;
        RenderSettings.ambientLight = _stashedAmbient;
        RenderSettings.ambientMode  = _stashedAmbientMode;

        if (moonLight != null) moonLight.enabled = false;

        DynamicGI.UpdateEnvironment();
        _stashed = false;
    }
}
