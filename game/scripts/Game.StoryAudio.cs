using Godot;

namespace Machines.Game;

// The story's sound in the match (StoryAudio): made only when a story is played, so every other match sounds as before.
public partial class Game
{
    private StoryAudio? _storyAudio;

    /// <summary>
    /// A story chapter has its own sound in place of the soundtrack: the menu's tune fades out, and <see cref="StoryAudio"/>
    /// plays the lines, the rooms, the sound effects and the music by threat. It reads the world (the Thresher, the section,
    /// the Locator's health) and changes nothing in it.
    /// </summary>
    private void SetUpStoryAudio()
    {
        if (World.Story is not { } story)
            return;
        Music.Silence();
        var locator = story.Locator;
        _storyAudio = new StoryAudio
        {
            Deck = World.Deck,
            ThresherDistance = listener => ThresherDistance(listener, World.Players.RaceOf(locator)),
            // The most suspicious seeker's suspicion of this player's hero (the sight's, GameWorld.StorySuspicionOf).
            Suspicion = () => World.HeroOf(Me) is { } mine ? World.StorySuspicionOf(mine.Id) : 0,
            Section = () => World.Story?.Section ?? 1,
            Booting = () => World.Story?.Flags.Contains(Machines.Sim.Story.StoryMarks.Boot) == true,
            Daylight = () => World.Story?.Flags.Contains(Machines.Sim.Story.StoryMarks.Daylight) == true,
            Fighting = StoryFight,
            LocatorHealth = () => World.HeroOf(locator) is { MaxHitPoints: > 0 } hero ? (float)hero.HitPoints / hero.MaxHitPoints : 1,
            Shown = () => !Hidden,
            Over = () => World.Story?.Over ?? true,
            Chapter = story.Options.Chapter,
            StartCheckpoint = story.Options.Checkpoint,
            CountdownLeft = () => World.Story?.Timers.TryGetValue(Machines.Sim.Story.StoryMarks.Countdown, out var ends) == true ? MathF.Max(0, ends - World.Time) : null,
        };
        AddChild(_storyAudio);
    }

    /// <summary>
    /// Whether a foe attacks the trio near where the story is heard (act 1's fight music): a living machine with an attack
    /// order on one of the trio, within <see cref="Act1Score.FightReach"/> of this player's hero.
    /// </summary>
    private bool StoryFight()
    {
        if (World.Wired is not { } wired || World.HeroOf(Me) is not { } mine)
            return false;
        foreach (var machine in World.Machines)
        {
            if (machine.IsDead || machine.Order is not Machines.Sim.World.AttackOrder attack || (machine.Position - mine.Position).Length() > Act1Score.FightReach)
                continue;
            foreach (var hero in wired.Heroes.Values)
                if (hero.Hero == attack.Target)
                    return true;
        }
        return false;
    }

    // How far the nearest hostile Thresher (Wired's Reaper 4) is from where the story is heard, on the ground; null without one.
    private float? ThresherDistance(Vector3 listener, Machines.Import.Model.Race race)
    {
        float? nearest = null;
        foreach (var machine in World.Machines)
        {
            if (machine.IsDead || machine.Race == race || !machine.IsType("AGGRESSOR", "ASSASSIN") || machine.Stats.HardwareLevel != 4)
                continue;
            var distance = new Vector2(machine.Position.X - listener.X, machine.Position.Y - listener.Z).Length();
            if (nearest is null || distance < nearest)
                nearest = distance;
        }
        return nearest;
    }
}
