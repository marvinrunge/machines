using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Game;

// An arena's cast: its six machines with every weapon the shop has, the troops, the boss, and what stands on the lanes. The research
// tree and all of Wired's chassis, which any other match warms up, took more than the 6 GB of a middling card together with the
// arena's own ground. Arena is the remake's own addition.
public partial class Warmup
{
    /// <summary>The machines and buildings an arena shows of a race besides its heroes: the boss for the neutral one, else the troops and the works.</summary>
    private static IEnumerable<(ResearchKind Kind, ResearchKey Key)> ArenaCast(bool neutral, bool growth)
    {
        static (ResearchKind, ResearchKey) Of(ArenaTroopKind troop) => (ResearchKind.Machine, new ResearchKey(troop.Type, troop.SubType, troop.Level, troop.Combo));
        if (neutral)
            return growth ? ArenaBosses.All.Select(b => Of(b.Machine)) : [Of(ArenaCatalogue.Boss)];
        ArenaWorks[] works =
        [
            ArenaCatalogue.Works(ArenaKind.Tower, 0), ArenaCatalogue.Works(ArenaKind.Tower, 1), ArenaCatalogue.Works(ArenaKind.Gate, 0),
            ArenaCatalogue.Works(ArenaKind.BaseTower, 0), ArenaCatalogue.Works(ArenaKind.Core, 0),
            .. growth ? (ArenaWorks[])[Machines.Sim.World.GameWorld.TurretWorks] : [],
        ];
        return new[] { ArenaCatalogue.Rifleman, ArenaCatalogue.Heavy, ArenaCatalogue.Gunner, ArenaCatalogue.Breaker }.Select(Of)
            .Concat(works.Select(w => (ResearchKind.Construction, new ResearchKey(w.Type, w.SubType, w.Level, w.Combo))).Distinct());
    }

    /// <summary>The models an arena's heroes are put together from: the chassis they can be, and a carrier of every weapon they can have.</summary>
    private static IEnumerable<string> ArenaDonors(bool growth) => growth
        ? ArenaLines.All.SelectMany(l => l.Stages).Select(s => HeroDonors.Chassis[s.Chassis])
            .Concat(ArenaLines.All.SelectMany(l => l.Variants).SelectMany(v => v.Kits).SelectMany(k => k).Select(k => HeroDonors.For(k.Weapon, k.Mounting)?.Model).OfType<string>())
            .Distinct()
        : ArenaCatalogue.Machines.Select(m => HeroDonors.Chassis[m.Chassis])
            .Concat(WiredCatalogue.Weapons.Where(w => ArenaCatalogue.Sells(w.Id))
                .SelectMany(w => new[] { Mounting.Left, Mounting.Right, Mounting.Top }.Select(m => HeroDonors.For(w.Id, m)?.Model).OfType<string>()))
            .Distinct();
}
