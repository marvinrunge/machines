using Godot;
using Machines.Import.Model;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// The word "film" of MACHINES_ARENA_DRIVE: each ability of the hero shown on a stage of enemy troops, for a recording with
// --write-movie. It moves the machines of a match on this computer about to set each scene, which no player's command can: never
// in an online room. It prints the movie's frame each scene begins and ends at, to cut by. "film=<choices>" (as "01") says which
// upgrade is taken at the second and the third stage. Arena is the remake's own addition.
public partial class ArenaDriver
{
    private readonly Dictionary<Machine, (NVector2 At, float Facing)> _pinned = [];
    private readonly Dictionary<Machine, (NVector2 At, NVector2 To)> _marching = [];
    private readonly Dictionary<Machine, NVector2> _standing = [];
    private bool _filming;

    /// <summary>Each tick of the film: who waits off stage or for the cue stands still, unharmed; the hero does not fall.</summary>
    private void HoldStage(GameWorld world)
    {
        foreach (var (machine, (at, facing)) in _pinned)
        {
            if (machine.IsDead)
                continue;
            (machine.Position, machine.Facing) = (at, facing);
            (machine.HitPoints, machine.Armour) = (machine.MaxHitPoints, machine.MaxArmour);
        }
        // Those of the second kind stand as well, but take what hits them.
        foreach (var (machine, at) in _standing)
        {
            if (!machine.IsDead)
                machine.Position = at;
        }
        foreach (var (machine, (at, to)) in _marching.ToList())
        {
            var way = to - at;
            if (machine.IsDead || way.Length() < 1)
                continue;
            var next = at + NVector2.Normalize(way) * 8 * GameWorld.Dt;
            _marching[machine] = (next, to);
            (machine.Position, machine.Facing) = (next, MathF.Atan2(way.Y, way.X));
        }
        if (world.HeroOf(Game.Me) is { } hero && hero.HitPoints < hero.MaxHitPoints * 0.6f)
            (hero.HitPoints, hero.Armour) = (hero.MaxHitPoints, hero.MaxArmour / 2);
    }

