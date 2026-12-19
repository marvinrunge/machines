using Godot;
using Machines.Sim.Story;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// Act 1 on rails (MACHINES_STORY=akt1[,<checkpoint>] with MACHINES_MAP=akt1 and MACHINES_STORY_DRIVE=<folder>), through the
// real input as the prologue is. What comes next it reads from the world, so it starts from any checkpoint:
// - the night: Bob put together, out of the pod, the six cells taken one by one, each one far from the night watch (its way
//   keeps clear of it, and it lets go of a cell one comes near), the cells put into the pod, the hangar's console used with
//   both Grunts in the pod, and each Grunt put on the pod's Grunt 2 with the hangar's own cards and buttons; then the dawn
//   waited through.
// - the day: the graveyard's four cores, its fragment and its old computer, the radio mast up the mesa's ramp, the workshop in
//   the pit (an old Grunt mended for each 30 BMU and core it has, then hacked awake), and the stern field: down the way, the
//   guards fought, the download held by the console against the waves, the field's two other finds, and up to the rim.
// Foes that come for the trio or stand near are fought first (the triggers, as in Wired), their wrecks driven over for
// their BMUs, a fallen Grunt put together once nobody shoots. Badly hurt and far from every foe it holds the key of the way
// back and lets the pod mend it. Each beat of the director's is told once with its game second ("story drive: beat ...").
public partial class StoryDriver
{
    // The spot Use is held on and since when; when it last said what Use would take instead.
    private string? _spot;
    private double _spotSince, _spotTold = -1e9;
    private readonly HashSet<string> _act1Beats = [];
    // The cell under way, the graveyard's find under way.
    private string? _cell, _grave;
    // Back to the pod to be mended; the key held since; the workshop left out for want of BMUs; the squad waited for at the rim.
    private bool _healing, _noWorkshop, _regrouped;
    private double _recallSince = -1, _regroupSince = -1, _followAt = -1e9;
    // What the way keeps clear of beside the machines' own room: the nearest of the night watch, by night.
    private (NVector2 At, float Reach)? _shun;

    /// <summary>The beats that fire again and again: not told.</summary>
    private static readonly HashSet<string> Act1Quiet = ["goals", "guards_home", "roamers_home", "night_home", "night_off", "pod_mends", "recall",
        "download", "console_used"];

    /// <summary>
    /// To a place far off over open ground: a leg's allowance of a second and a half a metre again as much and two and a
    /// half minutes (the ways lead round the crater, up the mesa's ridge and down the mine's haul road, half as long again as
    /// the straight line and more). Every half minute it says where it is.
    /// </summary>
    private bool Travel(Game game, Machine hero, string leg, NVector2 goal, float near)
    {
        if (_leg != leg)
        {
            Overdue(leg, double.MaxValue);
            _legFar = NVector2.Distance(hero.Position, goal) * 1.5f + 150;
            _travelTold = Now;
        }
        else if (Now - _travelTold > 30)
        {
            _travelTold = Now;
            Tell(FormattableString.Invariant($"on '{leg}' at {game.World.Time:0} s: L-7 at {hero.Position.X:0},{hero.Position.Y:0} with {hero.HitPoints}/{hero.MaxHitPoints}, {NVector2.Distance(hero.Position, goal):0} m to go"));
        }
        // Wreckage coming down on its way (StorySkyfall): it does what a player who looks up does. In a piece's reach it
        // goes straight out of it; with one about to strike ahead it stands until that is down.
        foreach (var piece in game.World.Story?.Skyfall.Falling ?? [])
        {
            var far = NVector2.Distance(hero.Position, piece.Target);
            if (far < StorySkyfall.Reach + 4)
            {
                var away = far > 0.5f ? (hero.Position - piece.Target) / far : new NVector2(1, 0);
                Steer(game, hero, piece.Target + away * (StorySkyfall.Reach + 12), 2);
                return false;
            }
            if (far < StorySkyfall.Reach + 45)
            {
                Stop(hero);
                return false;
            }
        }
        return Go(game, hero, leg, goal, near);
    }

    private double _travelTold;

    private Game? _act1Game;
    private int _fitTries;

