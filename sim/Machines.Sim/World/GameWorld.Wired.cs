using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Story;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// The survival mode Wired, the remake's own addition: a hero made of parts defends a pod. This part holds the hero, its
/// life and death, what it takes up, its refits and the hangar's commands; the waves are in GameWorld.WiredWaves. Nothing
/// here runs without <see cref="Wired"/>.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>The run, in a Wired match; null in every other.</summary>
    public WiredRun? Wired { get; private set; }

    /// <summary>
    /// Whether the match borrows Wired's heroes without being a run: a battle (<see cref="Battle"/>) or the story
    /// (<see cref="Story"/>). Neither has waves, a shop, a hangar, towers, a squad, a bank or wrecks and crates to take
    /// up; what is a battle's alone (its teams, its tally, its opening, its pods) asks for <see cref="Battle"/> itself.
    /// The gates are listed in the story's gate audit (plan WP-A2).
    /// </summary>
    public bool Borrowed => Battle is not null || Story is not null;

    private int _nextPickupId = 1;

    /// <summary>The crates on the ground, oldest first.</summary>
    public List<WiredPickup> WiredPickups { get; } = [];

    /// <summary>The machine that is the hero, while it stands.</summary>
    public Machine? HeroOf(WiredState state) => state.Hero is { } id && Find<Machine>(id) is { IsDead: false } hero ? hero : null;

    /// <summary>The machine that is a player's hero, while it stands.</summary>
    public Machine? HeroOf(PlayerId player) => Wired?.Heroes.GetValueOrDefault(player) is { } state ? HeroOf(state) : null;

    /// <summary>Race form: the machine that is the race's first player's hero, while it stands.</summary>
    [Obsolete("Race form: name the player.", DiagnosticId = PlayerId.RaceForm)]
    public Machine? HeroOf(Race race) => HeroOf(PlayerId.Of(race));

    /// <summary>The pod the hero defends, while it stands.</summary>
    public Construction? WiredPod(WiredState state) => state.Pod is { } id && Find<Construction>(id) is { IsDead: false } pod ? pod : null;

    /// <summary>The pod a player's hero defends, while it stands.</summary>
    public Construction? WiredPod(PlayerId player) => Wired?.Heroes.GetValueOrDefault(player) is { } state ? WiredPod(state) : null;

    /// <summary>Race form: the pod the race's first player's hero defends, while it stands.</summary>
    [Obsolete("Race form: name the player.", DiagnosticId = PlayerId.RaceForm)]
    public Construction? WiredPod(Race race) => WiredPod(PlayerId.Of(race));

    /// <summary>
    /// The hero whose machine an actor is, found by the actor's owner: a hero is its player's machine. Null for every other
    /// actor and outside a Wired run or a battle.
    /// </summary>
    private WiredState? HeroStateOf(Actor? actor) =>
        actor is Machine && Wired?.Heroes.GetValueOrDefault(actor.Owner) is { } state && state.Hero == actor.Id ? state : null;

    /// <summary>Whether a machine is a hero, in a Wired run: nothing may turn it.</summary>
    private bool IsWiredHero(Machine machine) => Wired is { } run && run.Heroes.Values.Any(s => s.Hero == machine.Id);

    /// <summary>Whether a machine was bought for a squad, in a Wired run, whichever squadron it stands in and whichever side it is on by now.</summary>
    private bool IsWiredEscort(Machine machine) => Wired is { } run && run.Heroes.Values.Any(s => s.EscortIds.Contains(machine.Id));

    /// <summary>What a machine of the waves is worth against its cost: less for one of the first waves' weaker crowd (WiredFoePlan.Worth).</summary>
    private float WiredWorth(Machine machine) => Wired?.Foes.FirstOrDefault(f => f.Machine == machine)?.Plan.Worth ?? 1;

    /// <summary>Whether a machine is a boss of the waves, in a Wired run: it cannot be turned either.</summary>
    private bool IsWiredBoss(Machine machine) => Wired is { } run && run.Foes.Any(f => f.IsBoss && f.Machine == machine);

    /// <summary>
    /// Whether a target has gone indoors, in a Wired run. No round reaches it there and nobody comes in after it, so its
    /// attackers take up what they would do with it gone, or the pod would be a bunker that holds up the wave outside.
    /// </summary>
    private bool Indoors(Actor target) => Wired is not null && target is Machine { Inside: not null };

    /// <summary>
    /// Starts the run: each person playing gets a hero by the options (<see cref="WiredOptions.HeroFor"/>), in player order,
    /// at its race's pod, and a first offer in the shop, and the waves get a race and places to arrive at, tried at
    /// <paramref name="starts"/> first. A race's only hero keeps its money in the race's bank, as it always did; the heroes of
    /// a race of several each have a bank of their own. A run of more than one hero brings a hero that fell in a wave back
    /// at the wave's end.
    /// </summary>
    internal void StartWired(WiredOptions options, IEnumerable<Vector2> starts)
    {
        var run = Wired = new WiredRun(options) { Enemy = WiredEnemy() };
        var players = Players.ById.Where(r => r.Kind == PlayerKind.Human && r.Race != run.Enemy && Races.ContainsKey(r.Race)).ToList();
        foreach (var row in players)
        {
            var hero = options.HeroFor(row.Id);
            var state = WiredState.Create(Data, row.Race, options with { HeroName = hero.Name, Chassis = hero.Chassis, Items = hero.Items }, out var bank);
            state.Player = row.Id;
            if (players.Count(r => r.Race == row.Race) > 1)
            {
                (state.OwnBank, state.Bank) = (true, bank);
                Races[row.Race].Bmu = 0;
            }
            else
                Races[row.Race].Bmu = bank;
            run.Heroes[row.Id] = state;
            var pod = Constructions.Where(c => c.Race == row.Race && c.IsType("POD")).OrderBy(c => c.Id).FirstOrDefault();
            state.Pod = pod?.Id;
            if (pod is not null)
                state.Hero = SetDownAtPod(state, pod, HeroBuild.Resolve(Data, state.Loadout), back: false).Id;
            RollOffer(state);
        }
        run.BackAfterWave = run.Heroes.Count > 1;
        FindSpawnPoints(run, starts);
    }

    /// <summary>
    /// A hero of a run set down at its pod, at the start or <paramref name="back"/> with a new body: the race's first hero at
    /// the door as it always was (coming back where the pad there is clear, else by the pod), every further one of the race
    /// beside the door looking out of it, as a battle sets its heroes down (<see cref="BattleSpot"/>).
    /// </summary>
    private Machine SetDownAtPod(WiredState state, Construction pod, HeroBuild build, bool back)
    {
        if (state.Player == PlayerId.Of(state.Race))
        {
            var door = back ? pod.EntranceOutside is { } entrance && PadClear(entrance) ? entrance : FreePointNear(pod)
                : pod.EntranceOutside ?? FreePointNear(pod);
            return AddHero(state.Race, door, build);
        }
        var hero = AddHero(state.Race, BattleSpot(pod, Machine.RadiusOf(build.Stats), enemyPod: null, out var facing), build, state.Player);
        hero.Facing = facing;
        return hero;
    }

    /// <summary>Sets a new hero on the map, with its own stats and its own copies of its weapons; it is <paramref name="owner"/>'s, else the race's first player's.</summary>
    private Machine AddHero(Race race, Vector2 position, HeroBuild build, PlayerId? owner = null)
    {
        var hero = new Machine(_nextId++, race, position, build.Spec, StoryTurret(build, owner), build.WeaponCombo);
        if (owner is { } player)
            hero.GiveTo(player);
        hero.Alert.NextLook = Time + hero.Id % 10 * Dt;
        hero.Weapons.AddRange(Mounts(build));
        hero.AutoGuns.AddRange(AutoGuns(build));
        hero.Mines = MineCarrier(build) ? build.Stats.MineCapacity ?? 0 : 0;
        _actors.Add(hero.Id, hero);
        return hero;
    }

    /// <summary>A hero's own mounts for the weapons its driver fires, each copy of a battery knowing its place, next to each other as the build has them.</summary>
    private static IEnumerable<WeaponMount> Mounts(HeroBuild build) =>
        build.Weapons.Where(w => !Automatic(build, w.Mounting)).Select(w => new WeaponMount(w.Mounting, w.Spec) { Copy = w.Copy });

    /// <summary>
    /// A tick of the run: its heroes first, then the wave under way, then the clock. A hangar closes when its hero leaves,
    /// and an open one holds the countdown. Located machines gone, fallen or whose time is up are forgotten before all.
    /// </summary>
    private void UpdateWired()
    {
        var run = Wired!;
        PruneLocated(run);
        if (run.Phase == WiredPhase.Ended)
            return;
        NoteShots(run);
        UpdateBodies(run);
        foreach (var hero in run.Heroes.Values)
            UpdateHero(run, hero);
        if (run.Phase == WiredPhase.Wave)
            UpdateWave(run);
        foreach (var state in run.Heroes.Values.Where(s => s.HangarOpen && WhyNoHangar(s) is not null))
            state.HangarOpen = false;
        if (Proving)
        {
            UpdateProving(run);
            return;
        }
        if (!run.BetweenWaves || run.Heroes.Values.Any(s => s.HangarOpen))
            return;
        run.Countdown = MathF.Max(0, run.Countdown - Dt);
        if (run.Countdown <= 0)
            BeginWave();
    }

    /// <summary>The wave is over: the wait for the next one starts, with a new offer for that wave and a reroll to spend.</summary>
    public void BeginIntermission()
    {
        if (Wired is not { } run)
            return;
        run.Phase = WiredPhase.Intermission;
        run.Countdown = WiredBalance.IntermissionTime;
        run.IntermissionEnds = Time + WiredBalance.IntermissionTime;
        run.Groups.Clear();
        run.Boss = null;
        EndSpecial(run);
        foreach (var state in run.Heroes.Values)
        {
            state.Rerolled = false;
            RollOffer(state);
        }
        if (WiredDirector.IsSpecialWave(run.Wave + 1))
            run.NextSpecial = WiredDirector.RollSpecial(run.Wave + 1, run.LastSpecial, Random);
    }

    /// <summary>
    /// The run ends with the last pod, or with the last body of the last hero; a hero waiting for the wave's end counts as a
    /// body to come while the pod stands. Nobody wins it.
    /// </summary>
    private void CheckWiredEnd()
    {
        if (Wired is not { Phase: not WiredPhase.Ended } run)
            return;
        var podStands = run.Heroes.Values.Any(state => WiredPod(state) is not null);
        if (podStands && run.Heroes.Values.Any(s => s.Hero is not null || s.RespawnAt is not null || s.WaitsForWave))
            return;
        run.Phase = WiredPhase.Ended;
        run.Ending = podStands ? WiredEnding.OutOfBodies : WiredEnding.PodLost;
        // A hero who fell before the pod did waits for no body: none comes now.
        foreach (var state in run.Heroes.Values)
            (state.HangarOpen, state.RespawnAt, state.WaitsForWave) = (false, null, false);
        foreach (var race in run.Heroes.Values.Select(s => s.Race).Distinct().Where(r => !Races[r].Defeated).ToList())
        {
            Races[race].Defeated = true;
            Raise(new GameEvent(GameEventKind.RaceDefeated, 0, Vector2.Zero, Detail: race.ToString()));
        }
        Raise(new GameEvent(GameEventKind.WiredRunEnded, 0, Vector2.Zero, Detail: run.Ending.ToString()));
    }

    /// <summary>The run's state for the checksum: all a hero owns and the machine it makes, and the crates on the ground.</summary>
    private long WiredFingerprint()
    {
        var hash = Wired!.Fingerprint();
        foreach (var state in Wired.Heroes.Values)
        {
            if (HeroOf(state) is not { } hero)
                continue;
            hash = hash * 31 + hero.Refits;
            hash = hash * 31 + hero.MaxHitPoints;
            hash = hash * 31 + hero.MaxArmour;
            hash = hash * 31 + BitConverter.SingleToInt32Bits(hero.Stats.Speed);
            hash = hash * 31 + hero.Weapons.Count;
            // A spy hero's mines; nothing for a hero without any, so that such a run keeps its checksum.
            if (hero.Mines != 0)
                hash = hash * 31 + hero.Mines;
            hash = AutoGunFingerprint(hero, hash);
        }
        foreach (var crate in WiredPickups)
        {
            hash = hash * 31 + crate.Id;
            hash = hash * 31 + crate.Wave;
            hash = hash * 31 + BitConverter.SingleToInt32Bits(crate.Position.X);
            hash = hash * 31 + BitConverter.SingleToInt32Bits(crate.Position.Y);
        }
        // The world's checksum has the wrecks' ids and quantities; where they lie decides what a hero drives over.
        foreach (var wreck in Debris)
        {
            hash = hash * 31 + BitConverter.SingleToInt32Bits(wreck.Position.X);
            hash = hash * 31 + BitConverter.SingleToInt32Bits(wreck.Position.Y);
        }
        hash = hash * 31 + BitConverter.SingleToInt32Bits(ForcedDarkness ?? -1);
        // Only once held, so every match that never holds it keeps its checksum.
        if (HeldHour is { } held)
            hash = hash * 31 + BitConverter.SingleToInt32Bits(held);
        // Likewise only once let run another way (act 1's slow day from midnight).
        if (SkyRate != 1 || SkyHour != 0)
        {
            hash = hash * 31 + BitConverter.SingleToInt32Bits(SkyHour);
            hash = hash * 31 + BitConverter.SingleToInt32Bits(SkyFrom);
            hash = hash * 31 + BitConverter.SingleToInt32Bits(SkyRate);
        }
        return hash;
    }

    // ---- the hero's life --------------------------------------------------------------------------

    /// <summary>What a hero does by itself each tick: it falls, comes back, takes up what it drives over and mends at the pod.</summary>
    private void UpdateHero(WiredRun run, WiredState state)
    {
        if (state.Hero is { } id && HeroOf(state) is null)
            HeroDown(run, state, id);
        // The story has no pod to come back at: its fallen stay down (GameWorld.StoryHeroDown).
        if (state.RespawnAt is { } back && Time >= back && WiredPod(state) is { } pod && Battle is not { Over: true } && Story is null)
            Respawn(state, pod);
        if (HeroOf(state) is { } alive)
            WiredChips.Ticking(this, state, alive);
        if (HeroOf(state) is { Inside: null } hero)
        {
            UpdateDash(state, hero);
            // Neither a battle nor the story has towers or a bank: nothing is built, and wrecks and crates stay where they lie.
            if (!Borrowed)
            {
                UpdateTowerWork(state, hero);
                Collect(state, hero);
            }
        }
        if (run.BetweenWaves && WiredPod(state) is { } home)
            MendAt(home, state);
    }

    /// <summary>
    /// The hero fell: its bank goes, all but what the Savings bank keeps, and a spare body is called up if there is one. In a
    /// run of several heroes a hero that falls during a wave waits for the wave's end for it (<see cref="WiredRun.BackAfterWave"/>).
    /// </summary>
    private void HeroDown(WiredRun run, WiredState state, int id)
    {
        if (Story is { } story)
        {
            StoryHeroDown(story, state, id);
            return;
        }
        var fell = _events.Find(e => e.Kind == GameEventKind.Destroyed && e.Actor == id);
        state.Hero = null;
        state.HangarOpen = false;
        state.Stats.Deaths++;
        state.Stats.CleanStreak = 0;
        // What a hero of an arena has earned stays its own, and there is always another body.
        if (Arena is null)
            SetBank(state, Bank(state) * WiredChips.Kept(state));
        // Once a battle is over a fall costs no body and is not counted.
        var over = Battle is { Over: true };
        if (ArenaHeroOf(state.Player) is { } fallen)
            state.RespawnAt = over || IsGuest(state.Player) ? null : Time + (Arena!.Proving is null ? ArenaBalance.RespawnWait(fallen.Level) : 2);
        else if (state.SpareBodies > 0 && !over)
        {
            if (!Proving)
                state.SpareBodies--;
            if (run.BackAfterWave && run.Phase == WiredPhase.Wave)
                state.WaitsForWave = true;
            else
                state.RespawnAt = Time + (Battle?.Options.RespawnWait ?? WiredBalance.RespawnTime);
        }
        if (!over && Battle?.Tally.GetValueOrDefault(state.Player) is { } tally)
            tally.Deaths++;
        Raise(new GameEvent(GameEventKind.WiredHeroDied, id, fell?.Position ?? Vector2.Zero, (int)state.Race, state.SpareBodies.ToString(), Player: state.Player));
    }

    /// <summary>The wave is over: every hero that fell in it with a body to spare stands at its pod again, in player order.</summary>
    private void BringBackWaiting(WiredRun run)
    {
        foreach (var state in run.Heroes.Values.Where(s => s.WaitsForWave).ToList())
        {
            if (WiredPod(state) is not { } pod)
                continue;
            state.WaitsForWave = false;
            Respawn(state, pod);
        }
    }

    /// <summary>
    /// A spare body stands at the pod in the same loadout: a new actor, whom the escorts follow as they did the old one.
    /// That goes for all that is the machine's own doing, a fight it picked, its way back from one and what it returns to
    /// after evading, and not for orders, whose series may go back to following the old body: that step means the new one.
    /// </summary>
    private void Respawn(WiredState state, Construction pod)
    {
        state.RespawnAt = null;
        var build = state.Build(Data);
        // In a battle it is set down clear of a team-mate however large either is, beside it, looking out of the door.
        var hero = Battle is not null ? AddHeroAtPod(state, pod, build) : SetDownAtPod(state, pod, build, back: true);
        state.Hero = hero.Id;
        if (Battle is { } battle)
        {
            state.InvulnerableUntil = Time + BattleBalance.RespawnShield;
            if (battle.Bots.Contains(state.Player))
                hero.DefCon = DefCon.High;
        }
        foreach (var escort in Escorts(state))
        {
            if (escort.Order is IdleOrder or FollowOrder or ReturnOrder)
                Send(escort, new FollowOrder(hero.Id), hero.Position);
            else
                escort.Order = AfterTheNewBody(escort.Order, hero.Id);
            if (_series.TryGetValue(escort.Id, out var steps))
                _series[escort.Id] = new Queue<Command>(steps.Select(step => FollowsTheFallen(step) is { } follow ? follow with { Target = hero.Id } : step));
        }
        Raise(new GameEvent(GameEventKind.WiredHeroRespawned, hero.Id, hero.Position, (int)state.Race, state.SpareBodies.ToString(), Player: state.Player));
    }

    /// <summary>A step of a series that follows a machine no longer there.</summary>
    private FollowCommand? FollowsTheFallen(Command step) =>
        step is FollowCommand follow && Find<Machine>(follow.Target) is null or { IsDead: true } ? follow : null;

    /// <summary>An escort's order with what it goes back to following the new body; an order of the player's stays.</summary>
    private static Order AfterTheNewBody(Order order, int hero) => order switch
    {
        IdleOrder or FollowOrder or ReturnOrder => new FollowOrder(hero),
        AttackOrder { Back: { } back } attack => attack with { Back = back with { Order = AfterTheNewBody(back.Order, hero) } },
        EvadeOrder evade => evade with { Resume = AfterTheNewBody(evade.Resume, hero) },
        _ => order,
    };

    /// <summary>
    /// An escort goes on following a hero that is only away, behind the pod's door or between two bodies: it stands and
    /// fights as a follower does, and sets off again when the hero is back.
    /// </summary>
    private bool WaitsForHero(Machine escort, FollowOrder follow) =>
        Wired!.Heroes.GetValueOrDefault(escort.Owner) is { } state && state.EscortIds.Contains(escort.Id)
        && (state.Hero == follow.Target || state.RespawnAt is not null || state.WaitsForWave);

    /// <summary>
    /// Wrecks pay out as the hero drives over them, into its bank: whoever collects a wreck has it. A crate stays on the
    /// ground while the inventory is full.
    /// </summary>
    private void Collect(WiredState state, Machine hero)
    {
        var build = state.Build(Data);
        var reach = hero.Radius + build.PickupReach;
        for (var i = 0; i < Debris.Count; i++)
        {
            var wreck = Debris[i];
            if (Vector2.DistanceSquared(hero.Position, wreck.Position) > reach * reach)
                continue;
            var bmu = (int)(wreck.Quantity * build.WreckShare);
            Debris.RemoveAt(i--);
            Earn(state, bmu);
            state.Stats.WrecksCollected++;
            Raise(new GameEvent(GameEventKind.WiredWreckCollected, hero.Id, wreck.Position, wreck.Id, bmu.ToString()));
        }
        for (var i = 0; i < WiredPickups.Count; i++)
        {
            var crate = WiredPickups[i];
            if (Vector2.DistanceSquared(hero.Position, crate.Position) > reach * reach || state.Inventory.Count() >= WiredBalance.InventoryLimit)
                continue;
            var (catalogue, mk) = WiredDirector.Crate(crate.Wave, ChipsToFind(state), Random, Options.DemonWarlord, Options.Builds);
            state.AddLoot(catalogue, mk);
            WiredPickups.RemoveAt(i--);
            state.Stats.CratesCollected++;
            Raise(new GameEvent(GameEventKind.WiredCrateCollected, hero.Id, crate.Position, crate.Id, catalogue));
        }
    }

    /// <summary>Puts a crate on the ground.</summary>
    private void DropCrate(Vector2 position, int wave) => WiredPickups.Add(new WiredPickup(_nextPickupId++, OnFreeGround(position), wave));

    /// <summary>Where something falling at a place comes to lie for a hero to reach it: on the land the pod's door stands on.</summary>
    private Vector2 OnFreeGround(Vector2 position)
    {
        if (AttackedPod(Wired!) is not { } pod)
            return position;
        var door = Nav.Cell(Doorstep(pod));
        return Nav.NearestPointIn(position, Nav.Region(door.X, door.Y, crossesWater: false), crossesWater: false) ?? position;
    }

    /// <summary>Between waves the hero and its escorts mend for free near the pod.</summary>
    private void MendAt(Construction pod, WiredState state)
    {
        foreach (var machine in Escorts(state).Append(HeroOf(state)).OfType<Machine>())
        {
            if (machine.DistanceTo(pod) > WiredBalance.PodReach)
                continue;
            AddHitPoints(machine, machine.MaxHitPoints * WiredBalance.FreeRepair * Dt);
            if (machine.Armour < machine.MaxArmour)
                machine.ArmourRegen += machine.MaxArmour * WiredBalance.FreeRepair * Dt;
        }
    }

    /// <summary>BMUs that came in by the hero's work, into its bank: wrecks and bonuses, not what the hangar refunds.</summary>
    private void Earn(WiredState state, int bmu)
    {
        if (state.OwnBank)
        {
            // As the race's bank takes them: up to the race's storage, counted in its score.
            var added = MathF.Min(bmu, MathF.Max(0, BmuCapacity(state.Race) - state.Bank));
            state.Bank += added;
            Races[state.Race].Score.BmusMined += added;
        }
        else
            AddBmu(state.Race, bmu);
        state.Stats.BmusEarned += bmu;
    }

    // ---- the bank ---------------------------------------------------------------------------------

    /// <summary>
    /// The BMUs a hero has to spend: its own bank where it has one (a race of several heroes), else its race's, as a race's
    /// only hero always had. Every charge, refund and earning of a hero goes through here.
    /// </summary>
    public float Bank(WiredState state) => state.OwnBank ? state.Bank : Races[state.Race].Bmu;

    /// <summary>Sets what a hero has to spend (<see cref="Bank(WiredState)"/>).</summary>
    private void SetBank(WiredState state, float bmu)
    {
        if (state.OwnBank)
            state.Bank = bmu;
        else
            Races[state.Race].Bmu = bmu;
    }

    /// <summary>What comes back to a hero's bank: a sale, a tower pulled down. Not earned, so not counted as earned.</summary>
    private void Refund(WiredState state, int bmu)
    {
        if (state.OwnBank)
            state.Bank += bmu;
        else
            Races[state.Race].Bmu += bmu;
    }

    /// <summary>
    /// The hero's rounds of this tick go into its statistics. An ability's blast, orb or lightning is shown as its weapon's
    /// shot, but it is no round of a weapon: it counts for none, nor for the time the hero has been firing.
    /// </summary>
    private void NoteShots(WiredRun run)
    {
        List<(int Hero, string? Weapon)>? abilities = null;
        foreach (var used in _events.Where(e => e.Kind == GameEventKind.WiredAbilityUsed && e.Detail is not null))
            (abilities ??= []).Add((used.Actor, WiredCatalogue.FindAbility(used.Detail!)?.Based));
        foreach (var shot in _events.Where(e => e.Kind == GameEventKind.Fired && e.Detail is not null))
        {
            if (abilities?.Remove((shot.Actor, shot.Detail)) == true)
                continue;
            foreach (var state in run.Heroes.Values.Where(s => s.Hero == shot.Actor))
            {
                state.Stats.Weapon(shot.Detail!).Rounds++;
                // An automatic gun's round is not its driver's fire, which the chips go by.
                if (HeroOf(state) is { AutoGuns.Count: > 0 } armed && shot.Gun >= armed.Weapons.Count)
                    continue;
                if (HeroOf(state) is { } hero && Time - state.LastShotAt > WiredChips.FireGap(hero))
                    state.FiringSince = Time;
                state.LastShotAt = Time;
            }
        }
    }

    /// <summary>What belongs to the waves. Artefacts are always red, which the waves can be as well, and are nobody's.</summary>
    private bool OnTheWavesSide(Actor target) => Battle is null && target.Race == Wired!.Enemy && target is not Artefact;

    /// <summary>
    /// What a hit comes to with the chips of the hero that dealt it or takes it, in <paramref name="damage"/>. A hero
    /// nothing can hurt at the moment takes none at all, and false says so.
    /// </summary>
    private bool WiredHit(Actor target, ref int damage, Actor? shooter, string? weapon)
    {
        // Nothing hurts the prologue's Thresher (GameWorld.StorySight); the hit still gives its dealer away.
        if (Story is not null && StoryShrugs(target, shooter))
            return false;
        // The proving ground's pod stands whatever comes.
        if (Proving && target is Construction pod && pod.IsType("POD"))
            return false;
        // The story's harm seam (GameWorld.StoryHarm): friendly fire within the trio vetoed, the sections' whole hits set.
        var seam = Story is null ? StoryHarmVerdict.Pass : StoryHarmSeam(target, ref damage, shooter);
        if (seam == StoryHarmVerdict.Veto)
            return false;
        var share = 1f;
        if (seam == StoryHarmVerdict.Pass && OnTheWavesSide(target) && shooter is Machine dealing && HeroStateOf(dealing) is { } own)
            share *= WiredChips.Dealing(this, own, dealing, new ChipHit(target, shooter, weapon, target.Armour));
        if (target is Machine taking && HeroStateOf(taking) is { } hit)
        {
            if (Time < hit.InvulnerableUntil)
                return false;
            if (seam == StoryHarmVerdict.Fixed)
                return true;
            share *= WiredChips.Taking(this, hit, taking, new ChipHit(target, shooter, weapon, target.Armour));
        }
        if (seam == StoryHarmVerdict.Fixed)
            return true;
        // What the body of Wired's own machines makes of a hit, hero or not; exactly 1 for any other.
        share *= BodyShare(target, shooter);
        // A located machine takes more from its enemies; exactly 1 for one that is not and for a hit without a dealer.
        share *= LocatedShare(target, shooter);
        if (Arena is not null)
            share *= ArenaShare(target, shooter, weapon);
        share *= CritShare(target, shooter, weapon);
        if (Growing)
        {
            share *= ArenaSkillShare(target, shooter, weapon) * CoreShare(target, shooter);
            if (target == Arena!.BossMachine && !BossTakes(Arena, Arena.BossMachine, shooter, ref share))
                return false;
        }
        // The story's hunters hit the trio by its difficulty (GameWorld.StorySight); exactly 1 elsewhere.
        if (Story is not null)
            share *= StoryHarm(target, shooter);
        if (share != 1 && damage > 0)
            damage = Math.Max(1, WholeDamage(damage * share));
        if (Growing && !ArenaGuards(target, shooter, weapon, ref damage))
            return false;
        // The armoury's boss holds the trio's rounds off (GameWorld.StoryBarrels): a tenth gets through.
        return Story is null || StoryDent(target, ref damage, shooter);
    }

    /// <summary>
    /// A hit in whole points, as armour counts them. In a run a part of a point is that chance of a whole one, so that what
    /// Mks and chips add to a small gun lands on average, as the hangar shows it: 3.6 is a 4 three times in five. In
    /// any other match it is rounded.
    /// </summary>
    private int WholeDamage(float damage)
    {
        if (Wired is null)
            return (int)MathF.Round(damage);
        var whole = MathF.Floor(damage);
        return (int)whole + (damage > whole && Random.NextSingle() < damage - whole ? 1 : 0);
    }

    /// <summary>
    /// How far a driven machine's rounds can stray from the crosshair in a run, in degrees: by its inaccuracy, with what
    /// hits have shaken up, and what the dark takes from its aim. So accuracy and night vision count in first person
    /// too, where a round would otherwise go to the very point. A crosshair can show this.
    /// </summary>
    public float AimSpread(Machine machine) =>
        MathF.Max(0, GunneryOf(machine).Inaccuracy + AimPenalty(machine, null)) * WiredBalance.StrayPerPoint;

    /// <summary>
    /// The point in what stops rounds that a run's driver means by a sight resting on an actor's picture: a model stands higher
    /// and wider than the box of <see cref="BoxOf"/>, a flyer's above it altogether, and a round sent to the picture would
    /// pass through nothing. A point in the box stays as it is. Only a question: the answer goes into the DriveCommand.
    /// </summary>
    public (Vector2 Point, float Height) AimInside(Actor actor, Vector2 seen, float height)
    {
        // With fitted bodies, into the machine's body (GameWorld.Bodies).
        if (FittedBodyOf(actor) is { } body)
        {
            var local = Vector3.Clamp(body.Local(new Vector3(seen, height)), body.Min, body.Max);
            return (body.Centre + body.Forward * local.X + body.Left * local.Y, height >= body.Bottom && height <= body.Top ? height : AimPoint(actor).Z);
        }
        var (min, max) = BoxOf(actor);
        var point = Vector2.Clamp(seen, new Vector2(min.X, min.Y), new Vector2(max.X, max.Y));
        return (point, height >= min.Z && height <= max.Z ? height : AimPoint(actor).Z);
    }

    /// <summary>
    /// Where a round fired at a point goes: somewhere round it across the line of fire, within the cone of
    /// <see cref="AimSpread"/>, as likely near the crosshair as at the cone's edge. At long range a small target is then
    /// missed the more the further off it stands, but not hopelessly.
    /// </summary>
    private (Vector2 Point, float Height) Strayed(Machine shooter, Vector2 point, float height)
    {
        var way = point - shooter.Position;
        var distance = way.Length();
        if (distance < 0.01f)
            return (point, height);
        var off = distance * Tan(AimSpread(shooter) * MathF.PI / 180) * Random.NextSingle();
        var angle = Random.NextSingle() * MathF.Tau;
        return (point + new Vector2(-way.Y, way.X) / distance * (off * DetMath.Cos(angle)), height + off * DetMath.Sin(angle));
    }

    /// <summary>A hit has landed: a hero's chips answer it, one may yet save it, and the time of the hit is noted.</summary>
    private void WiredStruck(Actor target, int armourBefore, Actor? shooter, string? weapon)
    {
        if (target is not Machine hero || HeroStateOf(hero) is not { } state)
            return;
        WiredChips.Struck(this, state, hero, new ChipHit(target, shooter, weapon, armourBefore));
        state.LastHitAt = Time;
    }

    /// <summary>A machine of the waves bursts: what stands round it of the enemy takes a part of what it was, from the hero whose chip it was.</summary>
    internal void Shrapnel(Machine victim, int damage, float reach, Race by, PlayerId? owner = null)
    {
        Raise(new GameEvent(GameEventKind.WiredShrapnel, victim.Id, victim.Position));
        foreach (var machine in FiledNear(victim.Position, reach + _spatialReach).OfType<Machine>().ToList())
        {
            if (machine != victim && machine.Race == Wired!.Enemy && machine.Inside is null && Vector2.Distance(machine.Position, victim.Position) - machine.Radius <= reach)
                Damage(machine, damage, by, player: owner);
        }
    }

    /// <summary>
    /// What a hit took goes into the statistics: from the hero, or from the enemy by a hero's race, for the player of that
    /// race who dealt it (<paramref name="player"/>, the race's first where that is none of its players). It counts for a
    /// weapon when the hero itself dealt it, with a blast of its own as well.
    /// </summary>
    private void NoteDamage(Actor target, int lost, Race? by, Actor? shooter, string? weapon, PlayerId? player)
    {
        var run = Wired!;
        if (HeroStateOf(target) is { } hit)
            hit.Stats.DamageTaken += lost;
        if (!OnTheWavesSide(target) || Credited(by, player) is not { } dealer || run.Heroes.GetValueOrDefault(dealer) is not { } state)
            return;
        state.Stats.DamageDealt += lost;
        if (weapon is null || shooter is null || shooter.Id != state.Hero)
            return;
        var use = state.Stats.Weapon(weapon);
        use.Damage += lost;
        if (target.IsDead)
            use.Kills++;
    }

    // ---- refits -----------------------------------------------------------------------------------

    /// <summary>
    /// Puts a loadout on the hero. Machines never change otherwise, so the world's own notes on the machine go too: its
    /// aim was made from the old accuracy, its run from the old speed, its upper body and places from the old rig, and
    /// the bits of its driver's weapons and sideways input from the old weapons and legs. It stands and takes new orders.
    /// </summary>
    private void Wear(WiredState state, HeroLoadout loadout)
    {
        var otherChassis = state.Loadout.Chassis.Catalogue != loadout.Chassis.Catalogue;
        state.Loadout = loadout;
        if (Growing && Arena!.Heroes.GetValueOrDefault(state.Player) is { } grown)
            grown.Gear = state.Build(Data).Gear;
        if (HeroOf(state) is not { } hero)
            return;
        var build = state.Build(Data);
        var stats = StoryTurret(build, state.Player);
        // The weapons as made, not as a special has tuned them for now, or a tuned hero would be refitted every time.
        if (build.Spec == hero.Spec && stats == hero.Stats && build.WeaponCombo == hero.WeaponCombo
            && build.Weapons.Select(w => w.Spec).SequenceEqual(hero.Weapons.Concat(hero.AutoGuns.SelectMany(a => a.Weapons)).Select(w => w.Base)))
            return;
        hero.Refit(build.Spec, stats, build.WeaponCombo, Mounts(build), AutoGuns(build));
        StartAfresh(hero);
        if (otherChassis)
            RefillMines(state);
    }

    /// <summary>Takes from a machine all the world has noted on its way, its aim and its driver: it stands and takes new orders.</summary>
    private void StartAfresh(Machine machine)
    {
        if (_motion.TryGetValue(machine.Id, out var motion))
            AnnounceStop(machine, motion);
        machine.Order = Order.Idle;
        machine.Path.Clear();
        machine.PathIndex = 0;
        _series.Remove(machine.Id);
        _motion.Remove(machine.Id);
        _aside.Remove(machine.Id);
        _approaching.Remove(machine.Id);
        _formation.Remove(machine.Id);
        _busyUntil.Remove(machine.Id);
        _gunnery.Remove(machine.Id);
        _heads.Remove(machine.Id);
        _machineAims.Remove(machine.Id);
        ForgetDriver(machine);
    }

    /// <summary>Takes from a machine what its driver last said; its gun's head stays where it stands, for the AI to take over.</summary>
    private void ForgetDriver(Machine machine)
    {
        DriveInput.Remove(machine.Id);
        PlayerAims.Remove(machine.Id);
        PlayerWeapons.Remove(machine.Id);
        PlayerButtons.Remove(machine.Id);
        PlayerHeads.Remove(machine.Id);
        PlayerYaws.Remove(machine.Id);
    }

    // ---- the shop ---------------------------------------------------------------------------------

    /// <summary>Fills the shop with new offers: as many as there are of what the wave allows, each once, at random.</summary>
    private void RollOffer(WiredState state)
    {
        // The virus where the match has the Demon Warlord (a run recorded before him draws as it did).
        var pool = WiredCatalogue.ForSale(Wired!.ShopWave, Options.DemonWarlord, Options.Builds);
        state.Offer.Clear();
        var drawn = 0;
        while (state.Offer.Count < WiredBalance.OfferSize && pool.Count > 0)
        {
            var pick = Random.Next(pool.Count);
            drawn = unchecked(drawn * 31 + pick);
            state.Offer.Add(pool[pick]);
            pool.RemoveAt(pick);
        }
        if (!Options.Builds)
            return;
        // The further offers follow from what was drawn, so that they take nothing from the luck of the rest of the run.
        var further = new Random(drawn);
        while (state.Offer.Count < WiredBalance.BuildsOfferSize && pool.Count > 0)
        {
            var pick = further.Next(pool.Count);
            state.Offer.Add(pool[pick]);
            pool.RemoveAt(pick);
        }
    }

    /// <summary>Offers chips to choose from, out of the run's pool, leaving out those the hero owns; a boss wave's end calls this.</summary>
    public void OfferChips(WiredState state)
    {
        state.ChipChoice.Clear();
        var pool = ChipsToFind(state);
        while (state.ChipChoice.Count < WiredChips.ChoiceSize && pool.Count > 0)
        {
            var pick = Random.Next(pool.Count);
            state.ChipChoice.Add(pool[pick]);
            pool.RemoveAt(pick);
        }
    }

    /// <summary>The chips of the run's pool the hero neither owns yet nor has to choose from.</summary>
    private List<string> ChipsToFind(WiredState state)
    {
        var options = Wired!.Options.ChipPool;
        return (options.Count > 0 ? options : WiredChips.BasePool)
            .Where(id => WiredChips.Find(id) is not null && !state.ChipChoice.Contains(id) && state.Items.All(i => i.Catalogue != id)).Distinct().ToList();
    }

    /// <returns>null if the hangar can be opened now, otherwise why not.</returns>
    public string? WhyNoHangar(WiredState state)
    {
        // An arena's shop is open at the hero's own core, and to one that waits for its next body.
        if (Arena is not null)
        {
            return Battle is { Over: true } ? "the battle is over"
                : Arena.Proving is not null || HeroOf(state) is not { } shopper ? null
                : AtHome(state, shopper) ? null : "only at your own pod";
        }
        if (Borrowed)
            return Battle is not null ? "there is no hangar in a battle" : "there is no hangar in the story";
        if (Proving)
            return "there is no hangar on the proving ground";
        if (!Wired!.Waiting)
            return "the hangar opens only between waves";
        if (HeroOf(state) is not { } hero)
            return "the hero is down";
        if (WiredPod(state) is not { } pod)
            return "the pod is gone";
        return hero.DistanceTo(pod) > WiredBalance.PodReach ? "too far from the pod" : null;
    }

    /// <returns>
    /// null if the item can be bought now, otherwise why not. Bought as a further copy <paramref name="copyOnto"/> a slot
    /// that carries that weapon already, it need not be on offer.
    /// </returns>
    public string? WhyCannotBuy(WiredState state, string id, WiredSlot? copyOnto = null)
    {
        if (ArenaCores.Find(id) is { } core)
            return WhyNoCore(state, core);
        var kind = WiredCatalogue.KindOf(id);
        if (kind is null or WiredKind.Chip || WiredCatalogue.ArenaWeapons.Any(w => w.Id == id) || Arena is not null && !ArenaCatalogue.Sells(id)
            || Growing && Arena!.Heroes.GetValueOrDefault(state.Player)?.Line is { } line && !ArenaCatalogue.Sells(id, line, Options.Builds)
            || WiredCatalogue.FindModule(id) is { } module && !WiredCatalogue.Offered(module, Options.Builds))
            return "that is not for sale";
        if (WiredCatalogue.FindChassis(id) is { } chassis)
        {
            if (state.Items.Any(i => i.Catalogue == id))
                return "you own that chassis already";
            if (chassis.Needs.Count > 0 && !chassis.Needs.Any(state.Reached.Contains))
                return $"needs {string.Join(" or ", chassis.Needs)} first";
            if (TooEarly(chassis))
                return $"opens at wave {chassis.FromWave}";
        }
        else if (Arena is null && !state.Offer.Contains(id) && !IsCopy(state, id, copyOnto))
            return "that is not on offer";
        return WhyNoRoom(state) ?? (Bank(state) < state.Priced(WiredCatalogue.Price(id)) ? "not enough BMUs" : null);
    }

    /// <summary>Whether buying a weapon onto a slot makes it a further copy of the weapon there: the slot carries that weapon already.</summary>
    private static bool IsCopy(WiredState state, string id, WiredSlot? slot) =>
        slot is { Kind: WiredSlotKind.Weapon } weapon && state.Loadout.At(weapon)?.Catalogue == id;

    /// <summary>Whether a run has not yet come to the wave whose shop sells a chassis; a battle sells them all.</summary>
    public bool TooEarly(WiredChassis chassis) => Battle is null && Wired is { } run && run.ShopWave < chassis.FromWave;

    /// <returns>null if the inventory takes one more, otherwise why not.</returns>
    public string? WhyNoRoom(WiredState state) => state.Inventory.Count() >= WiredBalance.InventoryLimit ? "the inventory is full" : null;

    /// <returns>null if the offer can be rolled anew now, otherwise why not.</returns>
    public string? WhyNoReroll(WiredState state)
    {
        if (state.Rerolled)
            return "only one reroll per intermission";
        return Bank(state) < state.Priced(WiredBalance.RerollCost) ? "not enough BMUs" : null;
    }

    /// <returns>null if the item can go up a Mk now, otherwise why not.</returns>
    public string? WhyNoUpgrade(WiredState state, WiredItem item)
    {
        if (state.UpgradePrice(item) is not { } price)
            return "that has no higher Mk";
        return Bank(state) < price ? "not enough BMUs" : null;
    }

    /// <returns>null if the hangar can mend the pod now, otherwise why not.</returns>
    public string? WhyNoPodRepair(WiredState state)
    {
        if (WiredPod(state) is not { } pod)
            return "the pod is gone";
        if (pod.MaxHitPoints - pod.HitPoints <= 0)
            return "the pod needs no repair";
        return Bank(state) < 1 ? "not enough BMUs" : null;
    }

    /// <summary>What an escort of a type costs this hero.</summary>
    public int EscortPrice(WiredState state, ResearchKey key) =>
        state.Priced((Data.Parm.Machine(key.TypeName).Level(key.HardwareLevel).Cost * WiredBalance.EscortPercent + 50) / 100);

    /// <returns>null if the escort can be bought now, otherwise why not.</returns>
    public string? WhyNoEscort(WiredState state, ResearchKey key)
    {
        var wave = Wired!.ShopWave;
        if (!WiredCatalogue.Tiers.Any(t => t.EscortFrom <= wave && t.Offers(key)))
            return "that is not on offer yet";
        if (Escorts(state).Count() >= SquadLimit(state))
            return "the squad is full";
        if (WiredPod(state) is null)
            return "the pod is gone";
        return Bank(state) < EscortPrice(state, key) ? "not enough BMUs" : null;
    }

    /// <summary>What Ready pays now: the seconds saved of the intermission under way. The time before the first wave pays nothing.</summary>
    public int ReadyPays => Wired is { Phase: WiredPhase.Intermission } run ? (int)(MathF.Max(0, run.IntermissionEnds - Time) * WiredBalance.ReadyBonus) : 0;

    /// <summary>Takes what the hangar charges from the bank; shopping is no cause for the pod's warnings of a low bank.</summary>
    private void Charge(WiredState state, int bmu)
    {
        if (state.OwnBank)
            state.Bank -= bmu;
        else
            Races[state.Race].Bmu -= bmu;
    }

    /// <summary>A command for a hero: the hero of the player who gave it, or with no player named the race's first player's.</summary>
    private string? ApplyWired(WiredCommand command)
    {
        if (Wired is null)
            return "this is not a Wired match";
        if (Wired.Heroes.GetValueOrDefault(command.Issuer ?? PlayerId.Of(command.Race)) is not { } state)
            return command.Issuer is null ? "this is not a Wired match" : "you have no hero";
        // A battle's and the story's heroes may use what they carry (a dash, an ability, the chassis' special); there is no
        // hangar or shop. Tower commands go on to the towers, which refuse all but the old walker's in a story, with their own reason.
        if (Arena is not null)
        {
            if (WhyNotInArena(state, command) is { } barred)
                return barred;
        }
        else if (Borrowed && command is not (WiredAbilityCommand or WiredDashCommand or WiredSpecialCommand)
            && command is not (WiredTowerCommand or WiredScrapTowerCommand))
            return Battle is not null ? "there is no hangar in a battle" : "there is no hangar in the story";
        if (ApplyProving(state, command) is (true, var answer))
            return answer;
        return command switch
        {
            WiredHangarCommand hangar => SetHangar(state, hangar.Open),
            WiredReadyCommand => Ready(state),
            WiredChipChoiceCommand choice => ChooseChip(state, choice.Choice, choice.Socket),
            WiredAbilityCommand ability => UseAbility(state, ability.Slot, ability.Aim),
            WiredDashCommand dash => Dash(state, dash.Direction),
            WiredSpecialCommand special => UseSpecial(state, special.On),
            WiredTowerCommand tower => PlaceTower(state, tower),
            WiredScrapTowerCommand scrap => ScrapTower(state, scrap.Tower),
            WiredRecallCommand recall => Recall(state, recall.On),
            ArenaSkillCommand skill => UseSkill(state, skill.Slot, skill.Aim),
            ArenaChoiceCommand choice => Choose(state, choice.Stage, choice.Choice),
            _ when !state.HangarOpen && Arena is null => "the hangar is closed",
            WiredBuyCommand buy => Buy(state, buy.Item, buy.Slot, buy.Add),
            WiredSellCommand sell => Sell(state, sell.Item),
            WiredEquipCommand equip => Equip(state, equip.Item, equip.Slot, equip.Add),
            WiredUnequipCommand unequip => Unequip(state, unequip.Item),
            WiredChassisCommand chassis => ChangeChassis(state, chassis.Item),
            WiredUpgradeCommand upgrade => Upgrade(state, upgrade.Item),
            WiredRerollCommand => Reroll(state),
            WiredPodRepairCommand repair => RepairPod(state, repair.Bmu),
            WiredChipCommand chip => PlaceChip(state, chip.Item, chip.Socket),
            WiredSquadBuyCommand escort => BuyEscort(state, escort.Machine),
            _ => $"unknown command {command.GetType().Name}",
        };
    }

    private string? SetHangar(WiredState state, bool open)
    {
        if (open && WhyNoHangar(state) is { } why)
            return why;
        state.HangarOpen = open;
        if (open)
            state.HangarOpens++;
        return null;
    }

    /// <summary>
    /// Ends the wait for all, paying for the seconds saved. That is once: the wave comes at the end of the tick, and until
    /// then a second Ready is refused, as is a hangar, which would hold back a wave already called.
    /// </summary>
    private string? Ready(WiredState state)
    {
        var run = Wired!;
        if (!run.Waiting)
            return "there is no wave to wait for";
        if (run.Phase == WiredPhase.Intermission)
            Earn(state, ReadyPays);
        foreach (var hero in run.Heroes.Values)
            hero.HangarOpen = false;
        run.Countdown = 0;
        return null;
    }

    /// <summary>
    /// Buys an item, with a slot onto the hero; with <paramref name="add"/> into the battery there. A further copy of the
    /// weapon a slot carries is no offer taken: it costs its full price and the offer stays.
    /// </summary>
    private string? Buy(WiredState state, string id, WiredSlot? slot, bool add)
    {
        if (ArenaCores.Find(id) is { } core)
            return BuyCore(state, core);
        var copy = add && IsCopy(state, id, slot);
        if (WhyCannotBuy(state, id, copy ? slot : null) is { } why)
            return why;
        var kind = WiredCatalogue.KindOf(id)!.Value;
        // What cannot go onto the slot is not paid for.
        var probe = new WiredItem(-1, kind, id);
        if (slot is not null && (add ? WhyNotAdding(state, probe, slot) : WhyNotOnto(state, probe, slot)) is { } misfit)
            return misfit;
        var price = state.Priced(WiredCatalogue.Price(id));
        Charge(state, price);
        var item = state.Add(kind, id, price);
        // An offer goes when it is taken; the chassis tree stays as it is.
        var offer = copy ? -1 : state.Offer.IndexOf(id);
        if (offer >= 0)
            state.Offer[offer] = null;
        return slot is null ? null : add ? TryAdd(state, item, slot) : TryWear(state, item, slot);
    }

    private string? Sell(WiredState state, int id)
    {
        if (state.Item(id) is not { } item)
            return "you do not own that";
        if (state.Loadout.Holds(id))
            return "take it off first";
        state.Items.Remove(item);
        Refund(state, state.SellValue(item));
        return null;
    }

    private string? Equip(WiredState state, int id, WiredSlot slot, bool add)
    {
        if (state.Item(id) is not { } item)
            return "you do not own that";
        if (item.Kind is WiredKind.Chip or WiredKind.Chassis)
            return "that does not go into this slot";
        return add ? TryAdd(state, item, slot) : TryWear(state, item, slot);
    }

    private string? PlaceChip(WiredState state, int? id, int socket)
    {
        var slot = WiredSlot.Chip(socket);
        if (socket is < 0 or >= WiredBalance.ChipSockets)
            return "no such socket";
        if (id is null)
            return state.Loadout.At(slot) is null ? "that socket is empty" : TryWear(state, null, slot);
        return state.Item(id.Value) is { } chip ? TryWear(state, chip, slot) : "you do not own that";
    }

    private string? TryWear(WiredState state, WiredItem? item, WiredSlot slot)
    {
        if (WhyNotOnto(state, item, slot) is { } why)
            return why;
        Wear(state, state.Loadout.With(slot, item));
        return null;
    }

    /// <returns>null if the item can go into the slot, or the slot be emptied by null, otherwise why not.</returns>
    private string? WhyNotOnto(WiredState state, WiredItem? item, WiredSlot slot) =>
        (item is null ? null : state.Loadout.WhyNotFit(item, slot)) ?? state.WhyNotWear(Data, state.Loadout.With(slot, item));

    private string? TryAdd(WiredState state, WiredItem item, WiredSlot slot)
    {
        if (WhyNotAdding(state, item, slot) is { } why)
            return why;
        Wear(state, state.Loadout.Adding(slot, item));
        return null;
    }

    /// <returns>null if the weapon can join the battery on the slot, as its last copy, otherwise why not.</returns>
    private string? WhyNotAdding(WiredState state, WiredItem item, WiredSlot slot) =>
        state.Loadout.WhyNotAdd(item, slot) ?? state.WhyNotWear(Data, state.Loadout.Adding(slot, item));

    /// <summary>Takes one worn item off; of a battery only that copy, and the others close up.</summary>
    private string? Unequip(WiredState state, int id)
    {
        if (state.Item(id) is null || state.Loadout.SlotOf(id) is null)
            return "that is not on the hero";
        var loadout = state.Loadout.Without(id);
        if (state.WhyNotWear(Data, loadout) is { } why)
            return why;
        Wear(state, loadout);
        return null;
    }

    private string? ChangeChassis(WiredState state, int id)
    {
        if (state.Item(id) is not { Kind: WiredKind.Chassis } chassis)
            return "you own no such chassis";
        if (state.Loadout.Chassis.Id == id)
            return "the hero is on that chassis";
        var loadout = state.Loadout.OnChassis(chassis);
        if (state.WhyNotWear(Data, loadout) is { } why)
            return why;
        Wear(state, loadout);
        if (HeroOf(state) is { } hero)
            OutOfDoorTooSmall(hero);
        return null;
    }

    /// <summary>A hero that has grown too big for the door it stands in or behind comes out by it, as it could not drive through it any more.</summary>
    private void OutOfDoorTooSmall(Machine hero)
    {
        if ((hero.Inside ?? hero.Doorway) is not { } id || Find<Construction>(id) is not { } building || FitsThrough(hero, building))
            return;
        building.Garrisoned.Remove(hero.Id);
        (hero.Inside, hero.Doorway, hero.Position) = (null, null, DoorOf(building, hero));
    }

    private string? Upgrade(WiredState state, int id)
    {
        if (state.Item(id) is not { } item)
            return "you do not own that";
        if (WhyNoUpgrade(state, item) is { } why)
            return why;
        if (item.Kind == WiredKind.Weapon && Growing)
            return RaiseWeapons(state, Arena!.Heroes[state.Player]);
        var price = state.UpgradePrice(item)!.Value;
        Charge(state, price);
        state.Replace(item with { Mk = item.Mk + 1, Paid = item.Paid + price });
        Wear(state, state.Loadout);
        return null;
    }

    private string? Reroll(WiredState state)
    {
        if (WhyNoReroll(state) is { } why)
            return why;
        Charge(state, state.Priced(WiredBalance.RerollCost));
        state.Rerolled = true;
        RollOffer(state);
        return null;
    }

    private string? RepairPod(WiredState state, int bmu)
    {
        if (WhyNoPodRepair(state) is { } why)
            return why;
        var pod = WiredPod(state)!;
        var missing = pod.MaxHitPoints - pod.HitPoints;
        var whole = state.PodRepairPrice(missing);
        var spent = Math.Min(bmu > 0 ? Math.Min(bmu, whole) : whole, (int)Bank(state));
        Charge(state, spent);
        pod.HitPoints += Math.Min(missing, state.PodRepairFor(spent));
        return null;
    }

    private string? ChooseChip(WiredState state, int choice, int? socket)
    {
        if (choice < 0 || choice >= state.ChipChoice.Count)
            return "no such chip to choose";
        if (WhyNoRoom(state) is { } why)
            return why;
        var chip = state.Add(WiredKind.Chip, state.ChipChoice[choice], 0);
        state.ChipChoice.Clear();
        // A chip is placed with the hangar open; otherwise it waits in the inventory.
        return socket is { } at && state.HangarOpen ? PlaceChip(state, chip.Id, at) : null;
    }

    /// <summary>The escorts a hero bought still standing and on its side, oldest first, in whatever squadrons the player has put them.</summary>
    public IEnumerable<Machine> Escorts(WiredState state) =>
        state.EscortIds.Select(Find<Machine>).OfType<Machine>().Where(m => m.Race == state.Race && !m.IsDead);

    /// <summary>The escorts a player's hero bought still standing and on its side, oldest first.</summary>
    public IEnumerable<Machine> Escorts(PlayerId player) => Wired?.Heroes.GetValueOrDefault(player) is { } state ? Escorts(state) : [];

    /// <summary>Race form: the escorts the race's first player's hero bought still standing and on its side.</summary>
    [Obsolete("Race form: name the player.", DiagnosticId = PlayerId.RaceForm)]
    public IEnumerable<Machine> Escorts(Race race) => Escorts(PlayerId.Of(race));

    /// <summary>The machine that comes for a choice from the squad list, now: with Veterans a better one, as the hangar sells them by the wave.</summary>
    public ResearchKey EscortAs(WiredState state, ResearchKey key) => WiredChips.Veteran(Data, state, key, Wired!.ShopWave);

    private string? BuyEscort(WiredState state, ResearchKey key)
    {
        if (WhyNoEscort(state, key) is { } why)
            return why;
        var pod = WiredPod(state)!;
        Charge(state, EscortPrice(state, key));
        key = EscortAs(state, key);
        var spawn = FreePointNear(pod);
        // The buyer's: in a race of several heroes each squad stays its hero's own.
        var machine = AddMachine(state.Race, spawn, key.Type, key.SubType, key.HardwareLevel, key.WeaponCombo, state.Player);
        machine.Squad = WiredBalance.EscortSquad;
        state.EscortIds.Add(machine.Id);
        state.Stats.LargestSquad = Math.Max(state.Stats.LargestSquad, Escorts(state).Count());
        machine.Alert.Raise(FullAlert);
        if (HeroOf(state) is { } hero)
            Send(machine, new FollowOrder(hero.Id), hero.Position);
        var score = Races[state.Race].Score;
        score.MachinesBuilt++;
        score.MilitaryMachinesBuilt++;
        Raise(new GameEvent(GameEventKind.MachineBuilt, machine.Id, spawn, pod.Id, key.ToString()));
        return null;
    }
}