    private async Task Film(Game game, ArenaHero hero)
    {
        var world = game.World;
        var arena = world.Arena!;
        var team = world.Battle!.TeamOf(Game.Me);
        var others = world.Battle.Members.SelectMany(m => m).Where(p => p != Game.Me).Select(p => world.HeroOf(p)).OfType<Machine>().ToList();
        foreach (var other in others)
            _pinned[other] = (other.Position, other.Facing);
        if (!_filming)
            game.Ticked += () => HoldStage(world);
        _filming = true;
        var foeHero = others.First(o => world.Battle.TeamOf(o.Owner) != team && world.ArenaHeroOf(o.Owner)?.Line?.Id is not ("spy" or "tactician"));
        var home = foeHero.Position;
        // "side=90": the camera looks at the hero from its side ("away" metres off) rather than over its shoulder.
        if (set.ContainsKey("side"))
            (Game.FilmTower, Game.FilmFrom) = (set.ContainsKey("tower"), (Number("side", 90), 12, Number("away", 24)));
        var choices = set["film"] is { Length: 2 } given ? given : "00";
        for (var due = 0; due < 2 && hero.ChoiceDue > 0; due++)
        {
            await Tap(KeyMap.Of(choices[due] == '0' ? KeyMap.Act.Choice1 : KeyMap.Act.Choice2));
            await Wait(0.5);
        }
        Say($"film: {hero.Line!.Id} {hero.Machine.Chassis} chosen {string.Join(",", hero.Choices)}");
        var yaw = Number("yaw", 0) * MathF.PI / 180;
        var ahead = new NVector2(MathF.Cos(yaw), MathF.Sin(yaw));
        var side = new NVector2(-ahead.Y, ahead.X);
        var start = arena.Map.Boss.Position - ahead * Number("back", 22);
        if (set["film"] is "gait" or "heal" or "cloak")
        {
            await FilmOther(game, world, set["film"], start, ahead, side, foeHero, others);
            return;
        }
        for (var slot = (int)Number("slot", 0); slot < 3; slot++)
        {
            var id = hero.Skill(slot).Id;
            await Until(() => arena.Troops.Count(t => t.Team != team && !t.Machine.IsDead) >= (id == "takeover" ? 8 : 5) ? this : null, 40);
            var me = game.Driven!;
            LetGo();
            (me.Position, me.Facing, me.HitPoints, me.Armour) = (start, yaw, me.MaxHitPoints, me.MaxArmour);
            _marching.Clear();
            _standing.Clear();
            foreach (var old in _pinned.Keys.Where(m => !others.Contains(m)).ToList())
                _pinned.Remove(old);
            _pinned[foeHero] = (home, 0);

            // Where the enemies stand, as (ahead, aside) of the hero.
            (float, float)[] spots = id switch
            {
                "blade" => [(9, -3), (9.5f, 3), (14, 0)],
                "recoil" => [(9, -3), (9, 3), (12, 0)],
                "burn" => [(12, -1.5f), (17, 1.5f), (22, -1), (26, 2)],
                "beam" => [(16, 0), (24, 1), (32, -1), (40, 0.5f)],
                "charge" => [(14, -2), (17, 2), (22, -1.5f), (26, 1.5f)],
                "leap" or "ion" => [(33, -4), (33, 4), (38, 0), (30, 0), (37, 6)],
                "carpet" => [(28, 0), (36, -3), (43, 2), (50, -1), (56, 2)],
                "mines" => [(34, -5), (34, 1), (34, 7)],
                "takeover" => [(21, -4), (21, 4), (25, 0), (18, 0), (25, 7), (44, -6), (44, 2), (47, 8)],
                "anchor" => [(40, -5), (40, 5), (46, 0)],
                _ => [(21, -4), (21, 4), (25, 0), (18, 0), (25, 7)],
            };
            NVector2 Spot((float Ahead, float Aside) at) => start + ahead * at.Ahead + side * at.Aside;
            var foes = arena.Troops.Where(t => t.Team != team && !t.Machine.IsDead).Select(t => t.Machine).Take(spots.Length).ToList();
            if (id is "jam" or "mantle" or "plate" or "smoke")
                foes[0] = foeHero;
            for (var i = 0; i < foes.Count; i++)
                _pinned[foes[i]] = (Spot(spots[i]), yaw + MathF.PI);
            // All the other troops near the stage are sent off it.
            foreach (var troop in arena.Troops.Where(t => !foes.Contains(t.Machine) && NVector2.Distance(t.Machine.Position, start) < 75).ToList())
                troop.Machine.Position = arena.Map.Base(troop.Team).Core.Position;
            var friends = id is "workshop" or "alarm" ? arena.Troops.Where(t => t.Team == team && !t.Machine.IsDead).Select(t => t.Machine).Take(3).ToList() : [];
            for (var i = 0; i < friends.Count; i++)
                _standing[friends[i]] = Spot((new[] { 6f, 7, 1 }[i], new[] { -6f, 6, 8 }[i]));

            hero.ReadyAt[slot] = 0;
            var middle = id is "recoil" or "blade" ? Spot((10, 0)) : id == "carpet" ? Spot((42, 0)) : id is "leap" or "ion" ? Spot((34, 0)) : Spot((20, 0));
            var point = new Vector3(middle.X, world.Terrain?.At(middle) ?? 0, middle.Y);
            async Task Hold(double seconds, bool fire, Vector3? on = null)
            {
                for (var t = 0.0; t < seconds; t += GetProcessDeltaTime())
                {
                    if (game.Driven is { } now)
                    {
                        if (on is not null || id is not ("charge" or "leap" or "recoil"))
                            LookAt(game, on ?? point);
                        Fire(game, now, 20, fire);
                    }
                    await Frames(1);
                }
            }
            Vector3 On(Machine m) => game.CentreOf(m.Id) ?? point;

            await Hold(world.Time < 22 ? 5 : 1.6, false, point);
            Say($"film: take {hero.Line.Id} {id} from {Engine.GetProcessFrames()}");
            await Hold(0.8, false, point);
            var key = KeyMap.Of(SkillKey(slot));
            var self = hero.Skill(slot).Aim == ArenaAim.Self;
            // Who is to shoot is let go beforehand, so that the shield has something to stop.
            if (id is "mantle" or "plate" or "smoke" or "wall")
            {
                foreach (var foe in foes)
                    _pinned.Remove(foe);
                await Hold(1.0, false, point);
            }
            foreach (var friend in friends)
                (friend.Armour, friend.HitPoints) = (0, Math.Max(1, friend.MaxHitPoints / 5));
            if (id == "step")
                HoldKey(KeyMap.Of(KeyMap.Act.Right), true);
            HoldKey(key, true);
            await Hold(self || id == "step" ? 0.15 : 1.1, false, point);
            foreach (var foe in foes.Where(f => _pinned.ContainsKey(f) && id is not "mines"))
            {
                if (id is "overload" or "anchor" or "burn" or "beam" or "jam" || id == "takeover" && NVector2.Distance(foe.Position, start) > 40)
                    _standing[foe] = _pinned[foe].At;
                _pinned.Remove(foe);
            }
            HoldKey(key, false);
            await Wait(0.1);
            Say($"film: used {id} at {Engine.GetProcessFrames()}, wait {hero.ReadyAt[slot] - world.Time:0.0}");
            if (id == "step")
            {
                await Hold(0.5, false);
                HoldKey(KeyMap.Of(KeyMap.Act.Right), false);
                HoldKey(KeyMap.Of(KeyMap.Act.Left), true);
                await Tap(key);
                await Hold(0.4, false);
                HoldKey(KeyMap.Of(KeyMap.Act.Left), false);
                await Hold(2.5, true, On(foes[0]));
            }
            else if (id is "overload" or "anchor")
            {
                for (var t = 0; t < 14; t++)
                    await Hold(0.5, id == "overload" || t > 3, foes.FirstOrDefault(f => !f.IsDead) is { } next ? On(next) : point);
                if (id == "anchor")
                {
                    await Tap(key);
                    await Hold(1.5, false);
                }
            }
            else if (id == "mines")
            {
                // One mine a time, from a store of three.
                for (var more = 0; more < 2; more++)
                {
                    await Hold(0.7, false);
                    await Tap(key);
                }
                await Hold(1.5, false);
                foreach (var foe in foes)
                {
                    _marching[foe] = (_pinned[foe].At, _pinned[foe].At - ahead * 30);
                    _pinned.Remove(foe);
                }
                await Hold(4.5, false);
            }
            else
            {
                // The beam and the recoil shot wait for the trigger; the beam burns while it is held.
                if (id is "beam" or "recoil")
                    await Hold(id == "beam" ? 3.2 : 0.8, true);
                await Hold(id switch { "turret" => 9, "wall" => 6.5, "alarm" => 7, "burn" => 5, "carpet" => 6.5, "workshop" => 5.5, "smoke" => 5, "takeover" => 7, "mantle" => 4.5, "beam" => 4.2, "plate" => 3.8, "ion" => 4.5, _ => 3.5 },
                    id is "jam");
            }
            Say($"film: take {hero.Line.Id} {id} to {Engine.GetProcessFrames()}");
            LetGo();
        }
    }

