namespace Machines.Sim.Survival;

/// <summary>
/// The colours a player gave a hero of Wired or a battle, each as <c>#rrggbb</c>; null keeps its race's. Only the views show
/// them (the HD look's mixed paint) and nothing in the simulation reads them: they travel with the hero so that the other
/// players and a recording show it as its player does. <c>Camo</c> is the pattern on the main colour (user 2026-12-26), 0 none,
/// else one of <see cref="Patterns"/>; a game from before it shows the plain colour.
/// </summary>
public sealed record HeroPaint(string? Main = null, string? Second = null, string? Metal = null, string? Energy = null, int Camo = 0)
{
    /// <summary>The patterns by their number; the first is none.</summary>
    public static readonly string[] Patterns = ["Plain", "Blotches", "Splinters", "Pixels", "Stripes", "Hexagons"];

    /// <summary>Whether every colour is one: what comes from a file or another client may be anything.</summary>
    public bool IsValid() => Good(Main) && Good(Second) && Good(Metal) && Good(Energy) && Camo >= 0 && Camo < Patterns.Length;

    /// <summary>The paint as it may be kept and sent: null where nothing is painted or something is no colour.</summary>
    public static HeroPaint? Kept(HeroPaint? paint) => paint is null || paint == new HeroPaint() || !paint.IsValid() ? null : paint;

    private static bool Good(string? colour) => colour is null || colour.Length == 7 && colour[0] == '#' && colour.AsSpan(1).IndexOfAnyExcept("0123456789abcdefABCDEF") < 0;
}
