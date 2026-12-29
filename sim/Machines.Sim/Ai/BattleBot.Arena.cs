using System.Numerics;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Sim.Ai;

/// <summary>
/// The computer's hero in an arena. The first two of a team each have a lane: they go with their troops, keep behind them,
/// shoot what those fight and turn on a tower only while it is busy with a troop. The third roams: it takes the points, calls
/// the others to the boss when the team is up to it, and otherwise helps where a gate is open. Everyone goes home when badly
/// hurt or with a purse worth the way, spends it there on whatever makes its machine stronger for the money, and comes back
/// to a core under attack. It gives the same orders a player can and sees only the world, as in a battle.
/// </summary>
public sealed partial class BattleBot
{
    /// <summary>How near a bot looks for something to shoot at, and for heroes it has to reckon with.</summary>
    private const float ArenaSight = 62, ArenaWary = 85;

    /// <summary>How far behind the foremost of its troops it keeps.</summary>
    private const float BehindTroops = 9;

    /// <summary>What it stays out of a tower's reach by, and the troops that must be in it before it goes in with them.</summary>
    private const float TowerMargin = 6;

    /// <summary>The share of its hit points at which it goes home, and at which it sets out again.</summary>
    private const float Hurt = 0.32f, Mended = 0.92f;

    private bool _homeward;

    private void ThinkArena(BattleRun run, ArenaRun arena, WiredState state, int team, Machine? own)
    {
        // An easy bot looks only every other time.
        if (arena.Options.Bots == ArenaBots.Easy && world.Tick / ThinkEvery % 2 == 1)
            return;
        if (arena.Proving is not null)
        {
            Spar(run, arena, state, team, own);
            return;
        }
        if (world.WhyNoHangar(state) is null && Shop(state))
            return;
        if (own is not { Inside: null } hero)
        {
            _homeward = false;
            return;
        }
        if (hero.DefCon != DefCon.High)
            Issue(new DefConCommand(side, [hero.Id], DefCon.High));
        var foes = run.Members[1 - team].Select(enemy => world.HeroOf(enemy)).OfType<Machine>().Where(m => m.Inside is null && !(world.Growing && world.Shadowed(hero, m))).ToList();
        var recalling = arena.Heroes[player].RecallAt is not null;
        var close = Nearest(foes, hero.Position, ArenaWary);
        // In a growing arena a bot first gets out of the ground a boss is about to strike, whatever else it was at.
        if (world.Growing && LeaveMarks(arena, state, hero))
            return;
        var fought = world.Growing && BossCall(run, arena, team) && world.Find<Machine>(arena.Boss!.Value) is { } giant && hero.DistanceTo(giant) < 60 ? giant : null;
        List<Machine> prey = fought is null ? foes : [.. foes, fought];
        UseAbilities(state, hero, prey);
        if (world.Growing)
            UseSkills(run, arena, state, hero, team, prey);

        var health = hero.HitPoints / (float)hero.MaxHitPoints;
        var home = world.AtHome(state, hero);
        if (_homeward && home && health >= Mended)
            _homeward = false;
        if (!_homeward && !home && (health < Hurt || WorthTheWay(arena, state) && close is null && health < 0.98f || WorthTheWay(arena, state, 1.6f) && close is null))
            _homeward = true;
        var threatened = Threatened(run, arena, hero, team);
        if (_homeward)
        {
            GoHome(state, hero, team, close, recalling);
            return;
        }
        if (home && health < Mended && threatened is null)
        {
            Go(hero, hero.Position, stand: true);
            return;
        }
        if (recalling)
            return;

        var place = Place(run, team);
        if (Skirmish(run, arena, hero, team, foes))
            return;
        if (threatened is { } post)
        {
            if (Shoot(arena, hero, team, foes, post.Building.Position, 80) is false)
                Go(hero, Beside(post.Building, hero), stand: true);
            return;
        }
        if (BossCall(run, arena, team) && world.Find<Machine>(arena.Boss!.Value) is { } boss && (place != 0 || foes.Count < 2))
        {
            if (world.Growing)
                FightBoss(arena, hero, boss);
            else
                Fight(hero, boss, foes);
            return;
        }
        if (place == 2 && PointToTake(run, arena, hero, team, foes) is { } point)
        {
            if (Shoot(arena, hero, team, foes, hero.Position, 40) is false)
                Go(hero, point.Place.Position, stand: true);
            return;
        }
        PlayLane(arena, hero, team, foes, LaneOf(arena, team, place));
    }

