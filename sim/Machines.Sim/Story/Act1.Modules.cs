using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's modules and its first ability, all found, none bought (user 2026-12-19: "Alle Module und Fähigkeiten soll man
// finden müssen"; the places as proposed and agreed the same day). Each is a part the trio keeps (StoryParts.ModuleKind,
// AbilityKind) and fits in the pod's hangar, into the chassis' module slots or the hero's two ability slots as in Wired.
// Three lie where nothing else is to be had and have spots of their own here: the night vision in the old Locator on the
// graveyard, armour plates in the stern field, a repair system in the workshop. The canyon outpost's store holds a drive,
// the bunker's weapon store a targeting computer (Bunker.cs) and the tomb's guardian the ability Supercharge (Tomb.cs).
public static partial class Act1
{
    /// <summary>A module or ability lying on its own: its spot's name, where it lies, what it gives, how long Use is held.</summary>
    public sealed record ModuleFind(string Name, Vector2 At, string Find, float Seconds)
    {
        /// <summary>The find as the story keeps it, named for its spot (<see cref="StoryParts.Plain"/>).</summary>
        public string Kept => $"{Find}@{Name}";
    }

    /// <summary>The night vision, stripped from the old Locator's eye box beside its fragment.</summary>
    public const string NightVisionSpot = "grave_nightvision";

    /// <summary>The finds lying on their own (made when first asked for: the places they lie by are set in other files of the act).</summary>
    public static IReadOnlyList<ModuleFind> ModuleFinds => ModuleFindsOnce.Value;

    private static readonly Lazy<IReadOnlyList<ModuleFind>> ModuleFindsOnce = new(() =>
    [
        new(NightVisionSpot, OldLocator + new Vector2(2.5f, 0), StoryParts.Module("nightvision"), StripSeconds),
        new("stern_plates", new(2350, 1092), StoryParts.Module("plates"), 4),
        new("workshop_repair", Workshop + new Vector2(9, -15), StoryParts.Module("repair"), 4),
    ]);

    /// <summary>The canyon outpost's store gives a drive besides its BMU.</summary>
    public const string OutpostDrive = "module:drive@canyon_store";

    /// <summary>The finds' beats: their spots from the morning on (done at once for one kept before), each kept as it is taken.</summary>
    private static StoryBeat[] ModuleBeats =>
    [
        new("module_spots", Open, new Always(), [new Run("the modules' spots", (_, run, _) => ModuleSpots(run))], ["explore"]),
        .. ModuleFinds.Select(f => new StoryBeat("take_" + f.Name, Open, Taking(f.Name, f.Kept), [new Keep(f.Kept, f.At)], ["module_spots"])),
    ];

    private static void ModuleSpots(StoryRun run)
    {
        foreach (var find in ModuleFinds)
        {
            if (run.Salvage.Contains(find.Kept))
                run.Flags.Add(StoryMarks.Done(find.Name));
            else
                run.Field.Spots[find.Name] = new StorySpot(find.At, find.Seconds);
        }
    }
}
