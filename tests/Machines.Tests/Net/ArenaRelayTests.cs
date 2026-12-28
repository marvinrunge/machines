using Machines.Import.Model;
using Machines.Net;
using Machines.Sim.Ai;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Net;

/// <summary>
/// The arena through the real relay, over TCP and WebSockets: up to six people in a room, bots in the seats left over, a
/// leaver whose hero a bot drives until they come back, someone joining late in a bot's seat; every checksum agrees and the
/// recording plays back to the same sums. They run by themselves, as the beat's tests do: beside the long simulations of the
/// other classes, which hold every worker of the test runner, what a client had waited for was there, but its waiting went on
/// only after the 15 seconds <see cref="RelayClient"/> gives it, and the next read was refused as timed out.
/// </summary>
[Collection(nameof(BeatRelayTests))]
public class ArenaRelayTests
{
    private static MatchOptions Options(ArenaBots bots = ArenaBots.Normal) =>
        new() { Battle = new BattleOptions { Arena = new ArenaOptions { Bots = bots } }, FogOfWar = false };

    private static CreateRoom Room(string name, string scenario = "arena", MatchOptions? options = null) =>
        new(name, scenario, scenario, [Race.Red, Race.Blue], options ?? Options(), FillWithAi: true);

    private static BattleHero Hero(string name, string chassis) => new(Race.Red, name, chassis, []);

    [Fact]
    public async Task People_and_bots_play_an_arena_leave_come_back_and_join_late_and_agree_on_every_checksum()
    {
        await using var relay = await RelayClients.Start();
        string[] machines = ["knight3", "reaper3", "ballista3"];
        List<RelayClient> clients = [await relay.Connect("Anna", web: false), await relay.Connect("Ben", web: true), await relay.Connect("Cleo", web: false)];
        var room = await RelayClients.Open(clients[0], Room("Arena"), clients[1], clients[2]);

        // Six seats, three a team whatever size the room asked for, a side's first before either's second.
        Assert.Equal([Race.Red, Race.Red, Race.Red, Race.Blue, Race.Blue, Race.Blue], room.Seats.Select(s => s.Race));
        Assert.Equal([0, 2, -1, 1, -1, -1], room.Seats.Select(s => clients.FindIndex(c => c.Id == s.ClientId)));
        Assert.Equal(3, room.Options.Battle!.TeamSize);

        var match = await RelayClients.Begin(clients[0], clients, c => Hero(c.Name, machines[clients.IndexOf(c)]));
        Assert.Equal(6, match.Options.Battle!.Heroes.Count);
        Assert.Equal(3, match.Players.Count(p => p.Ai));
        foreach (var client in clients)
        {
            Assert.NotNull(client.World.Arena);
            Assert.Equal(3, client.World.HeroBots.Count);
            Assert.Equal(machines[clients.IndexOf(client)], client.World.Arena!.Heroes[client.Me].Machine.Chassis);
            client.Script = new ArenaScript(client.Me);
        }
        await RelayClients.PlayTo(900, clients);
        Assert.True(clients[0].World.Arena!.Wave >= 1);

        // Ben quits and a bot drives his hero, with its level and its purse.
        var ben = clients[1].Me;
        await clients[1].Leave();
        await RelayClients.PlayTo(1300, clients);
        foreach (var client in clients.Where(c => !c.Gone))
            Assert.Contains(ben, client.World.HeroBots.Keys);

        // He comes back over TCP, by name, to the same hero.
        var back = await relay.Rejoin("Ben", web: false, room.Id);
        Assert.Equal(ben, back.Me);
        back.Script = new ArenaScript(back.Me);
        clients.Add(back);

        // Dan joins the running arena in a bot's seat.
        var dan = await relay.LateJoin("Dan", web: true, room.Id);
        dan.Script = new ArenaScript(dan.Me);
        clients.Add(dan);
        await RelayClients.PlayTo(2600, clients);
        foreach (var client in clients.Where(c => !c.Gone))
        {
            Assert.DoesNotContain(ben, client.World.HeroBots.Keys);
            Assert.DoesNotContain(dan.Me, client.World.HeroBots.Keys);
            Assert.Equal(2, client.World.HeroBots.Count);
        }
        Assert.Contains(clients[0].World.Arena!.Heroes.Values, h => h.Level > 1);

        Assert.True(RelayClients.AssertAgree(clients) >= 2600 / 20);
        foreach (var client in new[] { clients[0], back, dan })
        {
            var played = RelayClients.AssertPlaysBack(client);
            Assert.Equal(client.World.Arena!.Heroes.Values.Select(h => (h.Level, h.Xp)), played.Arena!.Heroes.Values.Select(h => (h.Level, h.Xp)));
        }
    }

