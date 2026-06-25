using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEditor.SceneManagement;

/// <summary>
/// EnergyField → Setup Sacred Forest Environment (in SampleScene)
///
/// Idempotent editor script that wires the Sacred Forest GLB as the
/// **base/spawn environment** for SampleScene — replacing the default
/// XR-template room.
///
/// Pre-req: drop SacredForest.glb into Assets/_App/SacredForest/.
/// Re-running this is safe: it deletes any prior SacredForest_Root
/// before recreating, including orphan copies anywhere in the scene.
///
/// What it sets up:
///   • SacredForest_Root  (the imported GLB instance — anchor at origin)
///   • TeleportArea       (mesh-collider on the ground for XR teleport)
///   • Adds "SacredForest_Root" to every existing JourneyController's
///     hideDuringJourney[] so the forest disappears when a journey starts
///     and reappears when the journey ends.
///   • Disables the default XR-template "Environment" root so the room
///     and the forest don't both render.
///
/// CLI usage:
///   "/c/Program Files/Unity/Hub/Editor/6000.4.2f1/Editor/Unity.exe" \
///     -batchmode -nographics -quit \
///     -projectPath "C:\Users\unity-t4-tesla\GurulokInnerJourney" \
///     -executeMethod SacredForestSetup.SetupEnvironment \
///     -logFile -
/// </summary>
public static class SacredForestSetup
{
    const string GLB_ASSET_PATH    = "Assets/_App/SacredForest/SacredForest.glb";
    const string ROOT_NAME         = "SacredForest_Root";
    const string TEMPLATE_ROOM     = "Environment";   // XR-template default room
    const string CARPET_NAME       = "PsychedelicCarpet";
    const string CARPET_SHADER     = "EnergyField/PsychedelicCarpet";
    const string CARPET_MAT_PATH   = "Assets/_App/SacredForest/PsychedelicCarpet_Mat.mat";
    const float  CARPET_RADIUS_M   = 2.0f;     // 4m wide rune at the spawn point

    [MenuItem("EnergyField/Setup Sacred Forest Environment in SampleScene")]
    public static void SetupEnvironment()
    {
        Debug.Log("[SacredForest] Begin setup");

        // Ensure SampleScene is open
        var scene = SceneManager.GetActiveScene();
        if (!scene.name.Contains("SampleScene"))
        {
            var sample = AssetDatabase.FindAssets("SampleScene t:Scene");
            if (sample.Length > 0)
            {
                EditorSceneManager.OpenScene(AssetDatabase.GUIDToAssetPath(sample[0]),
                                             OpenSceneMode.Single);
                scene = SceneManager.GetActiveScene();
            }
        }

        // 1. Verify the GLB is present
        var glbAsset = AssetDatabase.LoadAssetAtPath<GameObject>(GLB_ASSET_PATH);
        if (glbAsset == null)
        {
            Debug.LogError($"[SacredForest] GLB not found at {GLB_ASSET_PATH}. " +
                           "Drop SacredForest.glb into Assets/_App/SacredForest/ first.");
            return;
        }

        // 2. Wipe any prior copies of the root (including orphans on XR camera, etc.)
        DestroyAllByName(ROOT_NAME);

        // 3. Spawn the GLB instance at world origin
        var inst = (GameObject)PrefabUtility.InstantiatePrefab(glbAsset);
        inst.name = ROOT_NAME;
        inst.transform.position = Vector3.zero;
        inst.transform.rotation = Quaternion.identity;
        inst.transform.localScale = Vector3.one;
        // Mark static for occlusion + lightmapping
        SetStaticRecursively(inst, true);

        // 4. Disable the XR-template default room so it doesn't conflict
        var oldRoom = GameObject.Find(TEMPLATE_ROOM);
        if (oldRoom != null)
        {
            oldRoom.SetActive(false);
            Debug.Log($"[SacredForest] disabled XR-template '{TEMPLATE_ROOM}'");
        }

        // 5. Add a teleport area on the ground mesh (so users can move around)
        AddTeleportArea(inst);

        // 6. Add the environment controller (skybox + ambient swap on enable/disable)
        AttachEnvironmentController(inst);

        // 7. Spawn the psychedelic carpet at user spawn point
        SpawnCarpet(inst);

        // 8. Add the global "alive" controller (pulses path/leaves/fireflies/moon)
        AttachLifeController(inst);

        // 9. Wire it into every existing JourneyController's hideDuringJourney[]
        WireIntoJourneyHideArrays(inst);

        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log("[SacredForest] Setup complete & scene saved.");
    }

