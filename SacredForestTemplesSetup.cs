using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEditor.SceneManagement;

/// <summary>
/// EnergyField → Add Sacred Forest Temples to SampleScene
///
/// Drop-in editor script that adds the **Sacred Forest Temples GLB** into
/// your existing scene without touching anything else.
///
/// Behaviour:
///   • If a `SacredForest_Root` GameObject already exists in the scene,
///     the temples become its child (so they hide/show with the rest of
///     the forest via the existing journey controllers).
///   • Otherwise, the temples are added as a top-level `SacredForestTemples`
///     GameObject so they show up regardless of journey state.
///   • Idempotent — re-running deletes any prior `SacredForestTemples`
///     instance first.
///
/// Pre-req: drop SacredForestTemples.glb into Assets/_App/SacredForest/.
///
/// CLI:
///   "/c/Program Files/Unity/Hub/Editor/6000.4.2f1/Editor/Unity.exe" \
///     -batchmode -nographics -quit \
///     -projectPath "C:\Users\unity-t4-tesla\GurulokInnerJourney" \
///     -executeMethod SacredForestTemplesSetup.AddTemples \
///     -logFile -
/// </summary>
public static class SacredForestTemplesSetup
{
    const string GLB_PATH    = "Assets/_App/SacredForest/SacredForestTemples.glb";
    const string ROOT_NAME   = "SacredForestTemples";
    const string PARENT_NAME = "SacredForest_Root";  // optional parent if present

    [MenuItem("EnergyField/Add Sacred Forest Temples to SampleScene")]
    public static void AddTemples()
    {
        Debug.Log("[Temples] Begin add");

        // Ensure SampleScene is open
        var scene = SceneManager.GetActiveScene();
        if (!scene.name.Contains("SampleScene"))
        {
            var samples = AssetDatabase.FindAssets("SampleScene t:Scene");
            if (samples.Length > 0)
            {
                EditorSceneManager.OpenScene(AssetDatabase.GUIDToAssetPath(samples[0]),
                                             OpenSceneMode.Single);
                scene = SceneManager.GetActiveScene();
            }
        }

        // Verify GLB
        var glb = AssetDatabase.LoadAssetAtPath<GameObject>(GLB_PATH);
        if (glb == null)
        {
            Debug.LogError($"[Temples] GLB not found at {GLB_PATH}. " +
                           "Drop SacredForestTemples.glb into Assets/_App/SacredForest/ first.");
            return;
        }

        // Wipe any prior copies
        DestroyAllByName(ROOT_NAME);

        // Spawn
        var inst = (GameObject)PrefabUtility.InstantiatePrefab(glb);
        inst.name = ROOT_NAME;
        inst.transform.position   = Vector3.zero;
        inst.transform.rotation   = Quaternion.identity;
        inst.transform.localScale = Vector3.one;

        // Parent under SacredForest_Root if it exists
        var parent = GameObject.Find(PARENT_NAME);
        if (parent != null)
        {
            inst.transform.SetParent(parent.transform, worldPositionStays: false);
            Debug.Log($"[Temples] parented under {PARENT_NAME}");
        }
        else
        {
            Debug.Log("[Temples] no SacredForest_Root found — adding as top-level");
        }

        // Mark static (occlusion + lightmapping)
        SetStaticRecursively(inst, true);

        // Add MeshColliders to walkable temple parts (stairs + ground)
        AddCollidersForWalkables(inst);

        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log("[Temples] done & scene saved.");
    }

    static void DestroyAllByName(string name)
    {
        var all = Object.FindObjectsByType<GameObject>(FindObjectsInactive.Include,
                                                       FindObjectsSortMode.None);
        int n = 0;
        foreach (var go in all)
        {
            if (go != null && go.name == name) { Object.DestroyImmediate(go); n++; }
        }
        if (n > 0) Debug.Log($"[Temples] removed {n} prior {name}");
    }

    static void SetStaticRecursively(GameObject go, bool s)
    {
        go.isStatic = s;
        foreach (Transform t in go.transform)
            SetStaticRecursively(t.gameObject, s);
    }

    static void AddCollidersForWalkables(GameObject root)
    {
        // Add a MeshCollider to anything named *Stairs* or *Pillar* so the user
        // can't walk through them.  Temple_Large + Small get colliders too so
        // teleport rays land on their geometry.
        int n = 0;
        foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
        {
            string nm = mf.gameObject.name.ToLowerInvariant();
            if (nm.Contains("stairs") || nm.Contains("pillar") ||
                nm.Contains("temple") || nm.Contains("arch"))
            {
                if (mf.gameObject.GetComponent<MeshCollider>() == null)
                {
                    mf.gameObject.AddComponent<MeshCollider>();
                    n++;
                }
            }
        }
        Debug.Log($"[Temples] added {n} MeshColliders for walkability");
    }
}