    /// <summary>On the proving ground there is only the fight: the nearest hero or the boss, else the troops, with every ability it has.</summary>
    private void Spar(BattleRun run, ArenaRun arena, WiredState state, int team, Machine? own)
    {
        if (own is not { Inside: null } hero || LeaveMarks(arena, state, hero))
            return;
        var foes = run.Members[1 - team].Select(enemy => world.HeroOf(enemy)).OfType<Machine>().Where(m => m.Inside is null && !world.Shadowed(hero, m)).ToList();
        if (arena.Boss is { } id && world.Find<Machine>(id) is { IsDead: false } boss && hero.DistanceTo(boss) < ArenaSight)
            foes.Add(boss);
        UseSkills(run, arena, state, hero, team, foes);
        var prey = Nearest(foes, hero.Position, 400) ?? Nearest([.. arena.Troops.Where(t => t.Team != team && !t.Machine.IsDead).Select(t => t.Machine)], hero.Position, 400);
        if (prey is not null && prey.Id == arena.Boss)
            FightBoss(arena, hero, prey);
        else if (prey is not null)
            Fight(hero, prey, foes);
    }

    /// <summary>The lane a bot plays: its own, but the third (and anyone whose lane's work is done) goes where the enemy's gate is open.</summary>
    private int LaneOf(ArenaRun arena, int team, int place)
    {
        var lanes = arena.Map.Lanes.Count;
        // The team comes together where it is nearest to the enemy's core once it has beaten the boss, while the enemy is short
        // of heroes, and for good late in the match; until then everyone keeps its lane.
        var run = world.Battle!;
        var outnumbered = run.Members[1 - team].Count(enemy => world.HeroOf(enemy) is null) > run.Members[team].Count(mate => world.HeroOf(mate) is null);
        if (place < lanes && !arena.Boosted(team, world.Time) && !(outnumbered && run.Elapsed > TogetherShort) && run.Elapsed < TogetherFrom)
            return place;
        return Enumerable.Range(0, lanes)
            .OrderBy(lane => arena.Buildings.Count(b => b.Team != team && b.Lane == lane && !b.Down))
            .ThenByDescending(lane => (int)((Front(arena, team, lane) ?? 0) / 100)).ThenBy(lane => lane).First();
    }

    /// <summary>Seconds of fighting from which a team stays together, and from which it does while the enemy is short of a hero.</summary>
    private const float TogetherFrom = 900, TogetherShort = 300;

    /// <summary>How far the foremost troop of a team has come down a lane, or null without any.</summary>
    private static float? Front(ArenaRun arena, int team, int lane)
    {
        float? front = null;
        foreach (var troop in arena.Troops)
        {
            if (troop.Team == team && troop.Lane == lane && !troop.Machine.IsDead)
                front = MathF.Max(front ?? 0, arena.Along(lane, team, troop.Machine.Position));
        }
        return front;
    }

