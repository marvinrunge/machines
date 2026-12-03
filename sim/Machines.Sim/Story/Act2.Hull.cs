using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;

namespace Machines.Sim.Story;

// Act 2's hull section, "Abgerissen" (docs/STORY.md, Akt 2 im Detail): a piece of the mothership torn off in the crash,
// lying on the plain outside the crater, north-east of the old pit (the plan's HULL; tools/planet-maker/wrackoede.py levels
// the ground under it, HULL_BOX). It lies along the east-west line, its break open to the west; inside is a maintenance
// bay like the prologue's, four clamps with machines still hanging in them waiting for the update, and the bay's
// fabrication console at its east end with the factory's blueprint. In the sim it is a ring of invisible walls on the nav
// grid's 4 m cells, open only at the break (the view draws the hull itself, Game.StoryAct2.cs).
public static partial class Act2
{
    /// <summary>The hull section's middle, and its outer walls' corners (west-north and east-south), metres.</summary>
    public static readonly Vector2 Hull = new(1872, 1844), HullMin = new(1844, 1828), HullMax = new(1900, 1860);

    /// <summary>The bay inside its walls: its corners (west-north, east-south).</summary>
    public static readonly Vector2 BayMin = new(1848, 1832), BayMax = new(1896, 1856);

    /// <summary>
    /// The hull's walls as the nav grid holds them (corners, metres): its long north and south sides, its closed east end,
    /// and at the break in the west two stubs of torn plating either side, so that the way in is 16 m wide.
    /// </summary>
    public static readonly IReadOnlyList<(Vector2 Min, Vector2 Max)> HullWalls =
    [
        (new(1844, 1828), new(1900, 1832)),
        (new(1844, 1856), new(1900, 1860)),
        (new(1896, 1832), new(1900, 1856)),
        (new(1844, 1832), new(1848, 1836)),
        (new(1844, 1852), new(1848, 1856)),
    ];

    /// <summary>The break's middle, and the place before it outside (checkpoint 1 there).</summary>
    public static readonly Vector2 Break = new(1846, 1844), BreakOutside = new(1828, 1844);

    /// <summary>How near the place before the break the Locator must come for checkpoint 1, metres.</summary>
    public const float BreakReach = 20;

    /// <summary>Where the trio stands from checkpoint 1, before the break, looking into the bay.</summary>
    public static readonly IReadOnlyList<(Vector2 At, float Angle)> BreakSpawns =
    [
        (new(1826, 1844), 0),
        (new(1820, 1838), 0),
        (new(1820, 1850), 0),
    ];

    /// <summary>The walls' artefacts: their places in no scenario's list, clear of every map's and of the pod's.</summary>
    private const int WallPlacement = (1 << 20) + 100;

    /// <summary>The hull's walls' artefact type: in the way and in the way of sight, never seen (the view draws the hull), never put down.</summary>
    public static readonly ArtefactType HullWall = new("hull_wall", true, 0, 1_000_000, 1000, null, 18, []);

    /// <summary>Whether a point lies within the hull section's outer walls.</summary>
    public static bool InHull(Vector2 at) => at.X > HullMin.X && at.X < HullMax.X && at.Y > HullMin.Y && at.Y < HullMax.Y;

    /// <summary>Whether a point lies in the bay, inside the walls.</summary>
    public static bool InBay(Vector2 at) => at.X > BayMin.X && at.X < BayMax.X && at.Y > BayMin.Y && at.Y < BayMax.Y;

    // ---- the clamps and their machines ----------------------------------------------------------------------------

    /// <summary>
    /// A clamp of the bay with the machine hanging in it: its name (its hack target's too), where the machine hangs, which way
    /// it faces (degrees: 90 south, -90 north), and what it is (its kind, <see cref="UnitOf"/>).
    /// </summary>
    public sealed record Clamp(string Name, Vector2 At, float Facing, string Kind)
    {
        /// <summary>Which way it faces, as a step of one metre (towards the bay's middle).</summary>
        public Vector2 Ahead => new(MathF.Round(MathF.Cos(Facing * MathF.PI / 180)), MathF.Round(MathF.Sin(Facing * MathF.PI / 180)));

