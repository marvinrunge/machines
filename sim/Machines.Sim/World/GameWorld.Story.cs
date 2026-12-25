using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Story;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// The story, the remake's own: a chapter played in first person by the Locator and the two Grunts it wakes, on a ship deck
/// (<see cref="Deck"/>). The heroes are Wired's (a <see cref="WiredRun"/> in phase <see cref="WiredPhase.Story"/>, with no
/// waves, shop, hangar or pod), as a battle borrows them; what is the story's own is here. Nothing here runs without
/// <see cref="Story"/>.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>The story's chapter under way, in a story match; null in every other match.</summary>
    public StoryRun? Story { get; private set; }

    /// <summary>The deck the story is played on: the planet's.</summary>
    public Deck? Deck => Planet.Deck;

    /// <summary>
    /// Starts the chapter: each of the three seats gets its hero, unarmed, at its marker on the deck (the Locator in its
    /// clamp, Ike and Bob in theirs), looking the way the marker does. A Grunt the computer plays follows the Locator for
    /// now. Every checkpoint starts where the chapter does until the director sets the world up for it.
    /// </summary>
    internal void StartStory(StoryOptions options)
    {
        // On a deck the seats start at its markers; a chapter on open ground names its own places (StoryScripts.OpenSpawns).
        var deck = Planet.Deck;
        var open = deck is null ? StoryScripts.OpenSpawns(options.Chapter)
            ?? throw new ArgumentException($"chapter {options.Chapter} is played on a deck, which planet {Planet.Name} has none of") : null;
        Wired = new WiredRun(new WiredOptions()) { Phase = WiredPhase.Story, Enemy = options.Ship };
        var run = Story = new StoryRun(options);
        // The crash planet's map starts as far uncovered as the host's story has seen it (StoryFog).
        if (deck is null && StoryOptions.OnCrashPlanet(options.Chapter))
            run.Fog.Open(Planet.Surface.Width, Planet.Surface.Depth, options.Seen);
        var seats = StorySeats.Of(Players, options.Race);
        // At the chapter's spawns, or where the way in from the deck it left comes out (StoryOptions.Entry).
        var starts = deck is null ? null : StorySeats.StartsOn(deck, options.Entry);
        for (var i = 0; i < seats.Count; i++)
        {
            var player = seats[i];
            var state = WiredState.ForStory(options.Race, StorySeats.Chassis[i], player);
            Wired.Heroes[player] = state;
            run.Seats.Add(player);
            var (at, angle) = open is not null ? open[i] : (starts![i].Position, starts[i].Angle);
            var hero = AddHero(options.Race, at, HeroBuild.Resolve(Data, state.Loadout), player);
            hero.Facing = angle * MathF.PI / 180;
            state.Hero = hero.Id;
            GiveStoryDrive(run, hero);
        }
        // The computer plays every Grunt's seat no person sits at (co-op, GameWorld.StoryCoop).
        SettleStorySeats(run);
        // The director sets the world up for the checkpoint the chapter starts from (StoryDirector, StoryScripts).
        run.Director.LearnTypes(Artefacts);
        if (!run.Options.Unscripted)
            StoryScripts.SetUp(this, run);
    }

    /// <summary>A tick of the story: the sight, the hacks, the companions, then the director and its script (<see cref="StoryDirector"/>).</summary>
    private void UpdateStory()
    {
        if (Story is not { Over: false } run)
            return;
        // First, so what came of the seekers' looks is there for the rest of the tick to read (StorySight.News). Each part
        // timed on its own for tools/sim-bench (prologue).
        Timed("  story sight", UpdateSight);
        Timed("  story hacks", UpdateHacks);
        Timed("  story companions", UpdateCompanions);
        Timed("  story squad", UpdateSquad);
        // What the sight and the companions told this tick, for the director (Hear).
        TellDirector(run);
        Timed("  story director", () => run.Director.Update(this, run));
        UpdateSkyfall(run);
        run.Fog.Update(this, run);
        // Last, so the sprint the director freed this tick and the heat of this tick's moves count from the next.
        Timed("  story drives", UpdateDrives);
        LeaveByExit(run);
    }

    /// <summary>
    /// The deck's exits (<see cref="StoryExits"/>), while they are open (<see cref="StoryMarks.ExitsOpen"/>): the Locator
    /// standing in one ends the chapter there (<see cref="StoryEnding.Left"/>), and the run tells where the exit leads. The
    /// Grunts come along wherever they stand.
    /// </summary>
    private void LeaveByExit(StoryRun run)
    {
        if (run.Over || !run.Flags.Contains(StoryMarks.ExitsOpen) || Planet.Deck is not { } deck || HeroOf(run.Locator) is not { } locator)
            return;
        if (StoryExits.At(deck, locator.Position) is not { } exit)
            return;
        run.Exit = exit;
        run.Ending = StoryEnding.Left;
    }

    /// <summary>
    /// A hero of the story fell. The Locator's fall ends the chapter (it starts again from its checkpoint); a Grunt's is
    /// only told, as the companions' own downed state (plan WP-F) will keep them from falling at all.
    /// </summary>
    private void StoryHeroDown(StoryRun run, WiredState state, int id)
    {
        var fell = _events.Find(e => e.Kind == GameEventKind.Destroyed && e.Actor == id);
        state.Hero = null;
        state.Stats.Deaths++;
        Raise(new GameEvent(GameEventKind.WiredHeroDied, id, fell?.Position ?? Vector2.Zero, (int)state.Race, "0", Player: state.Player));
        if (state.Player == run.Locator && !run.Over)
            run.Ending = StoryEnding.LocatorLost;
    }

    /// <summary>
    /// The chapter ends when its run says so: the trio's race is out, the borrowed run ended, and the story tells why. Nobody
    /// wins by fighting; a story match never ends by annihilation (the ship has nothing on the map at first).
    /// </summary>
    private void CheckStoryEnd()
    {
        if (Story is not { Over: true } run || Wired is not { Phase: not WiredPhase.Ended } heroes)
            return;
        heroes.Phase = WiredPhase.Ended;
        // Got away, or on to the next deck: the trio's race wins the chapter.
        if (run.Ending is StoryEnding.Escaped or StoryEnding.Left)
        {
            Winner = run.Options.Race;
            return;
        }
        if (!Races[run.Options.Race].Defeated)
        {
            Races[run.Options.Race].Defeated = true;
            Raise(new GameEvent(GameEventKind.RaceDefeated, 0, Vector2.Zero, Detail: run.Options.Race.ToString()));
        }
        Raise(new GameEvent(GameEventKind.StoryFailed, 0, Vector2.Zero, (int)run.Options.Race, run.Ending.ToString(), Player: run.Locator));
    }

    /// <summary>The story's state for the checksum: the run and the deck it is played on.</summary>
    private long StoryFingerprint() => Story!.Fingerprint() * 31 + (Deck?.Fingerprint ?? 0);

    /// <summary>A story command applies itself (<see cref="StoryCommand.ApplyTo"/>); outside a story there is none to apply.</summary>
    private string? ApplyStory(StoryCommand command) => Story is null ? "no story" : command.ApplyTo(this);
}
