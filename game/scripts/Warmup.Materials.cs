using Godot;

namespace Machines.Game;

// The materials of what the warm-up put up, kept for the match: Godot keeps a ParticleProcessMaterial's or a
// BaseMaterial3D's shader only while some material of its kind uses it, and when the last goes the shader goes with it.
// The warm-up's own blasts and dust were gone once it was over, and the next of their kind had its shader made and
// compiled anew in the middle of play, with no pipeline counted: act 1's landing held its strike up for 42 ms, making
// its sand and its ring of fire (their particles' process shaders, some 3 ms each).
public partial class Warmup
{
    // Those of the warm-up before, kept until this one has its own (so that none of their shaders goes in between).
    private static HashSet<Material> _kept = [];
    private readonly HashSet<Material> _keeping = [];

    // Each node put up under the warm-up as it comes: what is drawn only for a moment (a blast) is gone by its end.
    private void Keeping(Node node)
    {
        if (IsAncestorOf(node))
            Collect(node);
    }

    private bool _unhooked;

    // No more nodes looked at as they come (once, whether the warm-up ends or the match is left before).
    private void Unhook()
    {
        if (_unhooked)
            return;
        _unhooked = true;
        GetTree().NodeAdded -= Keeping;
    }

    // The warm-up's materials from now on are the match's.
    private void KeepMaterials()
    {
        Unhook();
        foreach (var node in FindChildren("*", "", true, false))
            Collect(node);
        _report.Add($"{_keeping.Count} materials kept");
        _kept = [.. _keeping];
    }

    private void Collect(Node node)
    {
        switch (node)
        {
            case GpuParticles3D particles:
                Keep(particles.ProcessMaterial);
                for (var pass = 0; pass < particles.DrawPasses; pass++)
                    Keep(particles.GetDrawPassMesh(pass));
                break;
            case CpuParticles3D cpu:
                Keep(cpu.Mesh);
                break;
            case MeshInstance3D { Mesh: { } mesh } instance:
                Keep(mesh);
                for (var surface = 0; surface < mesh.GetSurfaceCount(); surface++)
                    Keep(instance.GetSurfaceOverrideMaterial(surface));
                break;
            case MultiMeshInstance3D { Multimesh.Mesh: { } many }:
                Keep(many);
                break;
        }
        if (node is GeometryInstance3D geometry)
        {
            Keep(geometry.MaterialOverride);
            Keep(geometry.MaterialOverlay);
        }
    }

    private void Keep(Mesh? mesh)
    {
        if (mesh is null)
            return;
        for (var surface = 0; surface < mesh.GetSurfaceCount(); surface++)
            Keep(mesh.SurfaceGetMaterial(surface));
    }

    private void Keep(Material? material)
    {
        // Only the kinds whose shader is shared by what they are set to (a ShaderMaterial's is its Shader's own).
        for (var depth = 0; material is BaseMaterial3D or ParticleProcessMaterial && depth < 4; depth++)
        {
            if (!_keeping.Add(material))
                return;
            material = material.NextPass;
        }
    }
}