    [Fact]
    public async Task Six_people_fill_an_arena_and_agree()
    {
        await using var relay = await RelayClients.Start();
        var clients = new List<RelayClient>();
        foreach (var name in new[] { "Anna", "Ben", "Cleo", "Dan", "Eve", "Finn" })
            clients.Add(await relay.Connect(name, web: clients.Count % 2 == 1));
        await RelayClients.Open(clients[0], Room("Full", "fortmult", Options(ArenaBots.Hard)), [.. clients.Skip(1)]);
        var match = await RelayClients.Begin(clients[0], clients, c => Hero(c.Name, ArenaCatalogue.Machines[clients.IndexOf(c)].Chassis));
        Assert.DoesNotContain(match.Players, p => p.Ai);
        Assert.Equal(6, clients.Select(c => c.Me).Distinct().Count());
        foreach (var client in clients)
        {
            Assert.Empty(client.World.HeroBots);
            client.Script = new ArenaScript(client.Me);
        }
        await RelayClients.PlayTo(1600, clients);
        Assert.True(RelayClients.AssertAgree(clients) >= 1600 / 20);
        RelayClients.AssertPlaysBack(clients[5]);
    }

    [Fact]
    public async Task A_room_that_is_no_arena_the_relay_knows_is_turned_down_and_a_strange_machine_too()
    {
        await using var relay = await RelayClients.Start();
        var anna = await relay.Connect("Anna", web: false);
        anna.Connection.Send(Room("Wrong", "m_desert"));
        Assert.Contains("own maps", await Refusal(anna));
        anna.Connection.Send(Room("Right", options: new MatchOptions { Battle = new BattleOptions { Arena = new ArenaOptions(), TeamSize = 15, Tier = 8, TimeLimit = 1 } }));
        var state = await anna.Next<RoomState>();
        Assert.Equal((3, 1, ArenaBalance.TimeLimit), (state.Options.Battle!.TeamSize, state.Options.Battle.Tier, state.Options.Battle.TimeLimit));
        anna.Connection.Send(new SetPlayer(Race.Red, Ready: true, Hero: Hero("Anna", "colossus3")));
        Assert.Contains("does not drive in the arena", await Refusal(anna));
        anna.Connection.Send(new SetPlayer(Race.Red, Ready: true));
        Assert.Contains("choose a machine", await Refusal(anna));
        // The lobby tells it from a battle.
        var ben = await relay.Connect("Ben", web: false);
        ben.Connection.Send(new ListRooms());
        var listed = (await ben.Next<RoomList>(l => l.Rooms.Count > 0)).Rooms.Single();
        Assert.Equal((RoomSummary.Arena, 6), (listed.Mode, listed.MaxPlayers));
    }

    /// <returns>Why the relay turned the client's last request down: waiting for anything else throws with it.</returns>
    private static async Task<string> Refusal(RelayClient client) =>
        (await Assert.ThrowsAsync<InvalidOperationException>(() => client.Next<MatchStarted>())).Message;

    /// <summary>A person of the arena who plays as a bot does, by orders sent over the wire: lanes, points, the shop and the way home.</summary>
    private sealed class ArenaScript(PlayerId me) : RelayScript(me, 1)
    {
        private readonly List<Command> _orders = [];
        private GameWorld? _world;
        private BattleBot? _bot;

        public override IReadOnlyList<Command> Next(GameWorld world)
        {
            if (_world != world)
                (_world, _bot) = (world, new BattleBot(world, Player, _orders.Add));
            _orders.Clear();
            if (world.Tick % BattleBot.ThinkEvery == 3)
                _bot!.Think();
            return [.. _orders.Select(o => o with { Issuer = null })];
        }
    }
}