    /// <summary>With its troops it follows them and shoots what they fight; without, it waits at the outermost of its own buildings that stands in the lane.</summary>
    private void PlayLane(ArenaRun arena, Machine hero, int team, List<Machine> foes, int lane)
    {
        // The tower or gate the lane has come to, with troops at it to draw its fire: that is what it is there for.
        if (arena.Front(team, lane) is { } goal && Vector2.Distance(goal.Building.Position, hero.Position) < 120 && Covered(arena, team, goal)
            && world.AimOf(goal.Id) != hero && Nearest(foes, hero.Position, 60) is null)
        {
            Fight(hero, goal.Building);
            return;
        }
        if (Shoot(arena, hero, team, foes, hero.Position, ArenaSight))
            return;
        var length = arena.Length(lane);
        var post = arena.Buildings.Where(b => b.Team == team && b.Lane == lane && !b.Down).Select(b => arena.Along(lane, team, b.Building.Position)).DefaultIfEmpty(20).Max();
        var at = Front(arena, team, lane) is { } front && front > post - 30 ? front - BehindTroops : post;
        // Never ahead of its troops into a tower's reach.
        var place = arena.At(lane, team, Math.Clamp(at, 10, length - 10));
        while (at > 20 && InTowerReach(arena, team, place) is { } tower && !Covered(arena, team, tower))
            place = arena.At(lane, team, at -= 10);
        Go(hero, place, stand: true);
    }

    /// <summary>
    /// Attacks the best target near a place: a troop or hero it reaches without standing alone under a tower, the weakest
    /// first among those near. False when there is none.
    /// </summary>
    private bool Shoot(ArenaRun arena, Machine hero, int team, List<Machine> foes, Vector2 near, float reach)
    {
        // Under a tower that has picked it, it steps back first.
        if (InTowerReach(arena, team, hero.Position) is { } over && (world.AimOf(over.Id) == hero || !Covered(arena, team, over)))
        {
            StepBack(arena, hero, team, over);
            return true;
        }
        Machine? best = null;
        var rank = float.MaxValue;
        var range = hero.Weapons.Where(w => w.DealsDamage).Select(w => w.Spec.Range).DefaultIfEmpty(0).Min() * GameWorld.FiringRangeShare;
        void Consider(Machine machine, float worth)
        {
            var distance = Vector2.Distance(machine.Position, hero.Position);
            if (machine.IsDead || Vector2.Distance(machine.Position, near) > reach)
                return;
            // Where it would have to stand to shoot at it.
            var stand = distance <= range ? hero.Position : machine.Position + Vector2.Normalize(hero.Position - machine.Position) * range;
            if (InTowerReach(arena, team, stand) is { } tower && !Covered(arena, team, tower))
                return;
            var score = MathF.Max(0, distance - range) + (machine.HitPoints + machine.Armour) * 0.1f - worth;
            if (machine.Id == _fightTarget)
                score -= 8;
            if (score < rank || score == rank && machine.Id < best!.Id)
                (best, rank) = (machine, score);
        }
        foreach (var troop in arena.Troops)
        {
            if (troop.Team != team)
                Consider(troop.Machine, 0);
        }
        foreach (var foe in foes)
            Consider(foe, 12 + 30 * (1 - foe.HitPoints / (float)foe.MaxHitPoints));
        if (best is null)
            return false;
        Fight(hero, best, foes);
        return true;
    }

    /// <summary>A building is attacked as a machine is, but for all a bot does about a hero that may dodge.</summary>
    private void Fight(Machine hero, Construction building)
    {
        if (hero.Order is not AttackOrder attack || attack.Target != building.Id)
            Issue(new AttackCommand(side, [hero.Id], building.Id));
    }

    /// <summary>
    /// Heroes close by are weighed up, each by its level and health: outmatched, it falls back to its own side before it is
    /// caught; the stronger side goes for the weakest it can reach.
    /// </summary>
    private bool Skirmish(BattleRun run, ArenaRun arena, Machine hero, int team, List<Machine> foes)
    {
        float Weight(PlayerId who) => world.HeroOf(who) is { Inside: null } m && Vector2.Distance(m.Position, hero.Position) <= ArenaWary
            ? (0.25f + 0.75f * m.HitPoints / m.MaxHitPoints) * (1 + 0.13f * (arena.Heroes[who].Level - 1)) : 0;
        var (ours, theirs) = (run.Members[team].Sum(Weight), run.Members[1 - team].Sum(Weight));
        if (theirs <= 0)
            return false;
        // Its own towers count.
        if (arena.Buildings.Exists(b => b.Team == team && !b.Down && b.Building.Weapons.Count > 0 && Vector2.Distance(b.Building.Position, hero.Position) < 60))
            ours += 0.8f;
        if (ours < theirs * 0.8f && Nearest(foes, hero.Position, 70) is not null)
        {
            StepBack(arena, hero, team, null);
            return true;
        }
        if (ours > theirs * 1.15f && Nearest(foes, hero.Position, ArenaWary) is { } prey
            && (InTowerReach(arena, team, prey.Position) is not { } tower || Covered(arena, team, tower)))
        {
            Fight(hero, prey, foes);
            return true;
        }
        return false;
    }

