using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's preparation in the old open-pit mine, the prototypes' workshop (docs/STORY.md, Akt 1 im Detail; Die Prototypen,
// "Wiederherstellen"): on the mine's floor south-east of the graveyard (tools/planet-maker/wrackoede.py, PIT and
// PIT_WORKSHOP) stands the workshop where the first generation was mended, and in its four repair stands under the gantry
// crane still four old Grunts, two two-eyed ones and two flat four-eyed ones, switched off for centuries, their cores gone.
// The graveyard's old Locator carries its work order (L-7 reads it with the fragment). The Locator mends one, a Grunt lending
// a hand, with a core from the graveyard's wrecks (StorySpot.Uses) and BMU from the foes' wrecks (StorySpot.Bmu), then hacks
// it awake (a Grunt's board): it asks whether its recall was answered, takes an old Bolter from the workshop's rack and
// follows the Locator as a recruit of its squad (StorySquad), as act 2's freed machines do (user 2026-12-01: the old Grunts
// are fighting machines; with them the trio storms the stern field). The story keeps each one woken as a recruit, and one
// destroyed lost, so it comes again at every checkpoint and in act 2, and its stand stays empty.
public static partial class Act1
{
    /// <summary>The workshop on the pit's floor, metres (its gantry crane's middle), and which way its stands face (west, to the haul road's end).</summary>
    public static readonly Vector2 Workshop = new(2172, 2412);

    public const float WorkshopFacing = 180;

    /// <summary>
    /// A repair stand of the workshop with its old Grunt: its name (its role, and its recruit's clamp), where it stands, its
    /// chassis (<c>grunt_proto</c>, the two-eyed one, or <c>grunt_proto_quad</c>, the flat four-eyed one) and the model it is
    /// drawn by (the demo's prototypes, tools/blender/recipes/grunt_proto.py: stand-ins until they are made anew).
    /// </summary>
    public sealed record Stand(string Name, Vector2 At, string Kind, string Model)
    {
        /// <summary>Its spot to mend it, and its hack target (the stand's name).</summary>
        public string Spot => Name + "_mend";

        /// <summary>Where the Locator hacks it: before the stand, on the side it faces.</summary>
        public Vector2 Panel => At + new Vector2(-4.5f, 0);

        /// <summary>Its recruit as the story keeps it (<c>recruit:grunt_proto@pit_a</c>), and lost.</summary>
        public string Kept => $"{StorySquad.RecruitKind}{Kind}@{Name}";

        public string Lost => StorySquad.LostKind + Name;

        /// <summary>Mended (its core in, its BMU paid), kept so that a checkpoint finds it so: only its hack is left.</summary>
        public string Mended => "mended:" + Name;
    }

    public const string ProtoModel = "AGGRESSOR_1_GRUNT_PROTO", QuadModel = "AGGRESSOR_1_GRUNT_PROTO_QUAD";

    /// <summary>The workshop's four stands, in a row along the crane from south to north.</summary>
    public static readonly IReadOnlyList<Stand> Stands =
    [
        new("pit_a", Workshop + new Vector2(0, -9.75f), "grunt_proto", ProtoModel),
        new("pit_b", Workshop + new Vector2(0, -3.25f), "grunt_proto_quad", QuadModel),
        new("pit_c", Workshop + new Vector2(0, 3.25f), "grunt_proto", ProtoModel),
        new("pit_d", Workshop + new Vector2(0, 9.75f), "grunt_proto_quad", QuadModel),
    ];

    /// <summary>What mending an old Grunt costs, BMU (a whole mend of one of the trio's is 30), and how long Use is held.</summary>
    public const float ProtoMendBmu = 30, ProtoMendSeconds = 4;

    /// <summary>How near the workshop the Locator must come for L-7 to see it for what it is, metres.</summary>
    public const float WorkshopReach = 40;

    /// <summary>
    /// An old Grunt as the world has it: the original's Grunt 1 with an old Bolter from the workshop's rack (switched off it
    /// carries none). It is drawn by its stand's model.
    /// </summary>
    public static readonly StoryUnit ProtoUnit = new("AGGRESSOR", "GRUNT", 1, "R_BOLTER");

    /// <summary>The stand of a spot, a hack target or a recruit's clamp; null for any other.</summary>
    public static Stand? StandOf(string name) => Stands.FirstOrDefault(s => s.Name == name || s.Spot == name);

    /// <summary>The workshop's beats.</summary>
    private static StoryBeat[] WorkshopBeats =>
    [
        new("pit_protos", Open, new Always(), [new Run("the workshop's old Grunts", (world, run, director) => SetUpWorkshop(world, run, director))], ["explore"]),
        new("pit_found", Open, new AllOf(new Near(At(Workshop), WorkshopReach), new Not(new Flagged(WorkshopDone))),
            [new Say(Lines.Workshop, StoryAudience.Inner, 0)], ["pit_protos"]),
        .. Stands.SelectMany(stand => (StoryBeat[])
        [
            new("mended_" + stand.Name, Open, Taking(stand.Spot, stand.Mended), [new Keep(stand.Mended, stand.At),
                new Run("its core to hack", (world, run, director) => Mended(world, run, director, stand)),
                new Say(Lines.ProtoMended, StoryAudience.Inner, 0)], ["pit_protos"]),
            new("woken_" + stand.Name, Open, new HackDone(stand.Name), [new Run("it wakes", (world, run, director) => Wake(world, run, director, stand))],
                ["pit_protos"]),
        ]),
        // The first one woken says what all of them would ask, and the workshop is done.
        new("pit_woken", Open, new AllOf(new Flagged(Woken), new Not(new Flagged(WorkshopDone))), [new Flag(WorkshopDone), new Cue("goal workshop"),
            new Say(Lines.Proto), new Say(Lines.ProtoAnswer, StoryAudience.Inner, 0), new Say(Lines.BobProto, StoryAudience.Companion, 2), new GoalsObjective()],
            ["pit_protos"]),
    ];

    /// <summary>An old Grunt has been woken in this run.</summary>
    public const string Woken = "proto_woken";

    /// <summary>
    /// Each stand: its old Grunt woken before follows the Locator (a recruit, set down behind it) and its stand is empty, one
    /// lost stays so; any other stands in it switched off (it sees nothing, does nothing, nothing hurts it), with its spot to
    /// mend it, or, mended before, its board to hack.
    /// </summary>
    private static void SetUpWorkshop(GameWorld world, StoryRun run, StoryDirector director)
    {
        KeptPrototypes(world, run);
        foreach (var stand in Stands)
        {
            if (run.Salvage.Contains(stand.Kept) || run.Salvage.Contains(stand.Lost))
                continue;
            var machine = world.SpawnForStory(run.Options.Ship, stand.At, ProtoUnit, exact: true);
            machine.Facing = WorkshopFacing * MathF.PI / 180;
            machine.ModelAs = stand.Model;
            machine.DefCon = DefCon.High;
            machine.Weapons.Clear();
            world.SendForStory(machine, new StandGroundOrder(), null);
            world.StoryWatch(machine).Blind = true;
            world.SetStoryLamp(machine.Id, false);
            director.Held.Add(machine.Id);
            director.Cast[stand.Name] = [machine.Id];
            if (run.Salvage.Contains(stand.Mended))
            {
                run.Flags.Add(StoryMarks.Done(stand.Spot));
                Mended(world, run, director, stand);
            }
            else
                run.Field.Spots[stand.Spot] = new StorySpot(stand.At, ProtoMendSeconds, NeedsGrunt: true, Bmu: ProtoMendBmu, Uses: Core);
        }
    }

    /// <summary>
    /// The old Grunts the story keeps woken (and not lost), set down as the squad's recruits behind the Locator, facing as it
    /// does (act 1 from a checkpoint, act 2 at its start).
    /// </summary>
    internal static void KeptPrototypes(GameWorld world, StoryRun run)
    {
        if (world.HeroOf(run.Locator) is not { } locator)
            return;
        var behind = locator.Position - 10 * new Vector2(MathF.Cos(locator.Facing), MathF.Sin(locator.Facing));
        foreach (var stand in Stands.Where(s => run.Salvage.Contains(s.Kept) && !run.Salvage.Contains(s.Lost)))
            Harden(world, world.AddRecruit(stand.Kept, ProtoUnit, behind, locator.Facing * 180 / MathF.PI, exact: false)).ModelAs = stand.Model;
        // The tomb's guardian, hacked into the squad (Tomb.cs).
        if (run.Salvage.Contains(Tomb.GuardianKept) && !run.Salvage.Contains(Tomb.GuardianLost))
            world.AddRecruit(Tomb.GuardianKept, Tomb.Guardian, behind, locator.Facing * 180 / MathF.PI, exact: false);
    }

    /// <summary>The share of its hit points an old Grunt of the squad mends by itself each second while nobody hurts it (whole again in under a minute).</summary>
    public const float ProtoSelfMend = 0.02f;

    /// <summary>
    /// An old Grunt of the squad is as sturdy as one of the trio's Grunts on that old chassis would be, and its plating
    /// heavier still: a plain Grunt 1's hit points and armour three times over as every hero's are (WiredBalance), and both
    /// half again for the heavier plating the catalogue's old Grunt has (WiredCatalogue.StoryChassis): 54 and 45 for the
    /// plain machine's 12 and 10. And it mends itself between fights (<see cref="ProtoSelfMend"/>), as nothing else gives a
    /// recruit its hit points back: Use mends the trio's Grunts only. Plain, all the woken were lost in their first fight
    /// with a pair of roamers, twice; with the hit points alone one in sixteen still was, and most of the others came out
    /// of it with a handful left for the next (user 2026-12-06: "die alten Grunts sollen robuster werden").
    /// </summary>
    private static Machine Harden(GameWorld world, Machine recruit)
    {
        var old = Survival.WiredCatalogue.StoryChassis[0];
        recruit.Refit(recruit.Spec, recruit.Stats with
        {
            HitPoints = (int)MathF.Round(recruit.Stats.HitPoints * Survival.WiredBalance.HeroHitPoints * old.HitPointShare),
            Armour = (int)MathF.Round(recruit.Stats.Armour * Survival.WiredBalance.HeroArmour * old.HitPointShare),
        }, recruit.WeaponCombo, recruit.Weapons.ToList());
        if (world.RecruitOf(recruit.Id) is { } one)
            (one.SelfMend, one.Whole) = (ProtoSelfMend, recruit.HitPoints + recruit.Armour);
        return recruit;
    }

    /// <summary>Mended: its eyes light again, and its core is a Grunt's board to hack.</summary>
    private static void Mended(GameWorld world, StoryRun run, StoryDirector director, Stand stand)
    {
        foreach (var machine in director.Of(world, stand.Name))
            world.SetStoryLamp(machine.Id, true);
        run.Hacks.Registered[stand.Name] = (HackKind.Grunt, stand.Panel);
    }

    /// <summary>Hacked awake: it steps out of its stand as a recruit of the squad, an old Bolter from the rack on it, kept.</summary>
    private static void Wake(GameWorld world, StoryRun run, StoryDirector director, Stand stand)
    {
        foreach (var held in director.Of(world, stand.Name).ToList())
        {
            director.Held.Remove(held.Id);
            world.WithdrawForStory(held.Id);
        }
        director.Cast.Remove(stand.Name);
        run.Hacks.Registered.Remove(stand.Name);
        var woken = Harden(world, world.AddRecruit(stand.Kept, ProtoUnit, stand.At, WorkshopFacing, exact: true));
        woken.ModelAs = stand.Model;
        run.Flags.Add(Woken);
        new Keep(stand.Kept, stand.At).Do(world, run, director);
        StoryEvents.Cue(world, $"proto woken {stand.Name}", stand.At, woken.Id);
    }
}