    /// <summary>One frame of act 1.</summary>
    private async Task Act1Leg(Game game, StoryRun story, Machine hero)
    {
        if (!ReferenceEquals(game, _act1Game))
        {
            // A match begun, or begun again from a checkpoint.
            _act1Game = game;
            (_spot, _cell, _grave, _healing, _regrouped, _noWorkshop, _recallSince, _regroupSince) = (null, null, null, false, false, false, -1, -1);
            (_fighting, _inCover, _catchSince) = (false, false, -1);
        }
        if (Game.Me != story.Locator)
        {
            Accompany(game, story, hero);
            return;
        }
        // The open middle (checkpoint 3), by night or by day: act 1's sky runs on by itself (Act1.SkyRate).
        if (story.Director.Has("morning"))
            await Day(game, story, hero);
        else
            await Night(game, story, hero);
    }

    /// <summary>Each beat of the director's told once, with the game second it fired at.</summary>
    private void Act1Beats(Game game, StoryRun story)
    {
        foreach (var (beat, at) in story.Director.Fired)
        {
            if (!Act1Quiet.Contains(beat) && _act1Beats.Add(beat))
                Tell(FormattableString.Invariant($"beat {beat} at {at:0.0} s (BMU {story.Scrap:0}, recruits {game.World.Recruits().Count()})"));
        }
    }

    // ---- the night --------------------------------------------------------------------------------

    private async Task Night(Game game, StoryRun story, Machine hero)
    {
        var world = game.World;
        var flags = story.Flags;
        var dark = !flags.Contains(Act1.PodPower);
        var him = dark ? Act1.NightWatch(world, story).Where(m => !m.IsDead).MinBy(m => NVector2.Distance(m.Position, hero.Position)) : null;
        _shun = him is null ? null : (him.Position, 26);
        float Off(NVector2 at) => him is null ? float.MaxValue : NVector2.Distance(at, him.Position);

        // A Grunt lying down is put together, but not under the night watch's eyes.
        if (Fallen(game, story) is { } fallen && Off(fallen.Position) > 32)
        {
            DropSpot();
            Revive(game, hero, fallen);
            return;
        }
        if (_reviving)
            Hold(KeyMap.Act.Use, _reviving = false);
        if (!flags.Contains(Act1.Out))
        {
            Go(game, hero, "out of the pod", Act1.Pod + new NVector2(0, -30), 3);
            return;
        }
        if (dark)
        {
            var left = Act1.Cells.Where(c => story.Field.Spots.ContainsKey(c.Name)).ToList();
            if (left.Count > 0)
            {
                // The cell under way stays the one while he keeps off it; else the nearest he is far from.
                if (left.All(c => c.Name != _cell) || Off(left.First(c => c.Name == _cell).At) < 45)
                    _cell = left.OrderBy(c => NVector2.Distance(c.At, hero.Position) + (Off(c.At) < 45 ? 1000 - Off(c.At) : 0)).First().Name;
                var cell = left.First(c => c.Name == _cell);
                if (Off(cell.At) < 30 || Off(hero.Position) < 22)
                    KeepOff(game, hero, him!);
                else
                    UseSpot(game, story, hero, cell.Name, cell.At);
            }
            else if (story.Field.Spots.ContainsKey(Act1.PowerSpot))
                UseSpot(game, story, hero, Act1.PowerSpot, Act1.PowerBay);
            else
                Wait(game, hero, "the cells");
            return;
        }
        if (!flags.Contains(Act1.Fitted))
        {
            DropSpotUnless(Act1.HangarSpot);
            if (!story.Field.Spots.ContainsKey(Act1.HangarSpot))
            {
                if (Go(game, hero, "to the hangar's console", Act1.Console, 3))
                    Wait(game, hero, "the hangar's console");
            }
            // The hangar fits out only who stands in the pod.
            else if (story.Seats.Skip(1).Any(seat => world.HeroOf(seat) is { } grunt && !Act1.InPod(grunt.Position)))
                await CallIn(game, story, hero);
            else
                UseSpot(game, story, hero, Act1.HangarSpot, Act1.Console);
            return;
        }
        DropSpot();
        if (Go(game, hero, "in the pod", Act1.Console, 4))
            Wait(game, hero, "the morning");
    }

