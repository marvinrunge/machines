using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>The Virus Accelerator (GameWorld.Virus): it infects, drains armour first, spreads within its limits and is healed.</summary>
public class VirusTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld NewMatch(bool third = false)
    {
        var sides = new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Player };
        if (third)
            sides[Race.Green] = Controller.Player;
        return MatchSetup.Create(DataLoader.Value, "m_desert", "m_desert", sides, seed: 7);
    }

    private static readonly Vector2 Field = new(800, 800);

    private static void Run(GameWorld world, float seconds, Func<bool>? until = null)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            if (until?.Invoke() == true)
                return;
        }
    }

    /// <summary>A Demon with the virus alone, so that nothing but the virus hurts anyone.</summary>
    private static Machine Carrier(GameWorld world, Vector2 at)
    {
        var demon = world.AddMachine(Race.Red, at, "ADMINISTRATOR", "COMMANDER", 5, "L_PULSE_CANNON_R_VIRUS");
        demon.Weapons.RemoveAll(w => w.Spec.TypeName != VirusRules.Weapon);
        return demon;
    }

    /// <summary>A machine that does not fight back.</summary>
    private static Machine Victim(GameWorld world, Vector2 at, Race race = Race.Blue, string subType = "KNIGHT", int level = 4) =>
        world.AddMachine(race, at, "AGGRESSOR", subType, level, null);

    /// <summary>Has the carrier fire until the machine has caught the virus, and takes the carrier off the field, which ends nothing.</summary>
    private static void Catch(GameWorld world, Machine victim, Vector2? from = null)
    {
        var demon = Carrier(world, from ?? victim.Position - new Vector2(30, 0));
        world.Issue(new AttackCommand(Race.Red, [demon.Id], victim.Id));
        Run(world, 20, () => world.IsInfected(victim));
        Assert.True(world.IsInfected(victim));
        demon.HitPoints = 0;
    }

    [Fact]
    public void The_demon_warlord_carries_the_virus_and_its_bolt_flies()
    {
        var world = NewMatch();
        var demon = world.AddMachine(Race.Red, Field, "ADMINISTRATOR", "COMMANDER", 5, "L_PULSE_CANNON_R_VIRUS");

        var virus = Assert.Single(demon.Weapons, w => w.Spec.TypeName == VirusRules.Weapon);
        Assert.Equal(VirusRules.Range, virus.Spec.Range);
        Assert.True(GameWorld.Flies(virus));
    }

    [Fact]
    public void Draining_takes_all_the_armour_before_any_hit_points()
    {
        Assert.Equal(new Durability(80, 63), ArmourModel.Drain(new Durability(80, 70), 7));
        Assert.Equal(new Durability(75, 0), ArmourModel.Drain(new Durability(80, 2), 7));
    }

    [Fact]
    public void An_infection_takes_four_fifths_of_a_machine_in_ten_seconds_and_then_leaves_it_immune()
    {
        var world = NewMatch();
        var knight = Victim(world, Field);
        Catch(world, knight);
        (knight.HitPoints, knight.Armour) = (knight.MaxHitPoints, knight.MaxArmour);

        Run(world, VirusRules.Lasts + 1, () => !world.IsInfected(knight));

        // 70 armour and 80 hit points: 120 gone, and no armour grown back meanwhile.
        Assert.False(world.IsInfected(knight));
        Assert.Equal((30, 0), (knight.HitPoints, knight.Armour));
        Assert.True(world.IsImmune(knight));
        Assert.False(world.CanInfect(Race.Red, knight));

        Run(world, VirusRules.Immune);
        Assert.True(world.CanInfect(Race.Red, knight));
        Assert.True(knight.Armour > 0, "its armour grows again");
        Assert.Equal(Race.Blue, knight.Race);
    }

    [Fact]
    public void It_jumps_to_the_nearest_enemy_only_and_never_to_the_shooters_own_side()
    {
        var world = NewMatch();
        var host = Victim(world, Field);
        var far = Victim(world, Field + new Vector2(0, 40));
        var near = Victim(world, Field + new Vector2(0, 11));
        var own = Victim(world, Field + new Vector2(0, -8), Race.Red);
        Catch(world, host);

        Run(world, VirusRules.JumpEvery - 0.5f);
        Assert.False(world.IsInfected(near));
        Run(world, 1);

        Assert.True(world.IsInfected(near));
        Assert.False(world.IsInfected(own));
        Assert.False(world.IsInfected(far));
    }

    [Fact]
    public void It_spares_the_shooters_allies()
    {
        var world = NewMatch(third: true);
        world.Races[Race.Red].Allies.Add(Race.Green);
        var host = Victim(world, Field);
        var ally = Victim(world, Field + new Vector2(0, 9), Race.Green);
        Catch(world, host);

        Run(world, VirusRules.Lasts);
        Assert.False(world.IsInfected(ally));
        Assert.Equal(ally.MaxHitPoints, ally.HitPoints);
    }

    [Fact]
    public void A_destroyed_host_passes_it_on_at_once()
    {
        var world = NewMatch();
        var host = Victim(world, Field);
        var next = Victim(world, Field + new Vector2(0, 11));
        Catch(world, host);
        Assert.False(world.IsInfected(next));

        host.HitPoints = 0;
        Run(world, 0.1f);

        Assert.Null(world.Find(host.Id));
        Assert.True(world.IsInfected(next));
    }

    [Fact]
    public void One_shot_reaches_five_machines_and_no_more()
    {
        var world = NewMatch();
        var crowd = Enumerable.Range(0, 9).Select(i => Victim(world, Field + new Vector2(i % 3 * 11, i / 3 * 11))).ToList();
        var caught = new HashSet<int>();
        Catch(world, crowd[0]);

        Run(world, 40, () =>
        {
            caught.UnionWith(world.Infections.Keys);
            return world.Infections.Count == 0;
        });

        Assert.Equal(VirusRules.MostPerShot, caught.Count);
    }

    [Fact]
    public void Its_next_bolt_goes_for_one_that_can_still_catch_it()
    {
        var world = NewMatch();
        var target = Victim(world, Field);
        // Beside the target, out of the jump's reach, within the gun's arc.
        var other = Victim(world, Field + new Vector2(-14, 8));
        var demon = Carrier(world, Field - new Vector2(80, 0));
        world.Issue(new AttackCommand(Race.Red, [demon.Id], target.Id));

        var stands = other.Position;
        Run(world, 9, () =>
        {
            // It would drive off to fight.
            (other.Order, other.Position) = (Order.Idle, stands);
            other.Path.Clear();
            return world.IsInfected(target) && world.IsInfected(other);
        });

        Assert.True(world.IsInfected(target));
        Assert.True(world.IsInfected(other));
        Assert.All(world.Infections.Values, i => Assert.Equal(1, i.Outbreak.Reached));
    }

    [Fact]
    public void One_carrier_keeps_no_more_than_five_infected_however_long_it_fires()
    {
        var world = NewMatch();
        for (var i = 0; i < 16; i++)
            Victim(world, Field + new Vector2(i % 4 * 11, i / 4 * 11));
        Carrier(world, Field - new Vector2(30, 0));
        var most = 0;

        Run(world, 40, () =>
        {
            most = Math.Max(most, world.Infections.Count);
            return false;
        });

        Assert.Equal(VirusRules.MostPerCarrier, most);
    }

    [Fact]
    public void A_healer_ends_it_even_where_only_armour_is_gone()
    {
        var world = NewMatch();
        var knight = Victim(world, Field);
        Catch(world, knight);
        knight.HitPoints = knight.MaxHitPoints;
        world.AddMachine(Race.Blue, Field + new Vector2(0, 20), "ADMINISTRATOR", "OVERSEER", 2, "L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED").Weapons
            .RemoveAll(w => !w.IsHealer);

        Run(world, 4, () => !world.IsInfected(knight));

        Assert.False(world.IsInfected(knight));
        Assert.True(world.IsImmune(knight));
    }

    [Fact]
    public void What_it_kills_is_the_shooters_kill()
    {
        var world = NewMatch();
        var grunt = Victim(world, Field);
        Catch(world, grunt);
        (grunt.HitPoints, grunt.Armour, grunt.LastHitBy) = (3, 0, null);

        Run(world, 2);

        Assert.Null(world.Find(grunt.Id));
        Assert.Equal(1, world.Races[Race.Red].Score.MachinesDestroyed.GetValueOrDefault(Race.Blue));
    }

    [Fact]
    public void Buildings_catch_nothing()
    {
        var world = NewMatch();
        var pod = world.Constructions.First(c => c.Race == Race.Blue && c.IsType("POD"));
        // Only the buildings are left to fire at.
        foreach (var machine in world.Machines.Where(m => m.Race == Race.Blue))
            machine.HitPoints = 0;
        var demon = Carrier(world, pod.Position + new Vector2(0, 45));
        world.Issue(new AttackCommand(Race.Red, [demon.Id], pod.Id));

        Run(world, 15);

        Assert.True(pod.HitPoints < pod.MaxHitPoints, "the bolts did hit it");
        Assert.Empty(world.Infections);
    }

    [Fact]
    public void Indoors_it_takes_nothing_and_runs_out()
    {
        var world = NewMatch();
        var knight = Victim(world, Field);
        Catch(world, knight);
        var pod = world.Constructions.First(c => c.Race == Race.Blue && c.IsType("POD"));
        (knight.Inside, knight.HitPoints) = (pod.Id, 50);
        knight.Armour = 0;

        Run(world, VirusRules.Lasts + 1);

        Assert.Equal(50, knight.HitPoints);
        Assert.False(world.IsInfected(knight));
    }

    [Fact]
    public void Two_worlds_go_through_the_same_outbreak_alike_and_the_checksum_sees_an_infection()
    {
        GameWorld Outbreak()
        {
            var world = NewMatch();
            for (var i = 0; i < 9; i++)
                Victim(world, Field + new Vector2(i % 3 * 11, i / 3 * 11));
            Carrier(world, Field - new Vector2(30, 0));
            return world;
        }
        var (one, other) = (Outbreak(), Outbreak());
        var seen = false;
        for (var i = 0; i < 30 * GameWorld.TicksPerSecond; i++)
        {
            one.Step();
            other.Step();
            seen |= one.Infections.Count > 1;
            Assert.Equal(one.Checksum(), other.Checksum());
        }
        Assert.True(seen);
    }
}
