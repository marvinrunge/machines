using Godot;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// The ground an arena's abilities cover: what they have laid there, in the colour of its hero's energy and with a red rim if that is
// an enemy, filling up until it strikes, and the area of the one whose key is held. Every patch lies on the ground as it is. Arena is the remake's own
// addition.
public partial class WiredMarks
{
    /// <summary>One shader for a circle, a strip and a cone: a place on it in metres from its middle (or the cone's tip), and the distance to its rim.</summary>
    private static readonly Lazy<Shader> AreaShader = new(() => new Shader { Code = AreaCode });

    /// <summary>The same drawn over all else, for the area aimed: a large hero stands before the ground it aims at.</summary>
    private static readonly Lazy<Shader> AimShader = new(() => new Shader { Code = AreaCode.Replace("cull_disabled,", "cull_disabled, depth_test_disabled,") });

    private const string AreaCode = """
            shader_type spatial;
            render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
            uniform vec3 colour : source_color = vec3(0.48, 0.8, 1.0);
            uniform vec3 border : source_color = vec3(0.48, 0.8, 1.0);
            uniform vec2 size = vec2(1.0);
            uniform int shape = 0;
            uniform float half_angle = 1.0;
            uniform float progress = 0.0;
            uniform float strength = 1.0;
            uniform float pulse = 0.0;
            uniform float fill = 0.12;
            void fragment() {
                vec2 p = UV * size;
                float r = length(p);
                float d = r - size.x;
                float along = r / size.x;
                if (shape == 1) {
                    vec2 q = abs(p) - size;
                    d = max(q.x, q.y);
                    along = UV.x * 0.5 + 0.5;
                } else if (shape == 2) {
                    d = max(d, (abs(atan(p.y, p.x)) - half_angle) * r);
                }
                float px = max(fwidth(d), 0.02);
                float inside = 1.0 - smoothstep(-px, 0.0, d);
                float rim = smoothstep(-0.42 - px, -0.42, d) * inside;
                float edge = smoothstep(-0.62 - px, -0.62, d) * (1.0 - rim) * inside;
                float filled = inside * step(along, progress);
                float front = inside * smoothstep(progress - 0.06, progress, along) * step(along, progress) * step(0.001, progress);
                float rings = pulse * inside * smoothstep(0.75, 1.0, fract(along * 2.0 - TIME * 0.8));
                float shown = max(rim, max(inside * fill, max(filled * 0.28, max(front * 0.7, rings * 0.35)))) * strength;
                float dark = edge * 0.5 * strength;
                ALBEDO = mix(mix(colour, border, rim), colour * 0.08, dark / max(shown + dark, 0.001));
                ALPHA = clamp(max(shown, dark), 0.0, 1.0);
            }
            """;

    /// <summary>The colour of a hero's energy, as its player chose it.</summary>
    public Func<PlayerId, Color> EnergyOf { get; set; } = _ => HudInk.Ice;

    private static void Tint(Patch patch, Color colour, Color? border = null)
    {
        patch.Material.SetShaderParameter("colour", colour);
        patch.Material.SetShaderParameter("border", border ?? colour);
    }

    private sealed class Patch
    {
        public required MeshInstance3D Mesh { get; init; }
        public required ShaderMaterial Material { get; init; }
        public ArenaArea? Area { get; set; }
    }

    private readonly Dictionary<int, Patch> _zonePatches = [];
    private readonly List<Patch> _aimPatches = [];
    private Patch? _lair;

    /// <summary>The field a boss' blue ball leaves.</summary>
    private static readonly Color FieldRing = new(0.42f, 0.4f, 1f);

    /// <summary>The ground the ability whose key is held would cover; empty while none is. Set each frame by the game.</summary>
    public IReadOnlyList<ArenaArea> Aimed { get; set; } = [];

    /// <summary>Whether that ability could be used now.</summary>
    public bool AimedReady { get; set; }

