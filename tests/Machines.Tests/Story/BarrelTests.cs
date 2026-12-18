using System.Numerics;
using System.Text.Json;
using Machines.Import.Model;
using Machines.Net;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;
using Xunit;
using Xunit.Abstractions;

namespace Machines.Tests.Story;

/// <summary>
/// The armoury's explosive barrels (play test 2026-12-12, P-14): Old Iron's armour lets a tenth of the trio's hits through,
/// a barrel going off beside him takes three tenths of his hit points, his charge sets one off, a Grunt fetches one from the
/// store on the Locator's order, one hit in its arms goes off, and the fight is won with them.
/// </summary>
public sealed class BarrelTests(ITestOutputHelper output)
{
    /// <summary>Checkpoint 10 played on until the boss is in, nobody shooting it.</summary>
    private static ArmouryPlay BossIn()
    {
        var play = new ArmouryPlay(10) { Fire = 0, Barrels = false };
        Assert.True(play.Until(() => play.Waves.Boss != 0, 60), "the boss never came");
        return play;
    }

    private static Artefact Barrel(GameWorld world, string prop)
    {
        var id = world.Deck!.Props.First(p => p.Name == prop).Id;
        return world.StandingBarrels().First(b => b.Tag == id);
    }

    /// <summary>The boss kept where it is put, whole, no charge due, and the Locator kept whole under its guns.</summary>
    private static void Park(ArmouryPlay play, Machine boss, Vector2 at)
    {
        play.Hero(0).HitPoints = play.Hero(0).MaxHitPoints;
        boss.Position = at;
        boss.HitPoints = boss.MaxHitPoints;
        boss.Alert.NoChecksBefore = play.World.Time + 5;
        play.Waves.NextCharge = play.World.Time + 30;
    }

    [Fact]
    public void The_deck_has_two_barrels_in_the_armoury_and_four_in_the_store_on_the_freight_ramp()
    {
        var play = new ArmouryPlay(10) { Fire = 0, Barrels = false };
        var world = play.World;
        var deck = world.Deck!;
        var (armoury, ramp) = (deck.Zone("R13")!, deck.Zone("R13n")!);
        var barrels = world.StandingBarrels();
        Assert.Equal(6, barrels.Count);
        Assert.Equal(4, world.StoreBarrels().Count);
        Assert.All(world.StoreBarrels(), b => Assert.True(ramp.Contains(b.Position), $"store barrel at {b.Position} is not on the freight ramp"));
        Assert.All(barrels.Except(world.StoreBarrels()), b => Assert.True(armoury.Contains(b.Position), $"barrel at {b.Position} is not in the armoury"));
        // No two so near that one sets the other off.
        foreach (var a in barrels)
            foreach (var b in barrels.Where(b => b.Id > a.Id))
                Assert.True(Vector2.Distance(a.Position, b.Position) > StoryBarrels.ChainRadius, $"{a.Position} and {b.Position} would go off together");
    }

    [Fact]
    public void Bolters_alone_barely_scratch_him()
    {
        var play = BossIn();
        var world = play.World;
        var boss = world.Find<Machine>(play.Waves.Boss)!;
        var locator = play.Hero(0);
        Assert.Equal(StoryChargePhase.Cruise, play.Waves.Phase);
        var (before, armour) = (boss.HitPoints, boss.Armour);
        // A hundred Bolter hits of 4: a tenth of the 400 gets through, the other hits take nothing, his armour stays.
        for (var i = 0; i < 100; i++)
            world.Damage(boss, 4, Race.Red, locator, "BOLTER");
        var lost = before - boss.HitPoints;
        output.WriteLine($"100 hits of 4: {lost} of {before} hit points, {play.Run.Barrels.Shrugged} held off, armour {armour} -> {boss.Armour}");
        // (What the story makes of the Locator's hits on a wave unit comes first: 4 is about 2.5 here.)
        Assert.InRange(lost, 15, 50);
        Assert.Equal(100 - lost, play.Run.Barrels.Shrugged);
        Assert.Equal(armour, boss.Armour);
        // Stunned from a crash, his radiator open, the same hits bite as they did before.
        boss.HitPoints = boss.MaxHitPoints;
        (play.Waves.Phase, play.Waves.PhaseSince, play.Waves.StunArmour) = (StoryChargePhase.Stunned, world.Time, boss.Armour);
        boss.Armour = 0;
        for (var i = 0; i < 10; i++)
            world.Damage(boss, 4, Race.Red, locator, "BOLTER");
        var open = boss.MaxHitPoints - boss.HitPoints;
        output.WriteLine($"10 hits of 4 while he is stunned: {open}");
        Assert.InRange(open, lost - 8, lost + 8);
    }

