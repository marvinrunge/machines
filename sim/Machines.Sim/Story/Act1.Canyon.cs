using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// The canyon on the way to the tomb (user 2026-12-18: "Der Canyon ist sehr lang und sieht langweilig aus"): shortened to some
// 620 m (tools/planet-maker/wrackoede.py, CANYON), with three places along it, as the drive tells a story:
//  - inside its mouth the looters' outpost: two of them by their fire, their store of BMU among the crates;
//  - in its middle a rockfall from the east wall (ROCKFALL), a narrow way past it along the west wall and a crack in the east,
//    and on the heap an old tower of the first seeding, still keeping the way;
//  - its last stretch the way of the dead machines: the first seeding's old machines laid out on both sides like gravestones
//    (canyon_alley), the old probe among them, ever more of them towards the tomb.
public static partial class Act1
{
    /// <summary>The looters' outpost inside the canyon's mouth: their store of BMU, and where the two of them stand.</summary>
    public static readonly Vector2 Outpost = new(884, 1189);

    public static readonly IReadOnlyList<string> OutpostPlaces = ["876,1180", "892,1176"];

    public const string OutpostRole = "canyon_outpost", OutpostSpot = "canyon_store";

    /// <summary>The outpost's looters beaten, and its store emptied (kept).</summary>
    public const string OutpostDone = "canyon:outpost", OutpostStore = "canyon:store";

    /// <summary>The BMU in the looters' store.</summary>
    public const float OutpostBmu = 40;

    /// <summary>The middle of the rockfall's heap (tools/planet-maker/wrackoede.py, ROCKFALL: plan pixels times 3.04) and its radius, metres.</summary>
    public static readonly Vector2 Rockfall = new(772, 967);

    public const float RockfallRadius = 24;

    /// <summary>The old tower on the rockfall in the canyon's middle, and it brought down (kept).</summary>
    public static readonly Vector2 CanyonTower = new(776, 966);

    public const string CanyonTowerRole = "canyon_tower", CanyonTowerDown = "canyon:tower";

    /// <summary>The old tower's level: the original's gatling emplacement (the bunker's "gatling").</summary>
    public const int CanyonTowerLevel = 2;

    private static IEnumerable<StoryBeat> CanyonBeats =>
    [
        new("canyon_outpost", Open, new Not(new Kept(OutpostDone)), [new Spawn(OutpostRole, Looter, OutpostPlaces, DefCon.Low)], ["explore"]),
        new("canyon_outpost_done", Open, new Dead(OutpostRole), [new Keep(OutpostDone, Outpost)], ["canyon_outpost"]),
        new("canyon_store_spot", Open, new Always(), [new Run("the outpost's store", (_, run, _) => OutpostStoreSpot(run))], ["explore"]),
        new("canyon_store", Open, Taking(OutpostSpot, OutpostStore), [new Keep(OutpostStore, Outpost), new Run("the store's BMU", (_, run, _) => run.Scrap += OutpostBmu)],
            ["canyon_store_spot"]),
        // The store's drive, also for one emptied before the modules were found (Act1.Modules.cs).
        new("canyon_drive", Open, new AllOf(new Kept(OutpostStore), new Not(new Kept(OutpostDrive))), [new Keep(OutpostDrive, Outpost)], ["canyon_store_spot"]),
        new("canyon_tower", Open, new Not(new Kept(CanyonTowerDown)), [new Run("the old tower", (world, run, director) => SetTower(world, run, director))], ["explore"]),
        new("canyon_tower_down", Open, new TowerDown(CanyonTowerRole), [new Keep(CanyonTowerDown, CanyonTower)], ["canyon_tower"]),
    ];

    private static void OutpostStoreSpot(StoryRun run)
    {
        if (run.Salvage.Contains(OutpostStore))
            run.Flags.Add(StoryMarks.Done(OutpostSpot));
        else
            run.Field.Spots[OutpostSpot] = new StorySpot(Outpost, 2);
    }

    private static void SetTower(GameWorld world, StoryRun run, StoryDirector director) =>
        director.Cast[CanyonTowerRole] = [world.AddConstruction(run.Options.Ship, CanyonTower, "MISSILE_EMPLACEMENT", "TURRET", CanyonTowerLevel, 180, complete: true).Id];

    /// <summary>The construction a role was cast with is gone or destroyed.</summary>
    public sealed record TowerDown(string Role) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            director.Cast.TryGetValue(Role, out var ids) && ids.Count > 0 && ids.All(id => world.Find<Construction>(id) is not { IsDead: false });
    }
}