    // "film=gait": the hero walks every way in turn while it looks one way; "film=heal": its second gun mends hurt troops of its
    // own; "film=cloak": an enemy spy comes near and goes again.
    private async Task FilmOther(Game game, GameWorld world, string what, NVector2 start, NVector2 ahead, NVector2 side, Machine foeHero, List<Machine> others)
    {
        var arena = world.Arena!;
        var team = world.Battle!.TeamOf(Game.Me);
        await Until(() => arena.Troops.Count(t => t.Team == team && !t.Machine.IsDead) >= 3 ? this : null, 40);
        LetGo();
        var me = game.Driven!;
        (me.Position, me.Facing) = (start, MathF.Atan2(ahead.Y, ahead.X));
        foreach (var troop in arena.Troops.Where(t => NVector2.Distance(t.Machine.Position, start) < 90).ToList())
            troop.Machine.Position = arena.Map.Base(troop.Team).Core.Position;
        Vector3 Ground(NVector2 at, float up = 1.5f) => new(at.X, (world.Terrain?.At(at) ?? 0) + up, at.Y);
        async Task Look(double seconds, Func<Vector3> on)
        {
            for (var t = 0.0; t < seconds; t += GetProcessDeltaTime())
            {
                LookAt(game, on());
                await Frames(1);
            }
        }
        await Look(3, () => Ground(me.Position + ahead * 40));
        Say($"film: take {what} from {Engine.GetProcessFrames()}");
        if (what == "gait")
        {
            KeyMap.Act[][] ways = [[KeyMap.Act.Forward], [KeyMap.Act.Right], [KeyMap.Act.Back], [KeyMap.Act.Left], [KeyMap.Act.Forward, KeyMap.Act.Right], [KeyMap.Act.Back, KeyMap.Act.Left], []];
            foreach (var way in ways)
            {
                foreach (var act in way)
                    Hold(act, true);
                var from = me.Position;
                await Look(way.Length == 0 ? 1.2 : 1.5, () => Ground(me.Position + ahead * 40));
                Say($"film: {string.Join("+", way)} went {me.Position.X - from.X:0.0},{me.Position.Y - from.Y:0.0} to frame {Engine.GetProcessFrames()}");
                foreach (var act in way)
                    Hold(act, false);
            }
        }
        else if (what == "heal")
        {
            var friends = arena.Troops.Where(t => t.Team == team && !t.Machine.IsDead).Select(t => t.Machine).Take(2).ToList();
            for (var i = 0; i < friends.Count; i++)
            {
                _standing[friends[i]] = start + ahead * 14 + side * (i * 7 - 3);
                (friends[i].Armour, friends[i].HitPoints) = (0, Math.Max(1, friends[i].MaxHitPoints / 6));
            }
            await Look(1, () => game.CentreOf(friends[0].Id) ?? Ground(start + ahead * 14));
            foreach (var friend in friends)
            {
                var before = friend.HitPoints;
                HoldButton(MouseButton.Right, true);
                await Look(3, () => game.CentreOf(friend.Id) ?? Ground(friend.Position));
                HoldButton(MouseButton.Right, false);
                Say($"film: mended {before} to {friend.HitPoints} of {friend.MaxHitPoints}, armour {friend.Armour}, frame {Engine.GetProcessFrames()}");
                await Look(0.4, () => game.CentreOf(friend.Id) ?? Ground(friend.Position));
            }
        }
        else if (others.FirstOrDefault(o => world.Battle.TeamOf(o.Owner) != team && world.ArenaHeroOf(o.Owner)?.Line?.Id == "spy") is not { } spy)
            Say("film: no enemy spy in this match");
        else
        {
            for (var frame = 0; frame < 12 * 60; frame++)
            {
                var far = 26 - 20 * MathF.Sin(MathF.PI * frame / (12 * 60));
                _pinned[spy] = (start + ahead * far + side * (4 * MathF.Sin(frame / 60f)), MathF.Atan2(-ahead.Y, -ahead.X));
                LookAt(game, Ground(start + ahead * 16));
                if (frame % 60 == 0)
                    Say($"film: spy at {far:0.0} m, unseen {world.OutOfSight(me, spy)}, frame {Engine.GetProcessFrames()}");
                await Frames(1);
            }
        }
        Say($"film: take {what} to {Engine.GetProcessFrames()}");
    }
}