    /// <summary>Away from the nearest of the night watch to the farthest of the cells' places and the pod's door, until it has moved on.</summary>
    private void KeepOff(Game game, Machine hero, Machine him)
    {
        DropSpot();
        if (NVector2.Distance(hero.Position, him.Position) > 48)
        {
            Wait(game, hero, "the night watch to move on");
            return;
        }
        var away = Act1.Cells.Select(c => c.At).Append(Act1.DoorOutside).OrderByDescending(at => NVector2.Distance(at, him.Position) - 0.5f * NVector2.Distance(at, hero.Position)).First();
        Go(game, hero, "away from the night watch", away, 4);
    }

    /// <summary>At the console, the Grunts told to follow until both stand in the pod; after 150 s those still out are set down in it.</summary>
    private async Task CallIn(Game game, StoryRun story, Machine hero)
    {
        var world = game.World;
        if (Overdue("the Grunts into the pod", 150))
        {
            _legSince = Now;
            if (game.Online)
            {
                Tell("the Grunts did not come into the pod online in 150 s: not set down");
                _stuckOnline++;
                return;
            }
            foreach (var seat in story.Seats.Skip(1))
            {
                if (world.HeroOf(seat) is { } grunt && !Act1.InPod(grunt.Position))
                {
                    Tell(FormattableString.Invariant($"the Grunt of {seat} did not come into the pod (at {grunt.Position.X:0.0},{grunt.Position.Y:0.0}, {grunt.Order.GetType().Name}): set down in it"));
                    _fallbacks++;
                    grunt.Position = Act1.Pod + new NVector2(story.Seats.IndexOf(seat) == 1 ? -4 : 4, -2);
                }
            }
            return;
        }
        if (!Steer(game, hero, Act1.Pod + new NVector2(0, 6), 2))
            return;
        if (Now - _followAt > 20)
        {
            _followAt = Now;
            await Tap(KeyMap.Of(KeyMap.Act.GruntFollow));
        }
    }

    /// <summary>
    /// The pod's hangar on the screen: each Grunt not yet on a chassis above Grunt 1 is put on the bench by its button, the
    /// pod's Grunt 2 picked on the chassis shelf and put on by the plate over the hero, then Done.
    /// </summary>
    private async Task FitOut(Game game, StoryRun story, HangarPage page)
    {
        LetGo();
        _spot = null;
        if (++_fitTries > 3)
            throw new InvalidOperationException("the pod's hangar was opened three times and the Grunts are not fitted out");
        var world = game.World;
        await Wait(1.2);
        if (Find<StoryHangarHost>() is not { } host || !IsInstanceValid(page))
            return;
        await Picture("hangar");
        bool Above(PlayerId seat) => world.Wired?.Heroes.GetValueOrDefault(seat) is { } state && state.Loadout.ChassisEntry.Level >= 2;
        foreach (var seat in story.Seats.Skip(1).Where(seat => !Above(seat)))
        {
            var name = host.Desk.Name(seat);
            if (host.Desk.Seat != seat)
            {
                if (Buttons(host).FirstOrDefault(b => b.Text == name.ToUpperInvariant()) is not { } bench)
                {
                    Tell($"hangar: no button for {name}");
                    continue;
                }
                await Click(Middle(bench));
                await Wait(0.8);
            }
            await Open(page, HangarShelf.Chassis);
            var card = page.Cards.FirstOrDefault(c => c.Good.Item.Kind == WiredKind.Chassis && c.Good.Locked is null && c.Good.Item.Catalogue == "grunt2")
                ?? page.Cards.FirstOrDefault(c => c.Good.Item.Kind == WiredKind.Chassis && c.Good.Locked is null && WiredCatalogue.FindChassis(c.Good.Item.Catalogue) is { Level: >= 2 });
            if (card is null || page.FindChildren("*", "", true, false).OfType<ChassisPlate>().FirstOrDefault(p => p.IsVisibleInTree()) is not { } plate)
            {
                Tell($"hangar: no chassis for {name} on the shelf ({page.Cards.Count} cards){(page.Banner.Length > 0 ? $", it says '{page.Banner}'" : "")}");
                continue;
            }
            await Reveal(card);
            await Move(Middle(card));
            await Wait(0.3);
            await Click(Middle(card));
            await Wait(0.7);
            await Click(Middle(plate));
            await Until(() => !IsInstanceValid(game) || Above(seat), 3);
            if (!IsInstanceValid(game) || !IsInstanceValid(page))
                return;
            Tell($"hangar: {name} on {world.Wired!.Heroes[seat].Loadout.Chassis.Catalogue}{(Above(seat) ? "" : $": not put on{(page.Banner.Length > 0 ? $", it says '{page.Banner}'" : "")}")}");
            await Wait(0.8);
        }
        await Picture("hangar-fitted");
        if (Buttons(host).FirstOrDefault(b => b.Text == Lang.T("Done").ToUpperInvariant()) is { } done)
            await Click(Middle(done));
        await Until(() => !IsInstanceValid(game) || !game.StoryHangarOpen, 4);
        if (IsInstanceValid(game) && game.StoryHangarOpen)
        {
            Tell("hangar: Done did not close it, closed by its key");
            await Tap(KeyMap.Of(KeyMap.Act.Hangar));
            await Until(() => !IsInstanceValid(game) || !game.StoryHangarOpen, 4);
        }
        // Not fitted out and closed: the console is not asked again at once.
        _legSince = Now;
        await Wait(1);
    }