    /// <summary>Back towards its own core along the way, out of the tower's reach.</summary>
    private void StepBack(ArenaRun arena, Machine hero, int team, ArenaBuilding? tower)
    {
        var lane = Enumerable.Range(0, arena.Map.Lanes.Count).MinBy(l => arena.Beside(l, team, hero.Position));
        var at = arena.Along(lane, team, hero.Position);
        // Far off any lane (at a point, at the boss) it goes for its core.
        var goal = arena.Beside(lane, team, hero.Position) > 50 ? arena.Core(team).Building.EntranceOutside ?? hero.Position : arena.At(lane, team, MathF.Max(5, at - 45));
        for (var back = at - 55; tower is not null && back > 5 && Vector2.Distance(goal, tower.Building.Position) < tower.Works.Range + TowerMargin; back -= 10)
            goal = arena.At(lane, team, back);
        if (hero.Order is not MoveOrder move || Vector2.Distance(move.Target, goal) > 12)
            Issue(new MoveCommand(side, [hero.Id], goal));
        if (hero.HitPoints < hero.MaxHitPoints * 0.5f && hero.PathIndex < hero.Path.Count)
            DashTowards(hero, hero.Path[hero.PathIndex]);
    }

    /// <summary>The enemy tower whose reach a place lies in, the nearest, or null.</summary>
    private static ArenaBuilding? InTowerReach(ArenaRun arena, int team, Vector2 place)
    {
        ArenaBuilding? nearest = null;
        var best = float.MaxValue;
        foreach (var building in arena.Buildings)
        {
            if (building.Team == team || building.Down || building.Works.Combo is null)
                continue;
            var distance = Vector2.Distance(place, building.Building.Position);
            if (distance < building.Works.Range + TowerMargin && distance < best)
                (nearest, best) = (building, distance);
        }
        return nearest;
    }

    /// <summary>Whether two of the team's troops at least stand in a building's reach, so that a tower has them to shoot at.</summary>
    private static bool Covered(ArenaRun arena, int team, ArenaBuilding building)
    {
        var count = 0;
        foreach (var troop in arena.Troops)
        {
            if (troop.Team == team && !troop.Machine.IsDead && Vector2.Distance(troop.Machine.Position, building.Building.Position) < 62)
                count++;
        }
        return count >= 2;
    }

    /// <summary>
    /// The building of its own base it goes back for, the core before all: the nearest of the team do, as many as it takes,
    /// so that a few troops at the door do not call all three home.
    /// </summary>
    private ArenaBuilding? Threatened(BattleRun run, ArenaRun arena, Machine hero, int team)
    {
        var post = arena.Buildings
            .Where(b => b.Team == team && !b.Down && b.Lane < 0 && world.Time - b.LastHitAt < 5)
            .OrderByDescending(b => b.Kind == ArenaKind.Core).ThenBy(b => b.Id).FirstOrDefault();
        if (post is null)
            return null;
        // As many as enemy heroes come with the troops, one for a great many troops, and one more for a core that is
        // half gone; a few troops at the door are the towers' business, else someone would stand there for good.
        var place = post.Building.Position;
        var needed = run.Members[1 - team].Count(e => world.HeroOf(e) is { Inside: null } foe && Vector2.Distance(foe.Position, place) < 110);
        if (arena.Troops.Count(t => t.Team != team && Vector2.Distance(t.Machine.Position, place) < 80) >= 8)
            needed++;
        if (post.Kind == ArenaKind.Core && post.Left < 0.5f)
            needed++;
        return run.Members[team].Select(m => world.HeroOf(m)).OfType<Machine>().Where(m => m.Inside is null)
            .OrderBy(m => Vector2.DistanceSquared(m.Position, place)).ThenBy(m => m.Id).Take(needed).Contains(hero) ? post : null;
    }

