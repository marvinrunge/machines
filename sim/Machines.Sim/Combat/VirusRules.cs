using Machines.Import.Model;
using Machines.Import.Research;

namespace Machines.Sim.Combat;

/// <summary>
/// What the Virus Accelerator does, the remake's own rules. The original names the weapon, gives it values and an icon and has
/// machines report that they are infected, but its game never says what an infection does. Here it drains a machine and
/// spreads to others; it turns nobody, which is the orb of treachery's work. The numbers are set for a Demon Warlord
/// to be worth as much as a Judas: in simulated fights (a commander and n-1 Knight 4s against n machines of one kind, n of 1,
/// 5 and 10) the two won about as often, 72 and 70 times in a hundred against Knights 3 and 4 and Reapers 3, the Demon more often
/// against crowds of Knights, the Judas against Reapers.
/// </summary>
public static class VirusRules
{
    public const string Weapon = "VIRUS";

    /// <summary>How far the bolt flies: as far as the orb. The original's 15 m, and 45 m too, are nearer than a commander lives to come up to.</summary>
    public const float Range = 90;

    /// <summary>How long an infection lasts, and how long a machine is immune once it is over, in seconds.</summary>
    public const int Lasts = 10, Immune = 5;

    /// <summary>
    /// What a machine loses each second, in thousandths of its full armour and hit points together: any machine, a hero
    /// and a boss of the waves.
    /// </summary>
    public const int Drain = 80, HeroDrain = 40, BossDrain = 16;

    /// <summary>An infected machine passes the virus on every this many seconds, and once more as it is destroyed.</summary>
    public const int JumpEvery = 3;

    /// <summary>How far it jumps, to the edge of the next machine, in metres.</summary>
    public const float JumpReach = 10;

    /// <summary>How many machines one shot can infect in all, the one it hit among them, and how many one carrier can keep infected at once.</summary>
    public const int MostPerShot = 5, MostPerCarrier = 5;

    /// <summary>
    /// What an infection has taken after <paramref name="seconds"/> whole seconds from a machine whose full armour and hit
    /// points come to <paramref name="whole"/>, in whole points, so that small machines lose their share too.
    /// </summary>
    public static int Taken(int whole, int drain, int seconds) => whole * drain * seconds / 1000;

    /// <summary>The Demon Warlord, the one machine that carries it: the original names him in its texts and scripts and never offers him.</summary>
    public static readonly ResearchKey Demon = new("ADMINISTRATOR", "COMMANDER", 5, "L_PULSE_CANNON_R_VIRUS");

    /// <summary>What he comes after: the commander of his level with two pulse cannons.</summary>
    private static readonly ResearchKey Before = new("ADMINISTRATOR", "COMMANDER", 5, "LR_PULSE_CANNON_X2");

    /// <summary>
    /// The original's tree with the Demon Warlord behind the commander of his level, as the Judas is in it: he takes a
    /// Brainbox, and as many BMUs in the factory as a Judas (380), being worth as much. A match offers him only where
    /// <see cref="World.MatchOptions.HasDemon"/> says so (MatchSetup).
    /// </summary>
    public static ResearchTree Extend(ResearchTree tree) => tree.Find(Demon) is not null || tree.Find(Before) is not { } before ? tree : new ResearchTree(
    [
        .. tree.Items,
        before with
        {
            Key = Demon,
            TechLevel = 3,
            ResearchCost = 190,
            Parent = Before,
            FactoryCost = new FactoryCostAdjustment(Relative: true, Amount: 30),
        },
    ]);

    /// <summary>The original's factory lists with the Demon Warlord at the end of each that builds the commander of his level.</summary>
    public static IReadOnlyList<FactoryBuildList> Extend(IReadOnlyList<FactoryBuildList> lists) => lists
        .Select(l => l.Machines.Contains(Before) && !l.Machines.Contains(Demon) ? l with { Machines = [.. l.Machines, Demon] } : l).ToList();

    /// <summary>The original's weapons with the virus's range as it is here.</summary>
    public static ParmData Extend(ParmData parm) => parm with
    {
        Weapons = parm.Weapons.Select(w => w.TypeName == Weapon ? w with { Range = Range } : w).ToList(),
    };
}
