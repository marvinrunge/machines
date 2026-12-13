using System.Numerics;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Sim.Story;

/// <summary>
/// The armoury's explosive barrels (play test 2026-12-12, P-14, decision E5: the fight with Old Iron was one long burst of
/// Bolter fire). His armour holds the trio's rounds off: only <see cref="BolterShare"/> of a hit gets through, except while
/// he stands stunned from a crash with his radiator open, as before. What decides the fight is a barrel going off beside him:
/// it takes <see cref="BossShare"/> of his hit points whatever his armour, so three and the Bolters' chipping, or four, bring
/// him down. Two stand in the armoury (deck props <c>fass_1</c> by its west wall and <c>fass_2</c> by the wall across from
/// gate N, both clear of the batches' doors, posts and lines of fire), four more in the store along the freight
/// ramp's far end behind gate N (<c>fass_lager_1</c> to <c>_4</c>; his own way in opens the gate, and they stand out of a
/// blast's reach of where he comes in, so they cannot be shot off beside him as he passes); the Grunts fetch those on the
/// Locator's order (<see cref="OrderTarget"/>), and a person's Grunt takes one up by driving into it, as it pushes a crate.
/// A barrel goes off when its few hit points are gone, when his charge runs into it, or when the Grunt carrying it is hit.
/// Until he is in the room, and after he is down, the barrels are safe: nothing sets them off, so none is lost to a stray
/// round of the batches before him and the escape keeps its own measure. What the barrels keep is here; the rules are
/// GameWorld.StoryBarrels.
/// </summary>
public sealed class StoryBarrels
{
    /// <summary>The scenario's artefact type of a barrel (data/maps/prolog.scn, from the deck's props of that type).</summary>
    public const string Type = "fuel_barrel";

    /// <summary>The names of the deck's props that are the store's barrels start so.</summary>
    public const string StorePrefix = "fass_lager_";

    /// <summary>
    /// The share of a hit of the trio's weapons that gets through Old Iron's armour: one in <see cref="BolterOneIn"/>, a tenth.
    /// Counted in whole points (<see cref="Dent"/>): a hit of 4 adds 4 tenths, and each tenth hit that fills a point takes it;
    /// the hits between take nothing at all (the armour's rule would take a point for each, GameWorld.StoryDent).
    /// </summary>
    public const int BolterOneIn = 10;
    public const float BolterShare = 1f / BolterOneIn;

    /// <summary>The share of his hit points a barrel going off within <see cref="Radius"/> takes from Old Iron, his armour ignored.</summary>
    public const float BossShare = 0.3f;

    /// <summary>The share of its hit points any other machine of the ship loses to a barrel: all of them (his escorts).</summary>
    public const float FoeShare = 1;

    /// <summary>The share of its hit points a hero of the trio standing too near loses, by the story's difficulty.</summary>
    public static float TrioShare(StoryDifficulty difficulty) => difficulty switch
    {
        StoryDifficulty.Easy => 0.12f,
        StoryDifficulty.Hard => 0.35f,
        _ => 0.25f,
    };

    /// <summary>How far from a barrel's middle its blast reaches a machine's edge (m), and how near another barrel must stand to go off with it.</summary>
    public const float Radius = 6, ChainRadius = 3;

    /// <summary>The share of its pace a Grunt keeps while it carries a barrel.</summary>
    public const float CarryPace = 0.6f;

    /// <summary>
    /// What the order to carry a barrel has for <see cref="StoryOrderCommand.Target"/>, with <see cref="CompanionOrder.Distract"/>
    /// for its order and the place to set the barrel down for its point. It rides on an order the protocol knows, so that a
    /// relay built before the barrels reads it (the relay parses every command, and a new order's name would not parse).
    /// </summary>
    public const int OrderTarget = -1;

    /// <summary>After so many of the trio's hits have done nothing to him, a Grunt says what would (the beat <c>barrel_hint</c>).</summary>
    public const int HintAfter = 12;

    /// <summary>The name a barrel's blast has as a weapon, in the hits it deals.</summary>
    public const string Weapon = "BARREL";

    /// <summary>What the place a Grunt carries its barrel to is called when the Locator pointed nowhere it can go: into Old Iron's way to the Locator (CompanionBot.Barrel).</summary>
    public const string AtBoss = "boss";

    // ---- what it keeps ------------------------------------------------------------------------------

    /// <summary>Where barrels go off on the next look of the armoury (set off by a hit; the look deals the blast).</summary>
    public List<Vector2> Pending { get; } = [];

    /// <summary>What the trio's hits on Old Iron have added up to under a whole hit point, in <see cref="BolterOneIn"/>ths of one: the tenths are not lost.</summary>
    public int Dent { get; set; }

    /// <summary>While a hit of the trio's that got through is dealt, the armour he keeps (the hit is set whole, which would spend it).</summary>
    internal int? KeepArmour { get; set; }

    /// <summary>The trio's hits on him that took nothing, the barrels gone off, and the tick the view was last told of a round glancing off.</summary>
    public int Shrugged { get; set; }
    public int Blasts { get; set; }
    public int ShrugCue { get; set; } = int.MinValue / 2;

    /// <summary>While a blast's hit is dealt (GameWorld.BlastBarrel), its share for the harm seam.</summary>
    internal float? BlastShare { get; set; }

    /// <summary>Whether it keeps anything (the run's checksum mixes it in only then, so a run without barrels keeps its sums).</summary>
    public bool Any => Pending.Count > 0 || Dent != 0 || Shrugged != 0 || Blasts != 0;

    /// <summary>A fingerprint of what it keeps, for the run's checksum.</summary>
    public long Fingerprint()
    {
        var hash = new WiredHash();
        foreach (var at in Pending)
        {
            hash.Mix(BitConverter.SingleToInt32Bits(at.X));
            hash.Mix(BitConverter.SingleToInt32Bits(at.Y));
        }
        hash.Mix(Dent);
        hash.Mix(Shrugged);
        hash.Mix(Blasts);
        hash.Mix(ShrugCue);
        return hash.Value;
    }
}

public static partial class When
{
    /// <summary>Old Iron's armour has shrugged off so many of the trio's hits.</summary>
    public sealed record Shrugged(int Hits) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => run.Barrels.Shrugged >= Hits;
    }
}