    /// <summary>A free spot beside a building, on the side the hero comes from.</summary>
    private Vector2 Beside(Construction building, Machine hero)
    {
        var way = hero.Position - building.Position;
        way = way.LengthSquared() < 1 ? Vector2.UnitX : Vector2.Normalize(way);
        return world.Nav.NearestFreePoint(building.Position + way * (building.Radius + 14), crossesWater: false) ?? hero.Position;
    }

    /// <summary>
    /// Whether the team goes for the boss now: it stands, two of them at least are up and well, they have grown enough for it,
    /// and they are no fewer than the enemy. Every bot of the team comes to the same answer.
    /// </summary>
    private bool BossCall(BattleRun run, ArenaRun arena, int team)
    {
        if (arena.Boss is not { } id || world.Find<Machine>(id) is not { IsDead: false } boss)
            return false;
        int fit = 0, near = 0, levels = 0;
        foreach (var mate in run.Members[team])
        {
            if (world.HeroOf(mate) is not { Inside: null } hero)
                continue;
            var begun = Vector2.Distance(hero.Position, boss.Position) < 60;
            if (begun)
                near++;
            if (hero.HitPoints < hero.MaxHitPoints * (begun ? 0.4f : 0.7f))
                continue;
            fit++;
            levels += arena.Heroes[mate].Level;
        }
        var standing = run.Members[1 - team].Count(enemy => world.HeroOf(enemy) is not null);
        return fit >= 2 && fit >= standing - (near >= 2 ? 1 : 0) && levels >= fit * Math.Min(9, 4 + arena.BossCame);
    }

    /// <summary>The nearest point that is not the team's and not held by more enemies than friends.</summary>
    private ArenaPointState? PointToTake(BattleRun run, ArenaRun arena, Machine hero, int team, List<Machine> foes) => arena.Points
        .Where(p => (p.Owner != team || p.Taking >= 0) && foes.Count(f => Vector2.Distance(f.Position, p.Place.Position) < 50)
            <= run.Members[team].Count(m => world.HeroOf(m) is { } mate && Vector2.Distance(mate.Position, p.Place.Position) < 60))
        .OrderBy(p => Vector2.DistanceSquared(p.Place.Position, hero.Position)).FirstOrDefault();

    // ---- home and the shop -------------------------------------------------------------------------

    /// <summary>Whether its purse is worth the way home: enough for a good step, more the higher its level.</summary>
    private bool WorthTheWay(ArenaRun arena, WiredState state, float share = 1)
    {
        if (state.Bank < (330 + 45 * arena.Heroes[player].Level) * share)
            return false;
        // One that has all it can use has no more business there, however full its purse; asked only now and then.
        if (world.Time >= _askedAt)
            (_askedAt, _wants) = (world.Time + 5, BestBuy(state) is not null);
        return _wants;
    }

    private float _askedAt;
    private bool _wants;

    /// <summary>Out of danger it has itself called home; with an enemy about it drives.</summary>
    private void GoHome(WiredState state, Machine hero, int team, Machine? close, bool recalling)
    {
        if (world.AtHome(state, hero))
        {
            Go(hero, hero.Position, stand: true);
            return;
        }
        var arena = world.Arena!;
        if (recalling && close is null)
            return;
        if (close is null && world.Time - state.LastHitAt > 3 && InTowerReach(arena, team, hero.Position) is null && world.WhyNoRecall(state) is null
            && !arena.Troops.Exists(t => t.Team != team && Vector2.Distance(t.Machine.Position, hero.Position) < 60))
        {
            if (hero.Order is not IdleOrder)
                Issue(new StopCommand(side, [hero.Id]));
            else
                Issue(new WiredRecallCommand(side));
            return;
        }
        var core = arena.Core(team).Building;
        Go(hero, core.EntranceOutside ?? core.Position, stand: false);
        if (hero.PathIndex < hero.Path.Count)
            DashTowards(hero, hero.Path[hero.PathIndex]);
    }

