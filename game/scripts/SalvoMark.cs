using Godot;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

/// <summary>
/// Where the driver's salvo (<see cref="Machines.Sim.Combat.Salvo"/>) will come down: a ring on the ground round the point looked at,
/// as wide as its rockets spread, since they are on their way for seconds and the crosshair says nothing of how much
/// ground they cover. It lies on the slopes and goes out by itself once nobody shows it.
/// </summary>
public partial class SalvoMark : MeshInstance3D
{
    private const int Sides = 56;
    private const float Width = 0.35f, Above = 0.25f;

    private readonly ImmediateMesh _ring = new();
    private double _left;

    public static SalvoMark Create()
    {
        var mark = new SalvoMark { Name = "SalvoMark", CastShadow = ShadowCastingSetting.Off, Visible = false };
        mark.Mesh = mark._ring;
        mark.MaterialOverride = new StandardMaterial3D
        {
            ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
            Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
            CullMode = BaseMaterial3D.CullModeEnum.Disabled,
            AlbedoColor = new Color(1, 0.72f, 0.2f, 0.75f),
            DisableFog = true,
        };
        return mark;
    }

    /// <summary>Draws the ring, dashed, for this frame and the next few.</summary>
    public void Show(GameWorld world, NVector2 middle, float radius)
    {
        Vector3 At(float angle, float away)
        {
            var at = middle + new NVector2(MathF.Cos(angle), MathF.Sin(angle)) * away;
            return new Vector3(at.X, (world.Terrain?.At(at) ?? 0) + Above, at.Y);
        }
        _ring.ClearSurfaces();
        _ring.SurfaceBegin(Mesh.PrimitiveType.Triangles);
        for (var i = 0; i < Sides; i++)
        {
            if (i % 4 == 3)
                continue;
            var (a, b) = (i * MathF.Tau / Sides, (i + 1) * MathF.Tau / Sides);
            var (p, q, r, s) = (At(a, radius - Width), At(a, radius), At(b, radius), At(b, radius - Width));
            foreach (var corner in new[] { p, q, r, p, r, s })
                _ring.SurfaceAddVertex(corner);
        }
        _ring.SurfaceEnd();
        (_left, Visible) = (0.1, true);
    }

    public override void _Process(double delta)
    {
        if (Visible && (_left -= delta) <= 0)
            Visible = false;
    }
}