    // ---- the day ----------------------------------------------------------------------------------

    private async Task Day(Game game, StoryRun story, Machine hero)
    {
        var world = game.World;
        var flags = story.Flags;
        var desk = story.Hacks;
        _shun = null;
        if (story.Director.Has("crater_rim"))
        {
            Calm(game, hero);
            Wait(game, hero, "act 2");
            return;
        }
        if (!story.Director.Has("pit_protos") || !story.Director.Has("mast_target") || !story.Director.Has("wreck_guards"))
        {
            Wait(game, hero, "the day's goals");
            return;
        }
        var console = Act1.SternFinds[0].At;
        var foe = game.HackShown ? null : Foe(game, story, hero, _fighting);
        // The download runs only with the Locator by the console: it holds there and shoots from where it stands.
        if (flags.Contains(Act1.Downloading))
        {
            DropSpot();
            if (NVector2.Distance(hero.Position, console) > 16)
            {
                Fire(game, hero, 0, false);
                Go(game, hero, "by the console", console, 8);
            }
            else if (foe is not null)
            {
                Overdue("hold the field", double.MaxValue);
                ShootFrom(game, hero, foe);
            }
            else
            {
                Fire(game, hero, 0, false);
                Wait(game, hero, "the download");
            }
            return;
        }
        var squad = story.Seats.Skip(1).Where(seat => !world.CompanionDown(seat)).Select(world.HeroOf).OfType<Machine>().Concat(world.Recruits())
            .Where(m => !m.IsDead).OrderBy(m => NVector2.Distance(m.Position, hero.Position)).ThenBy(m => m.Id).ToList();
        if (foe is not null)
        {
            DropSpot();
            Hold(KeyMap.Act.Recall, false);
            _recallSince = -1;
            var far = NVector2.Distance(foe.Position, hero.Position);
            if (!_fighting)
            {
                (_fighting, _fightTold) = (true, Now);
                Tell(FormattableString.Invariant($"fight at {world.Time:0} s: {foe.Spec.TypeName}#{foe.Id} {far:0} m off ({foe.Order.GetType().Name}), L-7 {hero.HitPoints}/{hero.MaxHitPoints} at {hero.Position.X:0},{hero.Position.Y:0}, the squad {(squad.Count == 0 ? "down" : string.Join(", ", squad.Select(m => FormattableString.Invariant($"{NVector2.Distance(m.Position, hero.Position):0} m"))))}"));
            }
            else if (Now - _fightTold > 20)
            {
                _fightTold = Now;
                Tell(FormattableString.Invariant($"fighting at {world.Time:0} s: {foe.Spec.TypeName}#{foe.Id} {far:0} m off with {foe.HitPoints}+{foe.Armour}, L-7 {hero.HitPoints}/{hero.MaxHitPoints}, squad {squad.Count} up"));
            }
            if (Overdue("fight", 240))
            {
                Tell(FormattableString.Invariant($"a fight took long: {foe.Spec.TypeName}#{foe.Id} at {foe.Position.X:0},{foe.Position.Y:0} ({foe.Order.GetType().Name}) still stands, L-7 at {hero.Position.X:0},{hero.Position.Y:0} with {hero.HitPoints}/{hero.MaxHitPoints}"));
                _legSince = Now;
            }
            // The Locator is no fighter (36 hit points, one Bolter: a pair of roamers shot it to pieces in a few seconds,
            // twice): it keeps its squad between itself and the foe, some metres behind the one of it nearest the foe,
            // and shoots from there at what comes within its reach. With nobody of its squad up it fights alone.
            if (squad.Count == 0)
            {
                Attack(game, hero, foe);
                return;
            }
            var front = squad.OrderBy(m => NVector2.Distance(m.Position, foe.Position)).ThenBy(m => m.Id).First();
            var behind = front.Position + NVector2.Normalize(front.Position - foe.Position) * 14;
            var off = NVector2.Distance(hero.Position, behind);
            _inCover = off <= (_inCover ? 12 : 4);
            if (_inCover || far < 16)
                ShootFrom(game, hero, foe);
            else
            {
                Fire(game, hero, 0, false);
                Steer(game, hero, behind, 3);
            }
            return;
        }
        if (_fighting)
        {
            _fighting = false;
            Tell(FormattableString.Invariant($"fight over at {world.Time:0} s: L-7 {hero.HitPoints}/{hero.MaxHitPoints}, squad {squad.Count} up, BMU {story.Scrap:0}"));
        }
        Calm(game, hero);
        if (Fallen(game, story) is { } fallen)
        {
            DropSpot();
            Revive(game, hero, fallen);
            return;
        }
        if (_reviving)
            Hold(KeyMap.Act.Use, _reviving = false);
        // A foe's wreck near by is driven over for its BMUs.
        if (world.Debris.Where(d => d.Race != hero.Race && NVector2.Distance(d.Position, hero.Position) < 130)
                .OrderBy(d => NVector2.Distance(d.Position, hero.Position)).ThenBy(d => d.Id).FirstOrDefault() is { } wreck)
        {
            DropSpot();
            Travel(game, hero, "a wreck's BMUs", wreck.Position, 2);
            return;
        }
        if (Mending(game, story, hero) || CatchingUp(game, hero, squad))
            return;

        if (flags.Contains(Act1.WreckDone))
        {
            // The field's other finds while nobody shoots, then up to the rim.
            if (Act1.SternFinds.Skip(1).FirstOrDefault(f => story.Field.Spots.ContainsKey(f.Name)) is { } find)
                UseSpot(game, story, hero, find.Name, find.At);
            else
            {
                DropSpot();
                Travel(game, hero, "to the crater's rim", Act1.RimView, 6);
            }
            return;
        }

        // A run begun at the rim's checkpoint goes down the way at once: the open ground's goals lie behind it (the world
        // of a checkpoint has them again, and the driver went back across the whole plain for them).
        var down = story.Options.Checkpoint >= 4;
        // The graveyard: its cores, its fragment, its old computer, the nearest first.
        var finds = Act1.GraveWrecks.Where(w => story.Field.Spots.ContainsKey(w.Name)).Select(w => (w.Name, w.At, Hack: false)).ToList();
        if (story.Field.Spots.ContainsKey(Act1.FragmentSpot))
            finds.Add((Act1.FragmentSpot, Act1.OldLocator, false));
        if (!desk.Done.Contains(Act1.ComputerTarget) && desk.Find(Act1.ComputerTarget, world.Deck) is not null)
            finds.Add((Act1.ComputerTarget, Act1.GraveComputerPanel, true));
        if (finds.Count > 0 && !down)
        {
            if (finds.All(f => f.Name != _grave))
                _grave = finds.OrderBy(f => NVector2.Distance(f.At, hero.Position)).First().Name;
            var next = finds.First(f => f.Name == _grave);
            if (next.Hack)
                await FieldHack(game, story, hero, next.Name);
            else
                UseSpot(game, story, hero, next.Name, next.At);
            return;
        }
        if (!down && !flags.Contains(Act1.MastDone) && !desk.Done.Contains(Act1.MastTarget) && desk.Find(Act1.MastTarget, world.Deck) is not null)
        {
            await FieldHack(game, story, hero, Act1.MastTarget);
            return;
        }
        if (!down && await AtTheWorkshop(game, story, hero))
            return;

        // The wreck: the squad together at the top of the way, down it, and the download begun at the console.
        if (!_regrouped && NVector2.Distance(hero.Position, Act1.WayTop) < 14)
        {
            var apart = story.Seats.Skip(1).Select(world.HeroOf).OfType<Machine>().Concat(world.Recruits())
                .Where(m => !m.IsDead && NVector2.Distance(m.Position, hero.Position) > 45).ToList();
            if (_regroupSince < 0)
                _regroupSince = Now;
            if (apart.Count > 0 && Now - _regroupSince < 60)
            {
                Wait(game, hero, "the squad at the top of the way");
                return;
            }
            _regrouped = true;
            Tell(FormattableString.Invariant($"down the way at {world.Time:0} s with {hero.HitPoints}/{hero.MaxHitPoints}, BMU {story.Scrap:0}, recruits {world.Recruits().Count()}{(apart.Count > 0 ? $", {apart.Count} still behind" : "")}"));
        }
        if (story.Field.Spots.ContainsKey(Act1.BlueprintSpot))
            UseSpot(game, story, hero, Act1.BlueprintSpot, console);
        else
            Wait(game, hero, "the stern's console");
    }

