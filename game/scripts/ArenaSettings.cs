using Godot;
using Machines.Import.Model;
using Machines.Sim.Survival;

namespace Machines.Game;

/// <summary>
/// What the player last chose for an arena: machine, map, how well the bots play, the team's colour and the machine's paint, kept in
/// <c>user://settings.cfg</c>. Nothing earned is kept: every arena starts from the same place. Arena is the remake's own addition.
/// </summary>
public static class ArenaSettings
{
    private const string Settings = "user://settings.cfg", Section = "arena";

    private static string? _machine;
    private static string _map = "";
    private static ArenaBots _bots = ArenaBots.Normal;
    private static Race _colour = Race.Red;
    private static HeroPaint? _paint;
    private static bool _told;

    /// <summary>The colours a team may wear here; the fourth is the boss'.</summary>
    public static readonly IReadOnlyList<Race> Colours = [Race.Red, Race.Blue, Race.Green];

    /// <summary>The chassis of the machine to drive, one of <see cref="ArenaCatalogue.Machines"/>.</summary>
    public static string Machine
    {
        get { Read(); return _machine!; }
        set { Read(); _machine = value; Keep("machine", value); }
    }

    /// <summary>The scenario of the map.</summary>
    public static string Map
    {
        get { Read(); return _map; }
        set { Read(); _map = value; Keep("map", value); }
    }

    public static ArenaBots Bots
    {
        get { Read(); return _bots; }
        set { Read(); _bots = value; Keep("bots", value.ToString()); }
    }

    public static Race Colour
    {
        get { Read(); return _colour; }
        set { Read(); _colour = value; Keep("colour", value.ToString()); }
    }

    /// <summary>Whether the player has seen how an arena is played: the page shows it by itself the first time.</summary>
    public static bool Told
    {
        get { Read(); return _told; }
        set { Read(); _told = value; Keep("told", value ? "yes" : ""); }
    }

    public static HeroPaint? Paint
    {
        get { Read(); return _paint; }
        set
        {
            Read();
            _paint = HeroPaint.Kept(value);
            Keep("paint", _paint is { } p ? string.Join(",", p.Main, p.Second, p.Metal, p.Energy) : "");
        }
    }

    private static void Read()
    {
        if (_machine is not null)
            return;
        var config = new ConfigFile();
        _ = config.Load(Settings);
        string Text(string key) => (string)config.GetValue(Section, key, "");
        _machine = ArenaCatalogue.Machine(Text("machine"))?.Chassis ?? ArenaCatalogue.Machines[0].Chassis;
        _map = ArenaCatalogue.Ground(Text("map"))?.Scenario ?? ArenaCatalogue.Maps[0].Scenario;
        _bots = Enum.TryParse<ArenaBots>(Text("bots"), out var bots) ? bots : ArenaBots.Normal;
        _colour = Enum.TryParse<Race>(Text("colour"), out var colour) && Colours.Contains(colour) ? colour : Race.Red;
        _told = Text("told") == "yes";
        var words = Text("paint").Split(',').Select(w => w.Length > 0 ? w : null).ToArray();
        _paint = words.Length == 4 && new HeroPaint(words[0], words[1], words[2], words[3]) is var paint && paint.IsValid() ? HeroPaint.Kept(paint) : null;
    }

    private static void Keep(string key, string value)
    {
        var config = new ConfigFile();
        _ = config.Load(Settings);
        config.SetValue(Section, key, value);
        config.Save(Settings);
    }
}
