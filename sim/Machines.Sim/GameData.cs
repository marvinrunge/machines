using Machines.Import.Model;
using Machines.Import.Parm;
using Machines.Import.Planets;
using Machines.Import.Research;
using Machines.Import.Scenarios;

namespace Machines.Sim;

/// <summary>Everything the simulation reads from the original data, loaded once per game.</summary>
public sealed class GameData
{
    public required ParmData Parm { get; init; }
    public required ResearchTree ResearchTree { get; init; }
    public required ConstructionOrder ConstructionOrder { get; init; }
    public required IReadOnlyList<FactoryBuildList> FactoryLists { get; init; }

    /// <summary>The <c>data/original</c> folder (the original game's <c>data</c> folder, plus <c>models</c> and <c>sounds</c>).</summary>
    public required string Folder { get; init; }

    public static GameData Load(string originalDataFolder) => new()
    {
        Folder = originalDataFolder,
        // Wired's own machines are levels of the original's types beyond its own; nothing of the original asks for them.
        // The virus flies further than the original's (VirusRules).
        Parm = Combat.VirusRules.Extend(Survival.WiredMachines.Extend(ParmDataParser.Load(Path.Combine(originalDataFolder, "parmdata.dat")))),
        // The Demon Warlord is the remake's own addition to both.
        ResearchTree = Combat.VirusRules.Extend(ResearchTreeParser.Load(Path.Combine(originalDataFolder, "global.rst"))),
        ConstructionOrder = ConstructionOrderParser.Load(Path.Combine(originalDataFolder, "global.cst")),
        FactoryLists = Combat.VirusRules.Extend(FactoryBuildListParser.Load(Path.Combine(originalDataFolder, "factory.bld"))),
    };

    /// <summary>The <c>data/maps</c> folder beside <see cref="Folder"/>: the remake's own maps, such as the showcase.</summary>
    public string MapsFolder => Path.GetFullPath(Path.Combine(Folder, "..", "maps"));

    /// <summary>A scenario of the remake's own (<see cref="MapsFolder"/>), or else the original's.</summary>
    public Scenario LoadScenario(string name)
    {
        var own = Path.Combine(MapsFolder, name + ".scn");
        return ScenarioParser.Load(File.Exists(own) ? own : Path.Combine(Folder, name + ".scn"));
    }

    /// <summary>An AI script by its file's name: one of the remake's own maps (<see cref="MapsFolder"/>), or else the original's.</summary>
    public AiScript LoadAiScript(string path)
    {
        var own = Path.Combine(MapsFolder, Path.GetFileName(path));
        return AiScriptParser.Load(File.Exists(own) ? own : Path.Combine(Folder, Path.GetFileName(path)));
    }

    /// <summary>A research file by its name: one of the remake's own maps (<see cref="MapsFolder"/>), such as the test range's, or else the original's.</summary>
    public ScenarioResearch LoadResearch(string path)
    {
        var own = Path.Combine(MapsFolder, Path.GetFileName(path));
        return ScenarioResearchParser.Load(File.Exists(own) ? own : Path.Combine(Folder, Path.GetFileName(path)));
    }

    /// <summary>The <c>data/planets</c> folder beside <see cref="Folder"/>: the remake's own planets, such as the story's ship decks.</summary>
    public string PlanetsFolder => Path.GetFullPath(Path.Combine(Folder, "..", "planets"));

    /// <summary>A planet of the remake's own (<see cref="PlanetsFolder"/>), or else the original's.</summary>
    public Planet LoadPlanet(string name)
    {
        var own = Path.Combine(PlanetsFolder, name);
        return Planet.Load(Directory.Exists(own) ? own : Path.Combine(Folder, "models", "planet", name));
    }

    /// <summary>The machines a factory of this type and level offers (exactly its level's list, as in the original).</summary>
    public IReadOnlyList<ResearchKey> FactoryOffer(string factoryType, int level) =>
        FactoryLists.FirstOrDefault(l => l.FactoryType == factoryType && l.HardwareLevel == level)?.Machines ?? [];
}