    /// <summary>
    /// The workshop, once (after the graveyard and the mast): each old Grunt mended there is hacked awake, and one more is
    /// mended while the trio has 30 BMU and a core; with too few BMUs for the first the nearest roamer is hunted for its
    /// wreck. True while there is something to do there.
    /// </summary>
    private async Task<bool> AtTheWorkshop(Game game, StoryRun story, Machine hero)
    {
        var world = game.World;
        var done = story.Flags.Contains(Act1.WorkshopDone);
        if (_noWorkshop || done && NVector2.Distance(hero.Position, Act1.Workshop) > 80)
            return false;
        if (Act1.Stands.FirstOrDefault(s => !story.Hacks.Done.Contains(s.Name) && story.Hacks.Find(s.Name, world.Deck) is not null) is { } mended)
        {
            await FieldHack(game, story, hero, mended.Name);
            return true;
        }
        var cores = StoryUses.Unused(story, Act1.Core).Any();
        if (Act1.Stands.FirstOrDefault(s => story.Field.Spots.ContainsKey(s.Spot)) is not { } stand || !cores)
        {
            if (!done)
            {
                _noWorkshop = true;
                Tell($"the workshop left out: {(cores ? "no old Grunt to mend" : "no core")}");
            }
            return false;
        }
        if (story.Scrap >= Act1.ProtoMendBmu)
        {
            // A Grunt must lend a hand: told to follow until one stands by.
            var by = story.Seats.Skip(1).Any(seat => !world.CompanionDown(seat) && world.HeroOf(seat) is { } grunt
                && NVector2.Distance(grunt.Position, stand.At) <= StoryField.GruntReach);
            if (!by && NVector2.Distance(hero.Position, stand.Panel) < 6 && Now - _followAt > 15)
            {
                _followAt = Now;
                await Tap(KeyMap.Of(KeyMap.Act.GruntFollow));
            }
            UseSpot(game, story, hero, stand.Spot, stand.At, stand.Panel, by);
            return true;
        }
        if (done)
            return false;
        var roamer = Act1.Roamers.SelectMany(r => story.Director.Of(world, r.Role)).Where(m => !m.IsDead)
            .OrderBy(m => NVector2.Distance(m.Position, hero.Position)).ThenBy(m => m.Id).FirstOrDefault();
        if (roamer is null)
        {
            _noWorkshop = true;
            Tell(FormattableString.Invariant($"the workshop left out: {story.Scrap:0} BMU and no roamer left to take more from"));
            return false;
        }
        // Its place taken by the 48 m, so the way is not found anew each frame while it drives its round.
        DropSpot();
        Travel(game, hero, "hunt a roamer for its BMUs", new NVector2(MathF.Round(roamer.Position.X / 48) * 48, MathF.Round(roamer.Position.Y / 48) * 48), 30);
        return true;
    }

