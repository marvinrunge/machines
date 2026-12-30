using Godot;

namespace Machines.Game;

/// <summary>
/// Adds surfaces to a mesh from a loading thread. Godot's own call makes empty lists for the blend shapes and levels it is
/// not given and holds neither them nor the arrays while the engine reads them: with several models loading at once the
/// garbage collector freed one in the middle of the call, and the game ended there while it loaded ("Condition !success",
/// 0xC0000005; found 2026-12-30). These lists stay, and the arrays are held until the call is over.
/// </summary>
public static class MeshSurfaces
{
    private static readonly Godot.Collections.Array<Godot.Collections.Array> NoShapes = [];
    private static readonly Godot.Collections.Dictionary NoLevels = [];

    public static void AddSurfaceHeld(this ArrayMesh mesh, Mesh.PrimitiveType kind, Godot.Collections.Array arrays)
    {
        mesh.AddSurfaceFromArrays(kind, arrays, NoShapes, NoLevels);
        GC.KeepAlive(arrays);
    }
}
