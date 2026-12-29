namespace Machines.Sim.Survival;

/// <summary>
/// The core of a growing arena's hero: one of three of its line, bought at its own pod from the second stage on. It changes how
/// the machine is played where the modules only make it stronger; another may be bought in its place, for the whole price.
/// </summary>
/// <param name="Line">The line it is made for (<see cref="ArenaLine.Id"/>).</param>
public sealed record ArenaCore(string Id, string Line, string Name, string About);

/// <summary>
/// The cores of the arena's lines and their numbers (docs/KAMPF-PLAN.md section 15, user 2026-12-29: "ok eigene builds einbauen").
/// What they do is where the ability or the hit they change is: GameWorld.ArenaPowers and GameWorld.ArenaCores.
/// </summary>
public static class ArenaCores
{
    /// <summary>What a core costs, and the stage from which it can be bought.</summary>
    public const int Price = 550, FromStage = 1;

    /// <summary>The places for modules every hero of a growing arena has, whatever its chassis.</summary>
    public const int ModulePlaces = 6;

    public static readonly IReadOnlyList<ArenaCore> All =
    [
        new("storm", "grunt", "Storm core", "The assault readies the shield plate at once and comes back a quarter sooner."),
        new("grenadier", "grunt", "Grenadier core", "Grenades leave a field of splinters for 4 s that hurts and slows."),
        new("sharpshooter", "grunt", "Sharpshooter core", "Every fifth hit of the weapons is critical."),

        new("executioner", "reaper", "Executioner core", "30 % more damage to machines below 40 % of their hit points."),
        new("bladecore", "reaper", "Blade core", "The blade strike gains twice from ability power and gives back a third of its damage as hit points."),
        new("shade", "reaper", "Shade core", "Takes half the damage for 2.5 s after the leap lands."),

        new("bulwark", "knight", "Bulwark core", "The energy mantle throws a third of what it takes up back at the shooter."),
        new("burner", "knight", "Burner core", "The jet burn is wider and burns longer, both by 40 %."),
        new("reactorcore", "knight", "Reactor core", "What the mantle takes up makes the next great ability up to half as strong again."),

        new("fortress", "ballista", "Fortress core", "Anchored, it shields allies within 18 m behind it: they take 40 % less damage."),
        new("artillery", "ballista", "Artillery core", "Its weapons reach 20 % further and the rocket carpet is a third wider."),
        new("barrage", "ballista", "Barrage core", "Fires faster the longer it stands still, up to half as fast again after 6 s."),

        new("engineer", "tactician", "Engineer core", "The repair field also gives allies in it an energy mantle."),
        new("disruptor", "tactician", "Disruptor core", "The jamming pulse hits all enemies within 12 m of the first."),
        new("orbital", "tactician", "Orbital core", "The ion strike is ready again 35 % sooner."),

        new("plague", "spy", "Plague core", "What a mine hits catches the virus, and the virus jumps sooner and to more machines."),
        new("minelayer", "spy", "Minelayer core", "Five mines in store, fourteen on the ground, and each deals 40 % more."),
        new("puppeteer", "spy", "Puppeteer core", "Troops taken over deal half as much again, take a third less and stay half as long again."),

        new("foreman", "dozer", "Foreman core", "Turrets are built in 1.5 s and stand half as long again."),
        new("mason", "dozer", "Mason core", "The steel wall repairs allies within 12 m of it."),
        new("siren", "dozer", "Siren core", "The red alert makes allied heroes fire faster too."),
    ];

    public static ArenaCore? Find(string? id) => All.FirstOrDefault(c => c.Id == id);

    public static IEnumerable<ArenaCore> Of(ArenaLine line) => All.Where(c => c.Line == line.Id);

    // ---- the numbers ----------------------------------------------------------------------------------

    public const float StormWait = 0.75f;
    public const float SplinterTime = 4, SplinterDamage = 16, SplinterSlow = 0.25f, SplinterSlowTime = 0.5f;
    public const int SharpshooterEvery = 5;

    public const float ExecutionBelow = 0.4f, ExecutionShare = 1.3f;
    public const float BladeHeal = 0.33f;
    public const float ShadeTime = 2.5f, ShadeShare = 0.5f;

    public const float BulwarkBack = 0.33f;
    public const float BurnerMore = 1.4f;

    /// <summary>The share of its life the mantle must take up for the whole surge, and what that adds to the great ability.</summary>
    public const float ReactorFull = 0.25f, ReactorSurge = 0.5f;

    public const float FortressReach = 18, FortressShare = 0.6f;
    public const float ArtilleryRange = 1.2f, ArtilleryCarpet = 1.33f;

    /// <summary>What a barrage adds to its reload's pace once it has stood so many seconds.</summary>
    public const float BarrageHaste = 0.5f, BarrageTime = 6;

    /// <summary>The share of an ally's life its mantle from a repair field takes up.</summary>
    public const float EngineerMantle = 0.12f;

    public const float DisruptorReach = 12;
    public const float OrbitalWait = 0.65f;

    /// <summary>The seconds between two jumps of a plague's virus, and the most machines one shot and one carrier reach (3, 5 and 5 without).</summary>
    public const int PlagueJump = 2, PlagueMost = 7;
    public const int MinelayerStock = 5, MinelayerMost = 14;
    public const float MinelayerDamage = 1.4f;
    public const float PuppetDamage = 1.5f, PuppetTakes = 0.67f, PuppetTime = 1.5f;

    public const float ForemanBuild = 0.6f, ForemanTime = 1.5f;
    public const float MasonMend = 0.035f, MasonReach = 12;
    public const float SirenHaste = 0.25f;
}