    // ─────────────────────────────────────────────────────────────────────────
    static void DestroyAllByName(string name)
    {
        var all = Object.FindObjectsByType<GameObject>(FindObjectsInactive.Include,
                                                       FindObjectsSortMode.None);
        int n = 0;
        foreach (var go in all)
        {
            if (go != null && go.name == name)
            {
                Object.DestroyImmediate(go);
                n++;
            }
        }
        if (n > 0) Debug.Log($"[SacredForest] removed {n} prior {name}");
    }

    static void SetStaticRecursively(GameObject go, bool isStatic)
    {
        go.isStatic = isStatic;
        foreach (Transform t in go.transform)
            SetStaticRecursively(t.gameObject, isStatic);
    }

    static void AddTeleportArea(GameObject root)
    {
        // Find a child whose name contains "Ground" (the SF_M_Ground join target)
        Transform ground = null;
        foreach (var t in root.GetComponentsInChildren<Transform>(true))
        {
            if (t.name.Contains("Ground", System.StringComparison.OrdinalIgnoreCase))
            { ground = t; break; }
        }
        if (ground == null)
        {
            Debug.LogWarning("[SacredForest] no Ground mesh found — skipping teleport area");
            return;
        }

        var mc = ground.gameObject.GetComponent<MeshCollider>();
        if (mc == null) mc = ground.gameObject.AddComponent<MeshCollider>();

        // Try to add the Teleportation Area component if XRI is present in the project
        var teleAreaType = System.Type.GetType(
            "UnityEngine.XR.Interaction.Toolkit.Locomotion.Teleportation.TeleportationArea, " +
            "Unity.XR.Interaction.Toolkit");
        if (teleAreaType != null && ground.gameObject.GetComponent(teleAreaType) == null)
        {
            ground.gameObject.AddComponent(teleAreaType);
            Debug.Log("[SacredForest] added TeleportationArea on Ground");
        }
    }

    static void AttachEnvironmentController(GameObject root)
    {
        // Use reflection so this setup script doesn't *require* the controller
        // type to exist at compile time (CI builds run setup before all scripts compile).
        var controllerType = System.Type.GetType("SacredForestEnvironmentController, Assembly-CSharp")
                            ?? System.Type.GetType("SacredForestEnvironmentController");
        if (controllerType == null)
        {
            Debug.LogWarning("[SacredForest] SacredForestEnvironmentController.cs not found — " +
                             "skybox swap will not be wired. Drop the script into Assets/_App/ and re-run.");
            return;
        }

        var existing = root.GetComponent(controllerType);
        if (existing == null) existing = root.AddComponent(controllerType);

        // Find the StarryNight skybox material the project already ships
        var skyGuids = AssetDatabase.FindAssets("StarryNight_Skybox t:Material");
        if (skyGuids.Length > 0)
        {
            var mat = AssetDatabase.LoadAssetAtPath<Material>(
                AssetDatabase.GUIDToAssetPath(skyGuids[0]));
            var f = controllerType.GetField("forestSkybox");
            if (f != null && mat != null) f.SetValue(existing, mat);
            Debug.Log($"[SacredForest] wired skybox: {AssetDatabase.GUIDToAssetPath(skyGuids[0])}");
        }
        else
        {
            Debug.LogWarning("[SacredForest] StarryNight_Skybox material not found — " +
                             "set forestSkybox manually on the controller.");
        }
        EditorUtility.SetDirty(existing);
    }