    /// <summary>What it took off is sold, one a look, then it buys, one thing a look. False when nothing it can pay is worth it.</summary>
    private bool Shop(WiredState state)
    {
        // From the second stage on its core comes first: it saves up for it.
        if (world.Cores && Bent(state) is { } core && world.Arena!.Heroes[player] is { Core: null, Stage: >= ArenaCores.FromStage })
        {
            if (state.Bank < state.Priced(ArenaCores.Price))
                return false;
            if (world.WhyNoCore(state, core) is null)
            {
                Issue(new WiredBuyCommand(side, core.Id));
                _askedAt = 0;
                return true;
            }
        }
        if (state.Inventory.OrderBy(i => i.Id).FirstOrDefault(i => i.Kind is WiredKind.Weapon or WiredKind.Module) is { } spare)
        {
            Issue(new WiredSellCommand(side, spare.Id));
            return true;
        }
        if (BestBuy(state) is not { } buy)
            return false;
        Issue(buy);
        _askedAt = 0;
        return true;
    }

    /// <summary>
    /// What makes the machine stronger by most for its price: a new weapon in a slot, a further copy, a higher Mk, a module or
    /// an ability, that its load and power carry; null when nothing it can pay is worth it.
    /// </summary>
    private Command? BestBuy(WiredState state)
    {
        var data = world.Data;
        var skilled = world.Cores && Bent(state) is { } bent ? Shoots(bent) ? 0.35f : 1.15f : 0;
        var now = Worth(state.Resolve(data, state.Loadout), skilled);
        (float Gain, Command Command)? best = null;
        void Try(HeroLoadout then, int price, Command command, float extra = 0)
        {
            if (price > state.Bank || price <= 0 || state.WhyNotWear(data, then) is not null)
                return;
            var build = state.Resolve(data, then);
            if (build.LoadShare > 1 || build.PowerShare < 1)
                return;
            // More for the same money, with a leaning to the big steps so that it does not fritter its purse away.
            var gain = (MathF.Log2(Worth(build, skilled) / now) + extra) / MathF.Sqrt(price);
            if (gain > 0.0004f && (best is null || gain > best.Value.Gain))
                best = (gain, command);
        }
        var chassis = state.Loadout.ChassisEntry;
        var line = world.Arena!.Heroes[player].Line;
        bool Sells(string id) => line is null ? ArenaCatalogue.Sells(id) : ArenaCatalogue.Sells(id, line, world.Options.Builds);
        foreach (var slot in chassis.Slots.Where(s => s.Fixed is null && line is null))
        {
            var on = WiredSlot.Weapon(slot.Mounting);
            var worn = state.Loadout.At(on);
            foreach (var weapon in WiredCatalogue.Weapons)
            {
                if (!ArenaCatalogue.Sells(weapon.Id) || WiredCatalogue.WhyNotFit(chassis, slot.Mounting, weapon) is not null)
                    continue;
                var item = new WiredItem(-1, WiredKind.Weapon, weapon.Id);
                var price = state.Priced(weapon.Price);
                if (worn?.Catalogue != weapon.Id)
                    Try(state.Loadout.With(on, item), price, new WiredBuyCommand(side, weapon.Id, on));
                else if (state.Loadout.WhyNotAdd(item, on) is null)
                    Try(state.Loadout.Adding(on, item), price, new WiredBuyCommand(side, weapon.Id, on, Add: true));
            }
        }
        foreach (var item in state.Items.Where(i => state.Loadout.Holds(i.Id)))
        {
            if (state.UpgradePrice(item) is not { } price)
                continue;
            var then = state.Loadout.Replacing(item with { Mk = item.Mk + 1 });
            // A line's weapons go up together.
            if (line is not null && item.Kind == WiredKind.Weapon)
                then = state.Items.Where(i => i.Kind == WiredKind.Weapon).Aggregate(then, (worn, i) => worn.Replacing(i with { Mk = item.Mk + 1 }));
            Try(then, price, new WiredUpgradeCommand(side, item.Id));
        }
        for (var index = 0; index < state.Loadout.Modules.Count; index++)
        {
            if (state.Loadout.Modules[index] is not null)
                continue;
            foreach (var module in WiredCatalogue.Modules)
            {
                if (!Sells(module.Id) || state.Loadout.Modules.Any(m => m?.Catalogue == module.Id))
                    continue;
                var extra = module.Id switch { "drive" => 0.12f, "reactor" => 0.05f, "thrusters" => 0.1f, _ => 0 };
                Try(state.Loadout.With(WiredSlot.Module(index), new WiredItem(-1, WiredKind.Module, module.Id)), state.Priced(module.Prices[0]),
                    new WiredBuyCommand(side, module.Id, WiredSlot.Module(index)), extra);
            }
            break;
        }
        for (var index = 0; index < (line is null ? state.Loadout.Abilities.Count : Math.Min(1, state.Loadout.Abilities.Count)); index++)
        {
            if (state.Loadout.Abilities[index] is not null)
                continue;
            foreach (var ability in WiredCatalogue.Abilities)
            {
                var extra = ability.Id switch { "supercharge" => 0.3f, "vortex" => 0.45f, "discharge" => 0.15f, "ionstrike" => 0.5f, _ => 0 };
                if (extra <= 0 || !Sells(ability.Id) || state.Loadout.Abilities.Any(a => a?.Catalogue == ability.Id))
                    continue;
                Try(state.Loadout.With(WiredSlot.Ability(index), new WiredItem(-1, WiredKind.Ability, ability.Id)), state.Priced(ability.Price),
                    new WiredBuyCommand(side, ability.Id, WiredSlot.Ability(index)), extra);
            }
            break;
        }
        return best?.Command;
    }