    [Fact]
    public void A_minute_of_steady_fire_takes_less_than_a_third_of_him()
    {
        // The modelled player of the wave tests (8 hit points a second, which felled him in about 20 s before), no barrels,
        // and he neither charges nor crashes: what the Bolters alone do to his armour.
        var play = new ArmouryPlay(10) { Barrels = false };
        Assert.True(play.Until(() => play.Waves.Boss != 0, 60), "the boss never came");
        var boss = play.World.Find<Machine>(play.Waves.Boss)!;
        var at = boss.Position;
        play.Until(() => boss.IsDead, 60, each: () =>
        {
            boss.Position = at;
            play.Waves.NextCharge = play.World.Time + 30;
        });
        output.WriteLine($"after 60 s: {boss.HitPoints} of {boss.MaxHitPoints} hit points, crashes {play.Waves.Crashes}, held off {play.Run.Barrels.Shrugged}, barrels {play.Run.Barrels.Blasts}");
        Assert.Equal(0, play.Run.Barrels.Blasts);
        Assert.True(boss.HitPoints > boss.MaxHitPoints * 2 / 3, $"{boss.HitPoints} of {boss.MaxHitPoints} left");
    }

    [Fact]
    public void A_barrel_is_safe_until_he_is_in_the_room()
    {
        var play = new ArmouryPlay(10) { Fire = 0, Barrels = false };
        var world = play.World;
        Assert.Equal(0, play.Waves.Boss);
        var barrel = Barrel(world, "fass_1");
        world.Damage(barrel, 500, Race.Red, play.Hero(0), "BOLTER");
        play.Step();
        Assert.False(barrel.IsDead);
        Assert.Equal(barrel.MaxHitPoints, barrel.HitPoints);
        Assert.Equal(0, play.Run.Barrels.Blasts);
        // And nobody fetches one.
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Distract, barrel.Position, Target: StoryBarrels.OrderTarget));
        play.Step();
        Assert.Equal("nothing to carry a barrel for", world.Rejected.FirstOrDefault()?.Reason);
    }

    [Fact]
    public void A_barrel_going_off_beside_him_costs_him_three_tenths_whatever_his_armour()
    {
        var play = BossIn();
        var world = play.World;
        var boss = world.Find<Machine>(play.Waves.Boss)!;
        var (locator, ike, bob) = (play.Hero(0), play.Hero(1), play.Hero(2));
        var barrel = Barrel(world, "fass_1");
        Park(play, boss, barrel.Position + new Vector2(6, 0));
        // The Locator 5 m off (in the blast), the Grunts well out of it.
        locator.Position = barrel.Position + new Vector2(-5, 0);
        ike.Position = barrel.Position + new Vector2(-14, -6);
        bob.Position = barrel.Position + new Vector2(-14, 6);
        var (hp, armour, mine, ikes) = (boss.HitPoints, boss.Armour, locator.HitPoints, ike.HitPoints);
        // Three Bolter hits of 4 empty its 10 hit points.
        var hits = 0;
        while (!barrel.IsDead && hits < 10)
        {
            world.Damage(barrel, 4, Race.Red, locator, "BOLTER");
            hits++;
        }
        Assert.Equal(3, hits);
        Park(play, boss, boss.Position);
        play.Step();
        Assert.Equal(1, play.Run.Barrels.Blasts);
        Assert.Equal(5, world.StandingBarrels().Count);
        Assert.Equal((int)MathF.Ceiling(StoryBarrels.BossShare * boss.MaxHitPoints), hp - boss.HitPoints);
        Assert.Equal(armour, boss.Armour);
        Assert.Equal((int)MathF.Ceiling(StoryBarrels.TrioShare(StoryDifficulty.Normal) * locator.MaxHitPoints), mine - locator.HitPoints);
        Assert.Equal(ikes, ike.HitPoints);
        Assert.Contains(world.Events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "barrel blast");
    }

    [Fact]
    public void Four_barrels_bring_him_down_and_the_trio_is_hurt_less_on_easy()
    {
        Assert.True(StoryBarrels.TrioShare(StoryDifficulty.Easy) < StoryBarrels.TrioShare(StoryDifficulty.Normal));
        Assert.True(StoryBarrels.TrioShare(StoryDifficulty.Normal) < StoryBarrels.TrioShare(StoryDifficulty.Hard));
        var play = BossIn();
        var world = play.World;
        var boss = world.Find<Machine>(play.Waves.Boss)!;
        foreach (var hero in play.Run.Seats.Select(s => world.HeroOf(s)!))
            hero.Position = new Vector2(470, 256);
        var blasts = 0;
        foreach (var barrel in world.StandingBarrels())
        {
            if (boss.IsDead)
                break;
            boss.Position = barrel.Position + new Vector2(5, 0);
            boss.Alert.NoChecksBefore = world.Time + 5;
            play.Waves.NextCharge = world.Time + 30;
            world.Damage(barrel, 100, Race.Red, play.Hero(0), "BOLTER");
            play.Step();
            blasts++;
        }
        Assert.True(boss.IsDead, $"{boss.HitPoints} of {boss.MaxHitPoints} left after {blasts} barrels");
        Assert.Equal(4, blasts);
    }

    [Fact]
    public void His_charge_sets_off_the_barrel_a_hero_stands_behind_and_stuns_him()
    {
        var play = BossIn();
        var world = play.World;
        var boss = world.Find<Machine>(play.Waves.Boss)!;
        var locator = play.Hero(0);
        var barrel = Barrel(world, "fass_1");
        // A lane through the barrel: the boss 16 m before it on ground it can run, the Locator behind it, as far as there is
        // floor between the barrel and the wall.
        var (bossMoves, mine) = (GameWorld.MobilityOf(boss), GameWorld.MobilityOf(locator));
        Vector2? from = null, stand = null;
        foreach (var back in (ReadOnlySpan<float>)[9, 7, 5])
        {
            for (var k = 0; k < 32 && from is null; k++)
            {
                var way = new Vector2(MathF.Cos(k * MathF.PI / 16), MathF.Sin(k * MathF.PI / 16));
                var (a, b) = (barrel.Position - way * 16, barrel.Position + way * back);
                if (world.Nav.IsFree(a, bossMoves) && world.Nav.IsFree(b, mine) && world.Nav.LineOfSight(a, barrel.Position - way * 5, bossMoves))
                    (from, stand) = (a, b);
            }
        }
        Assert.True(from is not null, "no lane through the barrel");
        output.WriteLine($"barrel {barrel.Position}: the boss from {from}, the Locator at {stand}");
        foreach (var seat in play.Run.Seats.Skip(1))
            world.HeroOf(seat)!.Position = new Vector2(474, 258);
        play.Waves.NextCharge = world.Time;
        Assert.True(play.Until(() => play.Waves.Phase == StoryChargePhase.Telegraph, 30, play: false, each: () =>
        {
            if (play.Waves.Phase != StoryChargePhase.Cruise)
                return;
            (boss.Position, locator.Position) = (from!.Value, stand!.Value);
            boss.Alert.NoChecksBefore = world.Time + 5;
        }), "he did not rev at the Locator behind the barrel");
        var hp = boss.HitPoints;
        Assert.True(play.Until(() => play.Run.Barrels.Blasts > 0, 10, play: false), "the charge set no barrel off");
        Assert.True(barrel.IsDead);
        Assert.Equal(StoryChargePhase.Stunned, play.Waves.Phase);
        Assert.Equal(1, play.Waves.Crashes);
        Assert.True(hp - boss.HitPoints >= (int)MathF.Ceiling(StoryBarrels.BossShare * boss.MaxHitPoints), $"he lost {hp - boss.HitPoints} of {boss.MaxHitPoints}");
        // He never reached the Locator behind it.
        Assert.Equal(0, play.Waves.ChargeHits);
    }

    [Fact]
    public void A_Grunt_fetches_a_barrel_from_the_store_on_order_sets_it_down_and_backs_off()
    {
        var play = BossIn();
        var world = play.World;
        var run = play.Run;
        var boss = world.Find<Machine>(play.Waves.Boss)!;
        var parked = new Vector2(474, 230);
        var point = new Vector2(450, 246);
        Assert.True(world.Nav.IsFree(point, GameWorld.MobilityOf(play.Hero(1))));
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Distract, point, Target: StoryBarrels.OrderTarget));
        Park(play, boss, parked);
        play.Step();
        Assert.Empty(world.Rejected);
        // One Grunt goes, the other keeps its order; it answers.
        var carrier = Assert.Single(run.Crew.Grunts.Values, c => c.Task == CompanionTask.Barrel);
        var grunt = world.HeroOf(carrier.Seat)!;
        Assert.Contains(run.Crew.Barks, bark => bark.Line is "P_IKE_BARREL" or "P_BOB_BARREL");
        var ordered = world.Time;
        Assert.True(play.Until(() => GameWorld.IsBarrel(carrier.Carrying), 60, play: false, each: () => Park(play, boss, parked)), "it never took a barrel up");
        output.WriteLine($"ordered at {ordered:0.0} s from {carrier.Back}, barrel taken at {world.Time:0.0} s, sprint free {run.Flags.Contains(StoryMarks.SprintFree)}, pace {world.StoryPace(grunt):0.00}, top speed {grunt.Stats.Speed:0.0}");
        Assert.Equal(3, world.StoreBarrels().Count);
        Assert.Equal(5, world.StandingBarrels().Count);
        // Carrying, it goes at a carrier's pace.
        Assert.True(world.CarriesBarrel(run, grunt));
        Assert.Equal(run.Drives.Of[grunt.Id].Pace(world.Tick) * StoryBarrels.CarryPace, world.StoryPace(grunt));
        Assert.True(play.Until(() => carrier.Carrying is null, 90, play: false, each: () => Park(play, boss, parked)), "it never set the barrel down");
        var set = Assert.Single(world.StandingBarrels(), b => Vector2.Distance(b.Position, point) <= 7);
        output.WriteLine($"set down at {set.Position}, {Vector2.Distance(set.Position, point):0.0} m from the point, at {world.Time:0.0} s");
        Assert.Equal(6, world.StandingBarrels().Count);
        Assert.True(play.Until(() => carrier.Task == CompanionTask.None, 20, play: false, each: () => Park(play, boss, parked)), "it never ended its job");
        Assert.True(Vector2.Distance(grunt.Position, set.Position) > StoryBarrels.Radius + grunt.Radius - 1,
            $"it stands {Vector2.Distance(grunt.Position, set.Position):0.0} m from its barrel");
        Assert.Equal(0, run.Barrels.Blasts);
    }

    [Fact]
    public void With_no_place_pointed_at_the_barrel_goes_into_his_way_to_the_Locator()
    {
        var play = BossIn();
        var world = play.World;
        var run = play.Run;
        var boss = world.Find<Machine>(play.Waves.Boss)!;
        var parked = new Vector2(472, 238);
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Distract, default, Target: StoryBarrels.OrderTarget));
        Park(play, boss, parked);
        play.Step();
        var carrier = Assert.Single(run.Crew.Grunts.Values, c => c.Task == CompanionTask.Barrel);
        Assert.Equal(StoryBarrels.AtBoss, carrier.Place);
        Assert.True(play.Until(() => GameWorld.IsBarrel(carrier.Carrying), 60, play: false, each: () => Park(play, boss, parked)), "it never took a barrel up");
        Assert.True(play.Until(() => carrier.Carrying is null, 90, play: false, each: () => Park(play, boss, parked)), "it never set the barrel down");
        Assert.Equal(0, run.Barrels.Blasts);
        var locator = play.Hero(0);
        var set = Assert.Single(world.StandingBarrels(), b => !world.StoreBarrels().Contains(b) && b.Tag != world.Deck!.Props.First(p => p.Name == "fass_1").Id
            && b.Tag != world.Deck!.Props.First(p => p.Name == "fass_2").Id);
        var (toBarrel, toLocator) = (set.Position - boss.Position, locator.Position - boss.Position);
        output.WriteLine($"boss {boss.Position} barrel {set.Position} Locator {locator.Position}");
        Assert.InRange(toBarrel.Length(), 6, 18);
        Assert.True(Vector2.Dot(Vector2.Normalize(toBarrel), Vector2.Normalize(toLocator)) > 0.8f, "the barrel is not on his way to the Locator");
    }

    [Fact]
    public void A_carried_barrel_that_is_hit_goes_off()
    {
        var play = BossIn();
        var world = play.World;
        var run = play.Run;
        var boss = world.Find<Machine>(play.Waves.Boss)!;
        var parked = new Vector2(474, 230);
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Distract, new Vector2(450, 246), Target: StoryBarrels.OrderTarget));
        Park(play, boss, parked);
        play.Step();
        var carrier = Assert.Single(run.Crew.Grunts.Values, c => c.Task == CompanionTask.Barrel);
        var grunt = world.HeroOf(carrier.Seat)!;
        Assert.True(play.Until(() => GameWorld.IsBarrel(carrier.Carrying), 60, play: false, each: () => Park(play, boss, parked)), "it never took a barrel up");
        var hp = grunt.HitPoints;
        // One of the ship's rounds on the Grunt: the barrel in its arms goes off, and the Grunt takes the blast.
        world.Damage(grunt, 1, Race.Blue, boss, "BOLTER");
        Assert.Null(carrier.Carrying);
        Park(play, boss, parked);
        play.Step();
        Assert.Equal(1, run.Barrels.Blasts);
        Assert.Equal(5, world.StandingBarrels().Count + (run.Crew.Grunts.Values.Any(c => c.Carrying is not null) ? 1 : 0));
        Assert.True(hp - grunt.HitPoints >= (int)MathF.Ceiling(StoryBarrels.TrioShare(StoryDifficulty.Normal) * grunt.MaxHitPoints),
            $"the Grunt lost {hp - grunt.HitPoints} of {grunt.MaxHitPoints}");
        // Its job is over: it is back at its order.
        Assert.True(play.Until(() => carrier.Task == CompanionTask.None, 5, play: false, each: () => Park(play, boss, parked)));
    }

    [Fact]
    public void A_Grunt_a_person_drives_takes_a_barrel_up_by_driving_into_it_and_the_order_goes_to_the_other()
    {
        PlayerId host = new(0), ike = new(4), bob = new(5);
        var world = MatchSetup.Create(GameData.Load(RepoPaths.OriginalDataFolder()), StoryOptions.Prologue, StoryOptions.Prologue, new PlayerTable([
                new PlayerSeat(host, Race.Red, PlayerKind.Human, "Host"), new PlayerSeat(ike, Race.Red, PlayerKind.Human, "Anna"),
                new PlayerSeat(bob, Race.Red, PlayerKind.Bot, "Bolt"), new PlayerSeat(PlayerId.Of(Race.Blue), Race.Blue, PlayerKind.Ai, "Ship")]),
            3, new MatchOptions { Story = new StoryOptions { Checkpoint = 10 }, FogOfWar = false });
        var run = world.Story!;
        for (var i = 0; i < 60 * GameWorld.TicksPerSecond && run.Waves.Boss == 0; i++)
            world.Step();
        var boss = world.Find<Machine>(run.Waves.Boss)!;
        var (locator, grunt) = (world.HeroOf(host)!, world.HeroOf(ike)!);
        var cues = new List<string>();
        void Drive(float forward, int ticks)
        {
            for (var i = 0; i < ticks; i++)
            {
                boss.Position = new Vector2(474, 230);
                (boss.HitPoints, locator.HitPoints, grunt.HitPoints) = (boss.MaxHitPoints, locator.MaxHitPoints, Math.Max(grunt.HitPoints, grunt.MaxHitPoints / 2));
                run.Waves.NextCharge = world.Time + 30;
                world.Issue(new DriveCommand(Race.Red, grunt.Id, true, forward) { Issuer = ike });
                world.Step();
                cues.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
            }
        }

        // Before the barrel by the room's wall, facing it: driving into it takes it up, and it slows the Grunt.
        var barrel = Barrel(world, "fass_1");
        var home = barrel.Position;
        locator.Position = home + new Vector2(20, -20);
        grunt.Position = home + new Vector2(0, -6);
        grunt.Facing = MathF.PI / 2;
        Drive(1, 40);
        var companion = run.Crew.Of(ike);
        Assert.True(GameWorld.IsBarrel(companion.Carrying), $"the Grunt at {grunt.Position} did not take the barrel at {home} (task {companion.Task})");
        Assert.Equal(CompanionStep.Pushing, companion.Step);
        Assert.Contains("crate pushed", cues);
        Assert.Equal(5, world.StandingBarrels().Count);
        Assert.True(world.CarriesBarrel(run, grunt));
        // Backing up in the open sets it down before the Grunt; no barricade's slot takes a barrel.
        grunt.Position = new Vector2(450, 246);
        grunt.Facing = 0;
        Drive(-1, 2);
        Assert.Null(companion.Carrying);
        Assert.Contains("crate set", cues);
        var set = Assert.Single(world.StandingBarrels(), b => Vector2.Distance(b.Position, new Vector2(450, 246)) < 6);
        // Taken up again and hit: it goes off in the Grunt's arms.
        grunt.Position = set.Position + new Vector2(-4.5f, 0);
        Drive(1, 40);
        Assert.True(GameWorld.IsBarrel(companion.Carrying));
        var hp = grunt.HitPoints = grunt.MaxHitPoints;
        world.Damage(grunt, 1, Race.Blue, boss, "BOLTER");
        Drive(0, 1);
        Assert.Null(companion.Carrying);
        Assert.Equal(1, run.Barrels.Blasts);
        Assert.True(grunt.HitPoints < hp);
        Assert.Contains("barrel blast", cues);
        // The Locator's order goes to the Grunt the computer plays, never to the person's.
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Distract, new Vector2(450, 246), Target: StoryBarrels.OrderTarget) { Issuer = host });
        Drive(0, 1);
        Assert.Equal(CompanionTask.Barrel, run.Crew.Of(bob).Task);
        Assert.Equal(CompanionTask.None, companion.Task);
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Distract, new Vector2(450, 246), ike, StoryBarrels.OrderTarget) { Issuer = host });
        Drive(0, 1);
        Assert.Equal("a person plays that Grunt", world.Rejected.FirstOrDefault()?.Reason);
    }

    [Fact]
    public void The_fight_is_won_with_the_barrels()
    {
        // The wave tests' modelled player, who now also calls for barrels and shoots the one he stands by.
        var play = new ArmouryPlay(10);
        Assert.True(play.Until(() => play.Waves.Boss != 0, 60), "the boss never came");
        var boss = play.World.Find<Machine>(play.Waves.Boss)!;
        var won = play.Until(() => play.BossDown is not null, 240);
        foreach (var line in play.Log)
            output.WriteLine(line);
        output.WriteLine($"barrels gone off {play.Run.Barrels.Blasts}, hits held off {play.Run.Barrels.Shrugged}, standing {play.World.StandingBarrels().Count}, boss {boss.HitPoints}/{boss.MaxHitPoints}");
        Assert.True(won, $"the boss stands after 240 s with {boss.HitPoints} of {boss.MaxHitPoints}");
        Assert.InRange(play.Run.Barrels.Blasts, 2, 6);
        Assert.False(play.Run.Over, $"the run ended: {play.Run.Ending}");
    }

    [Fact]
    public void The_order_goes_over_the_wire_as_one_the_protocol_knows()
    {
        Command sent = new StoryOrderCommand(Race.Red, CompanionOrder.Distract, new Vector2(450, 246), Target: StoryBarrels.OrderTarget);
        var json = JsonSerializer.Serialize(sent, NetJson.Options);
        Assert.Contains("Distract", json, StringComparison.Ordinal);
        Assert.Equal(sent, JsonSerializer.Deserialize<Command>(json, NetJson.Options));
        Assert.Equal(28, NetJson.Protocol);
    }
}