    private void ShowArenaAreas(GameWorld world, ArenaRun arena, int own)
    {
        foreach (var zone in arena.Zones)
        {
            if (!_zonePatches.TryGetValue(zone.Id, out var patch))
                _zonePatches[zone.Id] = patch = NewPatch("SkillZone");
            // The second half of a boss' double attack shows only once the first has struck.
            patch.Mesh.Visible = zone.From <= world.Time;
            Lay(patch, new ArenaArea(zone.At, zone.Way, zone.Length, zone.Radius, zone.Half));
            var ours = zone.Team == own;
            var warns = zone.StrikeAt > zone.From;
            // Nobody may take an enemy's area for their own team's, whatever colour its hero chose: its rim stays red.
            if (zone.Kind is "workshop" or "alarm" && zone.Team >= 0)
                Tint(patch, zone.Kind == "workshop" ? new Color(0.2f, 1f, 0.35f) : new Color(1f, 0.15f, 0.08f), ours ? null : EnemyRing);
            else if (zone.Team < 0)
                Tint(patch, zone.Kind == GameWorld.BossField ? FieldRing : HudInk.Warning);
            else
                Tint(patch, EnergyOf(zone.Owner), ours ? null : EnemyRing);
            patch.Material.SetShaderParameter("progress", warns ? Math.Clamp((world.Time - zone.From) / (zone.StrikeAt - zone.From), 0, 1) : 0);
            patch.Material.SetShaderParameter("pulse", zone.Kind is "workshop" or "burn" or GameWorld.BossField ? 1f : 0f);
            patch.Material.SetShaderParameter("fill", zone.Kind == "smoke" ? 0.03f : 0.12f);
            patch.Material.SetShaderParameter("strength", warns ? 1 : Math.Clamp((zone.Until - world.Time) / 0.5f, 0, 1));
        }
        foreach (var gone in _zonePatches.Keys.Where(id => !arena.Zones.Exists(z => z.Id == id)).ToList())
        {
            _zonePatches[gone].Mesh.QueueFree();
            _zonePatches.Remove(gone);
        }
        // The circle about a boss' lair, inside which alone it can be hurt, for whoever is near it.
        var lair = arena.Map.Boss;
        var near = arena.Fight is { GoesHome: false } && world.HeroOf(Game.Me) is { } hero ? Math.Clamp((lair.Leash + 45 - NVector2.Distance(hero.Position, lair.Position)) / 15, 0, 1) : 0;
        if (near > 0 && _lair is null)
        {
            _lair = NewPatch("BossLair");
            Lay(_lair, new ArenaArea(lair.Position, NVector2.UnitX, 0, lair.Leash));
            Tint(_lair, HudInk.Gold);
            _lair.Material.SetShaderParameter("fill", 0f);
        }
        if (_lair is not null)
        {
            _lair.Mesh.Visible = near > 0;
            _lair.Material.SetShaderParameter("strength", near * 0.8f);
        }
        while (_aimPatches.Count < Aimed.Count)
            _aimPatches.Add(NewPatch("SkillAim", over: true));
        for (var i = 0; i < _aimPatches.Count; i++)
        {
            _aimPatches[i].Mesh.Visible = i < Aimed.Count;
            if (i >= Aimed.Count)
                continue;
            Lay(_aimPatches[i], Aimed[i]);
            Tint(_aimPatches[i], AimedReady ? EnergyOf(Game.Me) : MenuTheme.Dim);
            _aimPatches[i].Material.SetShaderParameter("fill", 0.18f);
        }
    }

    private Patch NewPatch(string name, bool over = false)
    {
        var material = AreaSample(over);
        var view = new MeshInstance3D { Name = name, MaterialOverride = material, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
        AddChild(view);
        return new Patch { Mesh = view, Material = material };
    }

    /// <summary>Lays a patch over an area, anew only where the area has changed.</summary>
    private static void Lay(Patch patch, ArenaArea area)
    {
        if (patch.Area == area)
            return;
        patch.Area = area;
        var strip = area.Length > 0;
        var (halfLong, halfWide) = strip ? (area.Length / 2, area.Radius) : (area.Radius, area.Radius);
        patch.Mesh.Mesh = AreaMesh(area.At, area.Way, halfLong, halfWide);
        patch.Material.SetShaderParameter("size", new Vector2(halfLong, halfWide));
        patch.Material.SetShaderParameter("shape", strip ? 1 : area.Half > 0 ? 2 : 0);
        patch.Material.SetShaderParameter("half_angle", Mathf.DegToRad(area.Half));
    }

    /// <summary>A sheet over the ground about a point, its corners from -1 to 1 along and across the way, bent to the ground every metre and a half or so.</summary>
    private static ArrayMesh AreaMesh(NVector2 middle, NVector2 way, float halfLong, float halfWide)
    {
        const float Cell = 1.5f;
        var (columns, rows) = (Math.Clamp((int)(halfLong * 2 / Cell), 2, 40), Math.Clamp((int)(halfWide * 2 / Cell), 2, 40));
        var across = new NVector2(-way.Y, way.X);
        var count = (columns + 1) * (rows + 1);
        var (points, marks, indices) = (new Vector3[count], new Vector2[count], new int[columns * rows * 6]);
        var next = 0;
        for (var row = 0; row <= rows; row++)
        {
            for (var column = 0; column <= columns; column++)
            {
                var (u, v) = (2f * column / columns - 1, 2f * row / rows - 1);
                var at = row * (columns + 1) + column;
                points[at] = ActorView.World(middle + way * (u * halfLong) + across * (v * halfWide)) + Vector3.Up * Lift;
                marks[at] = new Vector2(u, v);
                if (row == rows || column == columns)
                    continue;
                foreach (var corner in (ReadOnlySpan<int>)[at, at + 1, at + columns + 1, at + 1, at + columns + 2, at + columns + 1])
                    indices[next++] = corner;
            }
        }
        var arrays = new Godot.Collections.Array();
        arrays.Resize((int)Mesh.ArrayType.Max);
        arrays[(int)Mesh.ArrayType.Vertex] = points;
        arrays[(int)Mesh.ArrayType.TexUV] = marks;
        arrays[(int)Mesh.ArrayType.Index] = indices;
        var mesh = new ArrayMesh();
        mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
        return mesh;
    }

    /// <summary>A patch's look, for a patch and for the warm-up.</summary>
    public static ShaderMaterial AreaSample(bool over = false) => new() { Shader = over ? AimShader.Value : AreaShader.Value };
}
