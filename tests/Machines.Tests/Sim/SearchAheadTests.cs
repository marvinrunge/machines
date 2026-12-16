using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>
/// The path searches made ahead of a tick on other threads (<see cref="Machines.Sim.Navigation.NavGrid.SearchAhead"/>, which
/// the game switches on) only spare the tick the work: a world that searches ahead plays exactly as one that does not.
/// </summary>
public class SearchAheadTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    /// <summary>Steps both worlds alike, comparing their checksums every second of the world.</summary>
    private static void PlayAlike(GameWorld plain, GameWorld ahead, int ticks)
    {
        ahead.Nav.Ahead = true;
        Assert.Equal(plain.Checksum(), ahead.Checksum());
        for (var i = 1; i <= ticks; i++)
        {
            plain.Step();
            ahead.Step();
            if (i % GameWorld.TicksPerSecond == 0)
                Assert.True(plain.Checksum() == ahead.Checksum(), $"the worlds part at tick {plain.Tick}");
        }
        Assert.Equal(plain.Checksum(), ahead.Checksum());
        Assert.Equal(plain.Nav.Searches, ahead.Nav.Searches);
    }

    [Fact]
    public void A_battle_of_ten_bots_a_side_plays_alike_with_its_searches_made_ahead()
    {
        GameWorld New()
        {
            var entry = BattleCatalogue.Map("m_desert")!;
            var options = new BattleOptions { Tier = 3, TeamSize = 10, TeamA = entry.TeamA, TeamB = entry.TeamB, Lives = BattleBalance.ProposedLives(10) };
            var rows = BattleSeats.Of(options).Select(seat => new PlayerSeat(seat.Player, seat.Race, PlayerKind.Bot, $"Seat {seat.Player.Value}")).ToList();
            return MatchSetup.Create(Battles.Data, entry.Scenario, entry.Planet, new PlayerTable(rows), 7, new MatchOptions { Battle = options, FogOfWar = false });
        }
        var (plain, ahead) = (New(), New());
        PlayAlike(plain, ahead, 90 * GameWorld.TicksPerSecond);
        // The bots' heroes were sent off, and their searches were taken from those made ahead.
        Assert.True(ahead.Nav.TakenAhead > 0, "no search was made ahead");
    }

    [Fact]
    public void A_skirmish_whose_buildings_go_up_plays_alike_with_its_searches_made_ahead()
    {
        // The AIs raise buildings, which change the grid and stop the searches made ahead before it does.
        GameWorld New() => MatchSetup.Create(DataLoader.Value, "m_desert", "m_desert",
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Ai, [Race.Blue] = Controller.Ai }, seed: 11);
        PlayAlike(New(), New(), 6000);
    }
}