    /// <summary>A hack on open ground: to its place over the field, then the hack as on the decks.</summary>
    private async Task FieldHack(Game game, StoryRun story, Machine hero, string target)
    {
        DropSpot();
        var at = story.Hacks.Find(target, game.World.Deck)!.Value.Position;
        if (game.HackBoardShown is null && NVector2.Distance(hero.Position, at) > 40)
        {
            Travel(game, hero, "to " + target, at, 30);
            return;
        }
        // The hack's own leg from close by; its allowance as a deck's.
        await Hack(game, story, hero, target);
    }

    /// <summary>
    /// The foe to fight now: the nearest armed machine of the ship's that the director does not hold and that comes for
    /// one of the trio, within 150 m; one that does not (a guard on its round that has not seen them) only within the
    /// reach of the Locator's own guns, and fifteen metres beyond while a fight is on, so that one walking along the edge
    /// does not begin and end a fight every other second. (At 75 m for any of them the trio stood for two minutes and more
    /// at the stern field's edge before guards that walked by at 55 to 75 m and never saw it, nobody firing.)
    /// </summary>
    private static Machine? Foe(Game game, StoryRun story, Machine hero, bool fighting)
    {
        var world = game.World;
        var reach = game.GunsOf(hero).Where(g => g.Weapon is not null).Select(g => g.Weapon!.Spec.Range).DefaultIfEmpty(0).Max() + (fighting ? 15 : 0);
        return world.Machines.Where(m => !m.IsDead && m.Weapons.Count > 0 && world.AreEnemies(hero.Race, m.Race) && !world.HeldByStory(m.Id))
            .Select(m => (Machine: m, Far: NVector2.Distance(m.Position, hero.Position)))
            .Where(f => f.Far <= (f.Machine.Order is AttackOrder ? 150 : reach))
            .OrderBy(f => f.Far).ThenBy(f => f.Machine.Id).Select(f => f.Machine).FirstOrDefault();
    }