        /// <summary>Where the Locator hacks it: the clamp's panel beside it on the east, a little out from the wall (the view's clamp terminal).</summary>
        public Vector2 Terminal => At + 2.5f * Ahead + new Vector2(3.5f, 0);

        /// <summary>The recruit freed from it as the story keeps it: <c>recruit:grunt1@hull_clamp_a</c>.</summary>
        public string Kept => $"{StorySquad.RecruitKind}{Kind}@{Name}";

        /// <summary>Its recruit lost for good (destroyed): <c>lost:hull_clamp_a</c>.</summary>
        public string Lost => StorySquad.LostKind + Name;
    }

    /// <summary>
    /// The bay's four clamps, two on each long side, staggered so that their panels lie apart: two Grunt 1 by the break, a
    /// Grunt 2 further in, and at the back the prize, a Reaper 2. Each a fighter of the trio's race once freed.
    /// </summary>
    public static readonly IReadOnlyList<Clamp> Clamps =
    [
        new("hull_clamp_a", new(1858, 1836), 90, "grunt1"),
        new("hull_clamp_b", new(1866, 1852), -90, "grunt1"),
        new("hull_clamp_c", new(1878, 1836), 90, "grunt2"),
        new("hull_clamp_d", new(1886, 1852), -90, "reaper2"),
    ];

    /// <summary>The machine a recruit's kind is, with its weapon: light ones, as the ship's maintenance bays held them.</summary>
    public static StoryUnit UnitOf(string kind) => kind switch
    {
        "grunt2" => new StoryUnit("AGGRESSOR", "GRUNT", 2, "L_BOLTER"),
        "reaper2" => new StoryUnit("AGGRESSOR", "ASSASSIN", 2, "L_PLASMA_RIFLE"),
        _ => new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"),
    };

    /// <summary>The clamp of a name; null for any other.</summary>
    public static Clamp? ClampOf(string name) => Clamps.FirstOrDefault(c => c.Name == name);

    /// <summary>Whether a clamp's machine is the story's already: its recruit kept, or kept lost.</summary>
    public static bool Freed(StoryRun run, Clamp clamp) => run.Salvage.Contains(clamp.Kept) || run.Salvage.Contains(clamp.Lost);

    // ---- the fabrication console --------------------------------------------------------------------------------

    /// <summary>The bay's fabrication console at its east end, with the factory's blueprint in it, and its spot's name.</summary>
    public static readonly Vector2 Console = new(1891, 1844);

    public const string BlueprintSpot = "hull_blueprint";

    /// <summary>The second blueprint: the factory (the Fabrik), which builds machines (act 2's hangar will build recruits by it).</summary>
    public const string Blueprint = Act1.BlueprintKind + "factory1";

    /// <summary>How long Use is held at the console to take the blueprint.</summary>
    public const float BlueprintSeconds = 3;

    /// <summary>
    /// The hull's walls set on the map, once (<see cref="HullWalls"/>), a block for each 4 m cell: a shot or a look is stopped
    /// by an artefact's box round its middle (as wide as its farthest corner), so one long wall would stand in the way of
    /// everything for tens of metres either side of it.
    /// </summary>
    internal static void Walls(GameWorld world)
    {
        if (world.Artefacts.Any(a => a.Type.Name == HullWall.Name))
            return;
        var placement = WallPlacement;
        foreach (var (min, max) in HullWalls)
        {
            for (var y = min.Y; y < max.Y; y += 4)
            {
                for (var x = min.X; x < max.X; x += 4)
                    world.AddArtefact(placement++, new Vector2(x + 2, y + 2), HullWall, -1, [new(x, y), new(x + 4, y), new(x + 4, y + 4), new(x, y + 4)]);
            }
        }
    }
}
