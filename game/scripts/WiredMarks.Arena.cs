using Godot;
using Machines.Sim.World;

namespace Machines.Game;

// What an arena marks on the ground: the circles of its points, in the colour of whoever holds them. Arena is the remake's own addition.
public partial class WiredMarks
{
    private static readonly Color NobodysRing = new(0.86f, 0.92f, 0.86f), OwnRing = new(0.35f, 1f, 0.55f), EnemyRing = new(1f, 0.32f, 0.14f);

    private readonly List<(MeshInstance3D Mesh, ShaderMaterial Material)> _pointCircles = [];

    private void ShowArenaCircles(GameWorld world)
    {
        if (world.Arena is not { } arena || world.Battle is not { } run)
            return;
        while (_pointCircles.Count < arena.Points.Count)
        {
            var place = arena.Points[_pointCircles.Count].Place;
            _pointCircles.Add(MakeCircle(place.Position, place.Radius, "PointCircle", PodCircleShader.Value));
        }
        var own = run.TeamOf(Game.Me) is >= 0 and var team ? team : 0;
        Color Of(int side) => side < 0 ? NobodysRing : side == own ? OwnRing : EnemyRing;
        for (var i = 0; i < arena.Points.Count; i++)
        {
            var point = arena.Points[i];
            var material = _pointCircles[i].Material;
            // Held is -1 for the first team and 1 for the second: the band fills in the colour of the side it leans to.
            var leans = point.Held < 0 ? 0 : 1;
            material.SetShaderParameter("colour", Of(point.Owner));
            material.SetShaderParameter("taking", Of(point.Taking >= 0 ? point.Taking : leans));
            material.SetShaderParameter("taken", MathF.Abs(point.Held));
            material.SetShaderParameter("busy", (point.Taking >= 0 || point.Contested) && !run.Over ? 1f : 0f);
            material.SetShaderParameter("strength", 1f);
        }
        ShowArenaAreas(world, arena, own);
    }
}
