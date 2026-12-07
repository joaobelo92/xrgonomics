using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using UnityEngine;

public static class Helpers
{
    // Voxels and poses are destroyed and recreated on every update. Sharing one material per shader and colour keeps
    // the number of materials bounded; a material created per object is never destroyed together with the object.
    private static readonly Dictionary<(Shader, Color32), Material> SharedMaterials =
        new Dictionary<(Shader, Color32), Material>();

    private static Material GetSharedMaterial(Shader shader, Color32 color)
    {
        var key = (shader, color);
        // a material destroyed by Unity compares equal to null, so it is recreated
        if (!SharedMaterials.TryGetValue(key, out var material) || material == null)
        {
            material = new Material(shader) {color = color};
            SharedMaterials[key] = material;
        }
        return material;
    }

    public static GameObject CreatePrimitiveGameObject(PrimitiveType type, Vector3 position, Vector3 scale, 
        Transform parent = null, string name = null, bool defaultMaterial = true, Shader shader = null,
        Color? color = null)
    {
        var obj = GameObject.CreatePrimitive(type);
        obj.transform.position = position;
        obj.transform.localScale = scale;
        obj.transform.parent = parent;
        if (name != null)
        {
            obj.name = name;
        }

        if (!defaultMaterial)
        {
            // TODO: create array with all voxels on start
            var rend = obj.GetComponent<Renderer>();
            rend.sharedMaterial = GetSharedMaterial(shader, color ?? Color.white);
        }
        return obj;
    }
    
    public static byte[] Color32ArrayToByteArray(IReadOnlyCollection<Color32> colors)
    {
        if (colors == null || colors.Count == 0)
            return null;

        var lengthOfColor32 = Marshal.SizeOf(typeof(Color32));
        var length = lengthOfColor32 * colors.Count;
        var bytes = new byte[length];

        var handle = default(GCHandle);
        try
        {
            handle = GCHandle.Alloc(colors, GCHandleType.Pinned);
            var ptr = handle.AddrOfPinnedObject();
            Marshal.Copy(ptr, bytes, 0, length);
        }
        finally
        {
            if (handle != default(GCHandle))
                handle.Free();
        }

        return bytes;
    }
}
