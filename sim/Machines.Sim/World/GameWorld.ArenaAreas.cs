using System.Numerics;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// A piece of ground an ability covers, for the game to draw: a circle, a strip or a cone.
/// </summary>
/// <param name="At">The middle of a circle or strip; a cone's tip.</param>
/// <param name="Way">The way a strip or cone goes.</param>
/// <param name="Length">A strip's length, 0 for the others.</param>
/// <param name="Radius">A circle's or cone's radius, or half a strip's width.</param>
/// <param name="Half">Half a cone's angle in degrees, 0 for the others.</param>
public readonly record struct ArenaArea(Vector2 At, Vector2 Way, float Length, float Radius, float Half = 0);

public sealed partial class GameWorld
{
    /// <summary>
    /// The ground an ability would cover if it were used on a point now, its upgrades and its reach counted, for the preview while
    /// its key is held. Empty for one that works on the hero itself. It only reads the world.
    /// </summary>
    public IReadOnlyList<ArenaArea> SkillAreas(WiredState state, int slot, Vector2 aim)
    {
        if (!Growing || Arena!.Heroes.GetValueOrDefault(state.Player) is not { Line: { } } hero || HeroOf(state) is not { } machine || slot is < 0 or > 2)
            return [];
        var skill = hero.Skill(slot);
        var from = machine.Position;
        var way = aim - from;
        way = way.LengthSquared() > 1e-4f ? Vector2.Normalize(way) : new Vector2(DetMath.Cos(machine.Facing), DetMath.Sin(machine.Facing));
        var at = Vector2.Distance(from, aim) > skill.Reach ? from + way * skill.Reach : aim;
        ArenaArea Ahead(float length, float half, float gap = 0) => new(from + way * (gap + length / 2), way, length, half);
        ArenaArea Cone(float reach) => new(from, way, 0, reach + machine.Radius, skill.Width);
        ArenaArea Round(Vector2 middle, float radius) => new(middle, way, 0, radius);
        return skill.Id switch
        {
            "grenade" => [Round(at, hero.GrenadeRadius)],
            "charge" => [Ahead(hero.Has("charge2") ? ArenaPower.ChargeLonger : skill.Reach, skill.Width)],
            "blade" => [Cone(hero.Has("blade2") ? hero.Gear.Wide(ArenaPower.BladeLonger) : skill.Reach)],
            "recoil" => [Cone(skill.Reach)],
            "leap" => [Round(at, skill.Width * (hero.Has("leap3") ? ArenaPower.LeapWider : 1))],
            // From a little ahead of where it stands back to where its jets leave it.
            "burn" => [new(from + way * (machine.Radius + (ArenaPower.BurnAhead - skill.Reach) / 2), way, skill.Reach + ArenaPower.BurnAhead, skill.Width)],
            "carpet" => [new(at, way, ArenaPower.CarpetLength, hero.Has("carpet2") ? hero.Gear.Wide(ArenaPower.CarpetWider) * (hero.Is("artillery") ? ArenaCores.ArtilleryCarpet : 1) : skill.Width)],
            "ion" when hero.Has("ion2") => [Round(at, skill.Width * ArenaPower.IonTwinSize), Round(at + way * ArenaPower.IonTwinApart, skill.Width * ArenaPower.IonTwinSize)],
            "turret" => [Round(TurretSpot(at, TurretSizeOf(hero)) ?? at, skill.Width)],
            "wall" => [new(from + way * (machine.Radius + skill.Reach), way, ArenaPower.WallThick, hero.Has("wall2") ? hero.Gear.Wide(ArenaPower.WallWider) : skill.Width)],
            _ when skill.Aim == ArenaAim.Way => [Ahead(skill.Reach, skill.Width)],
            _ when skill.Aim == ArenaAim.Place => [Round(at, skill.Width)],
            _ => [],
        };
    }
}