    /// <summary>
    /// The core this bot drives towards all match long, by its seat and the machines of the match: its modules follow it, so that
    /// two bots on the same machine are not the same hero.
    /// </summary>
    private ArenaCore? Bent(WiredState state)
    {
        if (world.Arena!.Heroes[state.Player].Line is not { } line)
            return null;
        var machines = world.Arena.Heroes.Values.Sum(h => h.Line is { } l ? ArenaLines.All.TakeWhile(o => o != l).Count() : 0);
        return ArenaCores.Of(line).ElementAt((player.Value * 5 + machines) % 3);
    }

    /// <summary>Whether a core is one for a hero that lives by its weapons, not by its abilities.</summary>
    private static bool Shoots(ArenaCore core) => core.Id is "sharpshooter" or "executioner" or "barrage" or "artillery" or "fortress";

    /// <summary>
    /// What a build is worth in a fight: what it deals times what it takes, reach and aim with it, and what its modules make of its
    /// abilities as far as the hero lives by them (<paramref name="skilled"/>).
    /// </summary>
    private static float Worth(HeroBuild build, float skilled)
    {
        var reach = build.Weapons.Sum(w => w.DamagePerSecond * (0.7f + w.Spec.Range / 150)) + 1;
        if (build.Gear != default)
        {
            var gear = build.Gear;
            reach *= (1 + gear.Crit * (WiredBalance.CritDamage - 1) + gear.Pierce * 0.3f)
                * (1 + skilled * (gear.Might * 0.5f + gear.Haste * 0.7f + gear.Area * 0.45f + gear.Duration * 0.35f));
        }
        return reach * (build.Stats.HitPoints + build.Stats.Armour * 1.6f + build.Stats.RepairRate * 25) * (0.5f + (build.Stats.Accuracy ?? 60) / 130f);
    }
}