    // Whether a fight is on (told as it begins and ends) and the Locator in its cover behind the squad; the wait for the
    // squad since when, and when the last one ended.
    private bool _fighting, _inCover;
    private double _catchSince = -1, _caughtUpAt = -1e9, _fightTold;

    /// <summary>
    /// The Locator sprints and its squad does not: with the nearest of it more than 45 m behind it waits for it, for half a
    /// minute at most, and not again within twenty seconds.
    /// </summary>
    private bool CatchingUp(Game game, Machine hero, List<Machine> squad)
    {
        if (squad.Count == 0 || NVector2.Distance(squad[0].Position, hero.Position) <= (_catchSince < 0 ? 45 : 18) || Now - _caughtUpAt < 20)
        {
            if (_catchSince >= 0)
                (_catchSince, _caughtUpAt) = (-1, Now);
            return false;
        }
        if (_catchSince < 0)
            _catchSince = Now;
        if (Now - _catchSince > 30)
        {
            (_catchSince, _caughtUpAt) = (-1, Now);
            return false;
        }
        DropSpot();
        Wait(game, hero, "the squad to catch up");
        return true;
    }

    /// <summary>The triggers let go once nobody is fought.</summary>
    private void Calm(Game game, Machine hero) => Fire(game, hero, 0, false);

    /// <summary>A foe shot at from where the hero stands (the download holds it by the console).</summary>
    private void ShootFrom(Game game, Machine hero, Machine target)
    {
        var guns = game.GunsOf(hero).Where(g => g.Weapon is not null).ToList();
        var reach = guns.Count > 0 ? guns.Max(g => g.Weapon!.Spec.Range) : 0;
        var distance = NVector2.Distance(hero.Position, target.Position);
        var leading = false;
        var centre = game.CentreOf(target.Id);
        if (centre is { } middle)
            centre = Lead(game, hero, target, middle, distance, out leading);
        Stop(hero);
        TurnHull(hero, Heading(hero.Position, target.Position));
        if (centre is { } aim)
            LookAt(game, aim);
        Fire(game, hero, distance, Sighted(game, leading, distance <= reach));
    }

