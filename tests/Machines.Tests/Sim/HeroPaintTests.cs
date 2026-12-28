using Machines.Game;
using Machines.Import.Model;
using Machines.Net;
using Machines.Sim;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>The colours a player gives a hero of Wired or a battle: what counts as one, and that they go wherever the hero goes.</summary>
public class HeroPaintTests
{
    private static readonly HeroPaint Violet = new("#4a2f7a", null, "#B89A6C", "#3cff4a", 3);

    [Fact]
    public void Only_colours_are_kept()
    {
        Assert.Equal(Violet, HeroPaint.Kept(Violet));
        Assert.Null(HeroPaint.Kept(null));
        Assert.Null(HeroPaint.Kept(new HeroPaint()));
        foreach (var bad in new[] { "", "red", "#12345", "#1234567", "#12345g", "1234567" })
            Assert.Null(HeroPaint.Kept(new HeroPaint(Second: bad)));
        // A pattern alone is a paint, one that does not exist is none.
        Assert.NotNull(HeroPaint.Kept(new HeroPaint(Camo: 1)));
        Assert.Null(HeroPaint.Kept(new HeroPaint(Camo: 99)));
        Assert.Null(HeroPaint.Kept(new HeroPaint(Camo: -1)));
    }

    [Fact]
    public void A_painted_hero_goes_into_the_battle_and_one_with_nonsense_does_not()
    {
        var hero = BattleBots.Bot("m_desert", 3, Race.Red, 0) with { Name = "Anna", Bot = false, Paint = Violet };
        Assert.Null(BattleBots.WhyNot(hero, 3));
        Assert.NotNull(BattleBots.WhyNot(hero with { Paint = new HeroPaint("nonsense") }, 3));
        // Clamped to a lower bracket, it keeps its colours.
        Assert.Equal(Violet, BattleBots.Resolved(hero, 1, 0, "m_desert").Paint);

        var map = BattleCatalogue.Map("m_desert")!;
        foreach (var size in new[] { 0, 5 })
        {
            var options = BattleBots.Compose(new BattleOptions { Tier = 3, TeamA = map.TeamA, TeamB = map.TeamB, TeamSize = size },
                [hero with { Race = map.TeamA[0] }], map.Scenario);
            Assert.Equal(Violet, Assert.Single(options.Heroes, h => !h.Bot).Paint);
            Assert.All(options.Heroes.Where(h => h.Bot), h => Assert.Null(h.Paint));
        }
    }

    [Fact]
    public void The_colours_come_through_the_wire()
    {
        var hero = BattleBots.Bot("m_desert", 3, Race.Red, 0) with { Name = "Anna", Bot = false, Paint = Violet };
        var set = (SetPlayer)NetJson.Decode(NetJson.Encode(new SetPlayer(Race.Green, Ready: true, Terrain: 7, Hero: hero)));
        Assert.Equal(Violet, set.Hero!.Paint);
        var info = new MatchInfo("m_desert", "m_desert", new MatchOptions { Wired = new WiredOptions { Paint = Violet } }, 5, 2, []);
        var start = System.Text.Json.JsonSerializer.Deserialize<MatchInfo>(System.Text.Json.JsonSerializer.Serialize(info, NetJson.Options), NetJson.Options)!;
        Assert.Equal(Violet, start.Options.Wired!.Paint);
    }

    [Fact]
    public void The_files_keep_them_and_mend_what_is_no_colour()
    {
        foreach (var (paint, kept) in new[] { (Violet, Violet), (new HeroPaint("nonsense"), null) })
        {
            var path = Path.Combine(Path.GetTempPath(), $"paint-{Guid.NewGuid():N}.json");
            try
            {
                new WiredProfile { LastHero = new WiredHeroSheet { Name = "Kai", Paint = paint } }.Save(path);
                Assert.Equal(kept, WiredProfile.Load(path).LastHero!.Paint);
            }
            finally
            {
                File.Delete(path);
            }
        }
    }

    [Fact]
    public void The_hangar_and_the_pod_start_with_them_and_pass_them_on()
    {
        var data = GameData.Load(RepoPaths.OriginalDataFolder());
        var draft = new HeroDraft(data, new WiredProfile { LastHero = new WiredHeroSheet { Name = "Kai", Paint = Violet } });
        Assert.Equal(Violet, draft.Paint);
        Assert.Equal(Violet, draft.Sheet.Paint);
        Assert.Equal(Violet, draft.Options.Paint);
    }
}