    // ────────────────────────── Psychedelic carpet ─────────────────────────
    static void SpawnCarpet(GameObject forestRoot)
    {
        // Locate the spawn point — XR Origin's Camera Floor Offset, falling back
        // to (0, 0, 0). User spawns standing on this point so the carpet centre
        // should be directly under their feet.
        Vector3 spawnPos = Vector3.zero;
        var xrOrigin = GameObject.Find("XR Origin (XR Rig)") ?? GameObject.Find("XR Origin");
        if (xrOrigin != null)
        {
            var floor = xrOrigin.transform.Find("Camera Offset")
                     ?? xrOrigin.transform.Find("CameraOffset");
            spawnPos = (floor ?? xrOrigin.transform).position;
        }
        spawnPos.y = 0.01f;     // 1 cm above ground to avoid z-fighting

        // Build the carpet quad — flat plane lying on XZ
        var carpet = GameObject.CreatePrimitive(PrimitiveType.Quad);
        carpet.name = CARPET_NAME;
        // Quad is in XY plane facing -Z; rotate so it lies on XZ facing +Y (up)
        carpet.transform.rotation = Quaternion.Euler(90f, 0f, 0f);
        carpet.transform.position = spawnPos;
        carpet.transform.localScale = new Vector3(CARPET_RADIUS_M * 2f,
                                                  CARPET_RADIUS_M * 2f, 1f);
        carpet.transform.SetParent(forestRoot.transform, worldPositionStays: true);
        // Strip the auto-generated collider
        var col = carpet.GetComponent<MeshCollider>();
        if (col != null) Object.DestroyImmediate(col);

        // Create / load material
        var mat = AssetDatabase.LoadAssetAtPath<Material>(CARPET_MAT_PATH);
        if (mat == null)
        {
            var shader = Shader.Find(CARPET_SHADER);
            if (shader == null)
            {
                Debug.LogError($"[SacredForest] shader '{CARPET_SHADER}' not found. " +
                               "Drop EnergyField_PsychedelicCarpet.shader into " +
                               "Assets/_Core/Shaders/HLSL/ first.");
                return;
            }
            mat = new Material(shader);
            mat.name = "PsychedelicCarpet_Mat";
            // Magical purple-cyan-gold default palette (IQ cosine)
            mat.SetColor("_ColorA", new Color(0.50f, 0.50f, 0.50f));
            mat.SetColor("_ColorB", new Color(0.55f, 0.50f, 0.45f));
            mat.SetColor("_ColorC", new Color(1.00f, 1.00f, 1.00f));
            mat.SetColor("_ColorD", new Color(0.10f, 0.45f, 0.85f));
            mat.SetFloat("_MirrorCount", 8f);
            mat.SetFloat("_Iterations",  4f);
            mat.SetFloat("_Scale",       1.6f);
            mat.SetFloat("_Speed",       0.35f);
            mat.SetFloat("_SwirlSpeed",  0.25f);
            mat.SetFloat("_Warp",        0.55f);
            mat.SetFloat("_Brightness",  3.2f);
            mat.SetFloat("_CenterBoost", 1.6f);
            mat.SetFloat("_EdgeFade",    2.6f);
            mat.SetFloat("_RimGlow",     0.7f);

            // Ensure folder exists
            var dir = System.IO.Path.GetDirectoryName(CARPET_MAT_PATH);
            if (!AssetDatabase.IsValidFolder(dir))
                System.IO.Directory.CreateDirectory(dir);
            AssetDatabase.CreateAsset(mat, CARPET_MAT_PATH);
            AssetDatabase.SaveAssets();
            Debug.Log($"[SacredForest] created carpet material at {CARPET_MAT_PATH}");
        }
        carpet.GetComponent<MeshRenderer>().sharedMaterial = mat;
        Debug.Log($"[SacredForest] carpet spawned at {spawnPos}");
    }

    // ───────────────────────── Life controller ──────────────────────────────
    static void AttachLifeController(GameObject root)
    {
        var t = System.Type.GetType("SacredForestLifeController, Assembly-CSharp")
             ?? System.Type.GetType("SacredForestLifeController");
        if (t == null)
        {
            Debug.LogWarning("[SacredForest] SacredForestLifeController.cs not found — " +
                             "alive pulse won't be wired. Drop the script into Assets/_App/ and re-run.");
            return;
        }
        if (root.GetComponent(t) == null)
        {
            root.AddComponent(t);
            Debug.Log("[SacredForest] attached LifeController");
        }
    }

    static void WireIntoJourneyHideArrays(GameObject forestRoot)
    {
        // Find every MonoBehaviour with a `hideDuringJourney` field (the journey controllers).
        var monos = Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include,
                                                             FindObjectsSortMode.None);
        int wired = 0;
        foreach (var m in monos)
        {
            var t = m.GetType();
            var f = t.GetField("hideDuringJourney",
                System.Reflection.BindingFlags.Public |
                System.Reflection.BindingFlags.NonPublic |
                System.Reflection.BindingFlags.Instance);
            if (f == null) continue;
            if (f.FieldType != typeof(GameObject[])) continue;

            var current = f.GetValue(m) as GameObject[] ?? new GameObject[0];
            // Avoid duplicates
            bool exists = false;
            foreach (var g in current) if (g == forestRoot) { exists = true; break; }
            if (exists) continue;

            var next = new GameObject[current.Length + 1];
            System.Array.Copy(current, next, current.Length);
            next[current.Length] = forestRoot;
            f.SetValue(m, next);
            EditorUtility.SetDirty(m);
            wired++;
        }
        Debug.Log($"[SacredForest] added forest root to {wired} journey controller(s)");
    }
}