    /// <summary>
    /// Under half its hit points (nothing gives them back but the pod), with BMUs to pay and no foe near, the Locator holds
    /// the key of the way back and stands in the pod until it is whole or the BMUs are spent. True while it does.
    /// </summary>
    private bool Mending(Game game, StoryRun story, Machine hero)
    {
        var world = game.World;
        var share = (float)hero.HitPoints / hero.MaxHitPoints;
        if (_healing && (share >= 0.98f || story.Scrap < 1))
        {
            _healing = false;
            Tell(FormattableString.Invariant($"mended in the pod to {hero.HitPoints}/{hero.MaxHitPoints}, BMU {story.Scrap:0}"));
        }
        else if (!_healing && share < 0.5f && story.Scrap >= 8 && story.Flags.Contains(Act1.PodPower))
        {
            _healing = true;
            Tell(FormattableString.Invariant($"hurt ({hero.HitPoints}/{hero.MaxHitPoints}) at {hero.Position.X:0},{hero.Position.Y:0}: back to the pod to be mended, BMU {story.Scrap:0}"));
        }
        if (!_healing)
        {
            Hold(KeyMap.Act.Recall, false);
            _recallSince = -1;
            return false;
        }
        DropSpot();
        if (NVector2.Distance(hero.Position, Act1.Pod) < 70)
        {
            Hold(KeyMap.Act.Recall, false);
            _recallSince = -1;
            if (Act1.InPod(hero.Position) && NVector2.Distance(hero.Position, Act1.Pod) < 9)
                Wait(game, hero, "the pod's mending");
            else
                Go(game, hero, "into the pod", Act1.Pod + new NVector2(0, 4), 3);
            return true;
        }
        if (Act1.WhyNoRecall(world, story) is { } why)
        {
            Tell($"the way back is shut ({why}): on without the pod's mending");
            Hold(KeyMap.Act.Recall, false);
            (_healing, _recallSince) = (false, -1);
            return false;
        }
        Overdue("the way back to the pod", double.MaxValue);
        Stop(hero);
        // The key pressed anew when the call did not come within its seconds and two more.
        if (_recallSince >= 0 && Now - _recallSince > Act1.RecallSeconds + 2)
        {
            Hold(KeyMap.Act.Recall, false);
            _recallSince = -1;
        }
        else if (_recallSince < 0)
        {
            _recallSince = Now;
            Hold(KeyMap.Act.Recall, true);
        }
        return true;
    }

    // ---- Use on open ground -----------------------------------------------------------------------

    /// <summary>
    /// To a spot of the field and Use held on it until it is gone: pressed only once the world would take the spot for it
    /// (the key acts on what is in reach as it goes down), let go and pressed anew when it took three seconds longer than
    /// the spot asks. What Use would take instead is said every ten seconds. <paramref name="from"/> is where to stand, if
    /// not at the spot; with <paramref name="hold"/> false it only goes there.
    /// </summary>
    private void UseSpot(Game game, StoryRun story, Machine hero, string spot, NVector2 at, NVector2? from = null, bool hold = true)
    {
        var world = game.World;
        if (!Travel(game, hero, "use " + spot, from ?? at, from is null ? 3 : 1.5f) || !hold)
        {
            DropSpot();
            return;
        }
        _legSince = Now;
        Look(game, Heading(hero.Position, at), -0.2f);
        var want = StoryField.Target + spot;
        if (_spot is not null)
        {
            // Held on the spot, or on what Use took first (a hurt Grunt standing by is mended before a spot is used).
            if (Now - _spotSince > (_spot == want ? (story.Field.Spots.GetValueOrDefault(spot)?.Seconds ?? 3) + 3 : 8))
                DropSpot();
            return;
        }
        var offered = world.StoryUseTarget(Game.Me);
        if (offered != want && Now - _spotTold > 10)
        {
            _spotTold = Now;
            Tell(FormattableString.Invariant($"at {spot} ({NVector2.Distance(hero.Position, at):0.0} m) Use takes {offered ?? "nothing"} first, BMU {story.Scrap:0}"));
        }
        if (offered is null)
            return;
        (_spot, _spotSince) = (offered, Now);
        Hold(KeyMap.Act.Use, true);
    }

    private void DropSpot()
    {
        if (_spot is null)
            return;
        _spot = null;
        Hold(KeyMap.Act.Use, false);
    }

    private void DropSpotUnless(string spot)
    {
        if (_spot != StoryField.Target + spot)
            DropSpot();
    }
}
