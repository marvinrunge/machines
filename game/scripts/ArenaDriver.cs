using Godot;
using Machines.Import.Model;
using Machines.Sim.Ai;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

/// <summary>
/// For automated checks of a whole arena in the real game, through the real input: MACHINES_ARENA_DRIVE=&lt;folder&gt;[,&lt;option&gt;...]
/// goes from the main menu to the arena's page and its rules, starts the match and plays the hero with held keys and buttons as
/// the arena's bot would, as <see cref="BattleDriver"/> does in a battle; its first deal is done by clicks in the shop, later
/// ones are sent as commands. It prints "drive: ..." lines with the checksum every 100 ticks, and writes its pictures to the
/// folder. Over a recording (MACHINES_REPLAY) it prints the same tick lines and nothing else. Options:
/// <list type="bullet">
/// <item><c>map=&lt;scenario&gt;</c>, <c>bots=easy|normal|hard</c>, <c>machine=&lt;chassis&gt;</c>: else the page's;</item>
/// <item><c>view=first|chase</c>: from where it plays (chase); a picture of the other is taken once;</item>
/// <item><c>tour</c>: goes to a point and to the boss itself, so that both are pictured;</item>
/// <item><c>speed=&lt;n&gt;</c>: once the pictures of play are taken, or ten minutes in, the match runs that many times as fast;</item>
/// <item><c>stop=&lt;seconds&gt;</c>: ends after that much of the match;</item>
/// <item><c>skills</c>: before anything else, chooses the upgrades due and uses the three abilities one after the other on the ground ahead, each pictured while aimed and after;</item>
/// <item><c>online</c>: the arena of the multiplayer page's room (MACHINES_MP) instead of the menu's.</item>
/// </list>
/// Arena is the remake's own addition.
/// </summary>
public partial class ArenaDriver(string folder, IReadOnlyDictionary<string, string> set)
    : WiredDriver(folder, new Plan("Driver", int.MaxValue, null, 0, new HashSet<string> { "all" }, "menu", "squad"))
{
    private static readonly string[] OfPlay = ["lane", "tower", "point", "boss", "shop", "down", "level"];

    private static bool _driving;

    private readonly HashSet<string> _taken = [];
    private BattleBot _brain = null!;
    private Game? _game;
    private int? _building;
    private bool _recall, _dealt, _viewed, _shown;
    private int _skill = -1, _choice = -1;
    private readonly List<(float At, string Name)> _shots = [];
    private double _downSince = -1, _levelAt = -1, _overSince = -1;

    /// <summary>Comes along if the switch says so, from the first screen on; it outlives every change of scene.</summary>
    public static new void Attend(SceneTree tree)
    {
        if (_driving || System.Environment.GetEnvironmentVariable("MACHINES_ARENA_DRIVE") is not { Length: > 0 } drive)
            return;
        _driving = true;
        var words = drive.Split(',');
        var set = words.Skip(1).Select(w => w.Split('=', 2)).ToDictionary(w => w[0].Trim().ToLowerInvariant(), w => w.Length > 1 ? w[1].Trim() : "");
        tree.Root.CallDeferred(Node.MethodName.AddChild, new ArenaDriver(words[0], set));
    }

    private float Number(string key, float otherwise) =>
        set.TryGetValue(key, out var text) && float.TryParse(text, System.Globalization.CultureInfo.InvariantCulture, out var value) ? value : otherwise;

    public override async void _Ready()
    {
        ProcessMode = ProcessModeEnum.Always;
        System.IO.Directory.CreateDirectory(Folder);
        try
        {
            var watch = System.Environment.GetEnvironmentVariable("MACHINES_REPLAY") is { Length: > 0 };
            if (watch && Scene is not Game)
            {
                await Until(() => Find<MainMenuPage>(), 300);
                await Wait(1);
                if (FilesPage.OpenReplay(GetTree(), System.Environment.GetEnvironmentVariable("MACHINES_REPLAY")!) is { } error)
                    throw new InvalidOperationException($"the recording does not open: {error}");
            }
            if (!watch && !set.ContainsKey("online") && Scene is not Game && System.Environment.GetEnvironmentVariable("MACHINES_ARENA") is null)
                await Menus();
            if (await Fight(watch) && !watch)
                await End();
        }
        catch (Exception exception)
        {
            Say($"failed: {exception}");
        }
        Say("over");
        GetTree().Quit();
    }

    // ---- the way in -------------------------------------------------------------------------------

    private async Task<bool> PressButton(string text, double seconds = 20)
    {
        await Until(() => !MenuTransition.Playing, 30);
        var name = Lang.T(text).ToUpperInvariant();
        if (await Until(() => GetTree().Root.FindChildren("*", "", true, false).OfType<ChipButton>().FirstOrDefault(b => b.IsVisibleInTree() && (b.Text.ToUpperInvariant() == name || b.Text.StartsWith(name + " ", StringComparison.Ordinal))), seconds) is not { } button)
        {
            Say($"no button '{text}'");
            return false;
        }
        await Click(Middle(button));
        return true;
    }

    private async Task Menus()
    {
        await Until(() => Find<MainMenuPage>(), 120);
        await Wait(2);
        await PressButton("Single Player");
        await Until(() => !MenuTransition.Playing, 30);
        await Wait(1);
        await Picture("menu");
        await PressButton("Arena");
        var page = await Until(() => Find<HangarPage>(), 60) ?? throw new InvalidOperationException("no arena page came");
        await Wait(2.5);
        await Picture("arena");
        if (set.TryGetValue("machine", out var chassis) && page.Cards.FirstOrDefault(c => c.Good.Item.Catalogue == chassis) is { } card)
        {
            await Reveal(card);
            await Click(Middle(card));
            await Wait(2);
            await Picture("arena-machine");
        }
        var choices = page.FindChildren("*", "", true, false).OfType<ChipChoice>().Where(c => c.Name != "Weapons").ToList();
        if (set.TryGetValue("map", out var map) && choices.Count > 0)
            await Step(choices[0], ArenaPage.MapName(map));
        if (set.TryGetValue("bots", out var bots) && Enum.TryParse<ArenaBots>(bots, true, out var strength) && choices.Count > 1)
            await Step(choices[1], ArenaPage.BotsName(strength));
        if (await PressButton("The rules"))
        {
            await Wait(2);
            await Picture("rules");
            await PressButton("Back");
            await Wait(2);
        }
        await PressButton("Into the arena");
        await Wait(1.2);
        await Picture("loading");
    }

    // ---- the match --------------------------------------------------------------------------------

    private async Task<bool> Fight(bool watch)
    {
        if (await Until(() => Scene is Game found && found.IsNodeReady() && found.World.Arena is not null ? found : null, 600) is not { } game)
        {
            Say("no arena came");
            return false;
        }
        Bind(game, watch);
        await Until(() => !IsInstanceValid(game) || !game.Warming && !game.Hidden && game.World.Tick > 0, 180);
        while (true)
        {
            await Frames(1);
            if (!IsInstanceValid(game) || Scene != game)
            {
                LetGo();
                if (await Until(() => Scene is Game found && found.IsNodeReady() && found.World.Arena is not null ? found : null, 60) is not { } again)
                    return false;
                Say($"the match scene was loaded again: driving on as player {Game.Me}");
                Bind(game = again, watch);
                await Until(() => !IsInstanceValid(game) || !game.Warming && !game.Hidden && game.World.Tick > 0, 180);
                continue;
            }
            await Pictures();
            var world = game.World;
            if (ArenaEndScreen.Current is not null)
            {
                Engine.TimeScale = 1;
                LetGo();
                return true;
            }
            if (watch)
            {
                Engine.TimeScale = Number("speed", 1);
                if (world.Battle!.Over)
                    return true;
                continue;
            }
            await Moments(game);
            foreach (var shot in _shots.Where(s => s.At <= world.Time).ToList())
            {
                _shots.Remove(shot);
                await Picture(shot.Name);
            }
            if (set.ContainsKey("stop") && world.Time > Number("stop", 0))
                return false;
            if (!world.Battle!.Over && (OfPlay.All(_taken.Contains) || world.Time > 600))
                Engine.TimeScale = Number("speed", 1);
            if (world.Battle!.Over || game.MatchOver || game.MenuShown is not null || game.HeroDown || world.HeroOf(Game.Me) is null)
            {
                LetGo();
                continue;
            }
            if (game.Driven is null)
            {
                LetGo();
                await GetIn(game);
                continue;
            }
            if (!_viewed)
            {
                _viewed = true;
                if (game.ChaseView != (set.GetValueOrDefault("view", "chase") == "chase"))
                    await Tap(KeyMap.Of(KeyMap.Act.ChaseView));
            }
            if (world.Battle.InOpening(world.Time))
            {
                Idle(game);
                continue;
            }
            await Pilot(game);
        }
    }

    private void Bind(Game game, bool watch)
    {
        _game = game;
        LetGo();
        if (!watch)
            _brain = new BattleBot(game.World, Game.Me, _orders.Add);
        (_thinkAt, _target, _place, _dash, _ability, _special, _building, _recall) = (0, null, null, null, null, null, null, false);
        _byCommand.Clear();
        _way = [];
        game.Ticked += () => Ticked(game);
        Say($"arena on {MatchRequest.Current.Scenario}: player {Game.Me}, heroes " +
            string.Join("; ", game.World.Battle!.Options.Heroes.Select(h => $"{h.Race} {h.Name} {h.Chassis}{(h.Bot ? " (bot)" : "")}")));
    }

    private void Ticked(Game game)
    {
        var world = game.World;
        var arena = world.Arena!;
        if (world.Tick % 100 == 0 && !world.Battle!.Over)
        {
            var me = arena.Heroes[Game.Me];
            Say($"tick {world.Tick} checksum {world.Checksum():x16} wave {arena.Wave} troops {arena.Troops.Count} level {me.Level} " +
                $"cores {arena.Core(0).Building.HitPoints}/{arena.Core(1).Building.HitPoints}");
        }
        foreach (var e in world.Events)
        {
            if (e.Kind is GameEventKind.ArenaBuildingFell or GameEventKind.ArenaPointTaken or GameEventKind.ArenaBossCame or GameEventKind.ArenaBossFell or GameEventKind.BattleHeroKilled
                or GameEventKind.BattleEnded || e.Kind is GameEventKind.ArenaLevelUp or GameEventKind.ArenaRecall && e.Player == Game.Me)
                Say($"tick {world.Tick}: {e.Kind} {e.Detail} {e.Other}");
            if (e.Kind is GameEventKind.ArenaBossBurst or GameEventKind.ArenaBossAway or GameEventKind.ArenaBossAttacks)
                Say($"tick {world.Tick}: {e.Kind} {e.Detail}");
            // "boss": pictures of each of its attacks, as its ground is marked and as it is struck, and of a burst.
            if (set.ContainsKey("boss") && world.HeroOf(Game.Me) is { } fighter && NVector2.Distance(fighter.Position, e.Position) < 42 && e.Kind is GameEventKind.ArenaBossAttacks or GameEventKind.ArenaBossBurst && _taken.Add($"attack-{e.Detail}"))
            {
                var warns = arena.Fight is { AttackUntil: var until } && e.Kind == GameEventKind.ArenaBossAttacks ? until - world.Time : 0;
                _shots.Add((world.Time + warns * 0.6f, $"{e.Detail}-marked"));
                _shots.Add((world.Time + warns + 0.15f, $"{e.Detail}-struck"));
                _shots.Add((world.Time + warns + 1.2f, $"{e.Detail}-after"));
            }
            if (e.Kind is GameEventKind.ArenaLevelUp && e.Player == Game.Me && e.Detail is "4" or "5" or "6")
                _levelAt = Now;
            if (e.Kind == GameEventKind.ArenaBuildingFell && _taken.Add($"fell-{e.Detail}"))
                Queue("fell", $"fell-{e.Detail?.Replace(':', '-')}");
            if (e.Kind == GameEventKind.ArenaPointTaken && _taken.Add("taken"))
                Queue("taken", "point-taken");
        }
    }

    private async Task Once(string moment)
    {
        if (_taken.Add(moment))
            await Picture(moment);
    }

    private async Task Moments(Game game)
    {
        var world = game.World;
        var arena = world.Arena!;
        if (world.Battle!.InOpening(world.Time) && world.Time > 2)
            await Once("opening");
        _overSince = world.Battle.Over ? _overSince < 0 ? Now : _overSince : -1;
        if (_overSince >= 0 && Now - _overSince > 1.2)
            await Once("ended");
        _downSince = game.HeroDown && !world.Battle.Over ? _downSince < 0 ? Now : _downSince : -1;
        if (_downSince >= 0 && Now - _downSince > 2)
            await Once("down");
        if (_levelAt > 0 && Now - _levelAt > 0.6)
        {
            _levelAt = -1;
            await Once("level");
        }
        if (game.Driven is not { } hero || world.Battle.Over || game.HangarShown is not null)
            return;
        bool Near(NVector2 at, float metres) => NVector2.Distance(at, hero.Position) < metres;
        var own = world.Battle.TeamOf(Game.Me);
        var firing = game.CrosshairSight == Crosshair.Sight.Enemy;
        if (arena.Troops.Count(t => t.Team == own && Near(t.Machine.Position, 45)) >= 2 && arena.Troops.Count(t => t.Team != own && Near(t.Machine.Position, 60)) >= 2 && firing)
        {
            var before = _taken.Contains("lane");
            await Once("lane");
            if (!before)
            {
                // The same moment from the other place to look from, and with the radar of every other mode.
                await Tap(KeyMap.Of(KeyMap.Act.ChaseView));
                await Tap(KeyMap.Of(KeyMap.Act.ArenaMap));
                await Wait(0.8);
                await Picture("lane-other");
                await Tap(KeyMap.Of(KeyMap.Act.ChaseView));
                await Tap(KeyMap.Of(KeyMap.Act.ArenaMap));
            }
        }
        if (_building is { } id && firing && world.Find<Construction>(id) is { } building && Near(building.Position, 80))
            await Once("tower");
        if (arena.Points.FirstOrDefault(p => Near(p.Place.Position, p.Place.Radius)) is { Taking: >= 0 } point && MathF.Abs(point.Held) is > 0.2f and < 0.9f)
            await Once("point");
        if (world.Find<Machine>(arena.Boss ?? -1) is { IsDead: false } boss && Near(boss.Position, 60) && firing && boss.HitPoints < boss.MaxHitPoints)
            await Once("boss");
        // The sign on the Gorilla's back while it glows, from behind; and the Bumblebee's ball while it grows.
        if (set.ContainsKey("boss") && arena.Fight is { } fight && world.Find<Machine>(fight.Id) is { IsDead: false } giant && Near(giant.Position, 42) && firing)
        {
            if (fight.CoreGlows(world.Time) && GameWorld.BossSide(giant, hero.Position) < 0 && world.Time > fight.CoreFrom + 0.4f)
                await Once(fight.CoreLoad > 0.4f ? "core-loaded" : "core-glows");
            if (fight.BallCharges(world.Time) && !fight.BallLaid && world.Time > fight.BallFrom + 0.6f)
                await Once("ball-charges");
        }
        if (world.Time > 300 && arena.Troops.Count > 14)
            await Once("middle");
    }

    // ---- the hands --------------------------------------------------------------------------------

    private async Task Pilot(Game game)
    {
        var world = game.World;
        var hero = game.Driven!;
        if ((set.ContainsKey("skills") || set.ContainsKey("film")) && !_shown && !world.Battle!.InOpening(world.Time))
        {
            if (world.ArenaHeroOf(Game.Me) is not { } grown || ArenaLines.StageAt(grown.Level) > grown.Stage)
                return;
            _shown = true;
            if (!set.ContainsKey("film"))
                await ShowSkills(game, grown);
            else
            {
                await Film(game, grown);
                GetTree().Quit();
            }
            return;
        }
        if (world.Tick >= _thinkAt)
            Think(world, hero);
        if (_choice >= 0)
        {
            await Once($"choice-{world.ArenaHeroOf(Game.Me)?.ChoiceDue}");
            await Tap(KeyMap.Of(_choice == 0 ? KeyMap.Act.Choice1 : KeyMap.Act.Choice2));
            _choice = -1;
            return;
        }
        if (_skill >= 0)
        {
            var used = world.ArenaHeroOf(Game.Me)!.Skill(_skill).Id;
            var key = KeyMap.Of(SkillKey(_skill));
            _skill = -1;
            HoldKey(key, true);
            await Wait(0.25);
            await Once($"aim-{used}");
            HoldKey(key, false);
            await Wait(0.3);
            await Once($"use-{used}");
            return;
        }
        if (_dash is { } dash)
        {
            _dash = null;
            await Dash(game, dash.Way, dash.Why);
            return;
        }
        if (_ability is { } ability)
        {
            _ability = null;
            await UseAbility(game, hero, ability.Slot, ability.Aim);
            return;
        }
        if (_byCommand.Count > 0)
        {
            if (!_dealt)
            {
                _dealt = true;
                _byCommand.Clear();
                await Shop(game);
                return;
            }
            ByCommand(game);
        }
        if (_recall)
        {
            _recall = false;
            Stop(hero);
            Fire(game, hero, 0, false);
            await Tap(KeyMap.Of(KeyMap.Act.ArenaRecall));
            await Wait(1);
            await Once("recall");
            await Wait(5.5);
            return;
        }
        if (_target is { } id && world.Find<Machine>(id) is { IsDead: false } target)
            Attack(game, hero, target);
        else if (_building is { } what && world.Find<Construction>(what) is { IsDead: false } building)
            Storm(game, hero, building);
        else if (_place is { } place)
        {
            Fire(game, hero, 0, false);
            GoTo(game, hero, place, 2);
        }
        else
            Idle(game);
    }

    /// <summary>A building under fire: into reach, the view on it, the triggers held once the gun rests on it.</summary>
    private void Storm(Game game, Machine hero, Construction building)
    {
        var reach = game.GunsOf(hero).Where(g => g.Weapon is not null).Select(g => g.Weapon!.Spec.Range).DefaultIfEmpty(0).Max();
        var distance = NVector2.Distance(hero.Position, building.Position);
        if (distance > reach * 0.8f)
        {
            Fire(game, hero, 0, false);
            GoTo(game, hero, building.Position, 4);
            return;
        }
        Stop(hero);
        TurnHull(hero, Heading(hero.Position, building.Position));
        if (game.CentreOf(building.Id) is { } centre)
            LookAt(game, centre);
        Fire(game, hero, distance, game.CrosshairSight == Crosshair.Sight.Enemy);
    }

    /// <summary>The bot's look at the world, its commands caught and kept as what the driver is to do.</summary>
    private void Think(GameWorld world, Machine hero)
    {
        _thinkAt = world.Tick + BattleBot.ThinkEvery;
        _orders.Clear();
        _brain.Think();
        (_target, _place, _building) = (null, null, null);
        foreach (var order in _orders)
        {
            switch (order)
            {
                case AttackCommand attack when world.Find<Construction>(attack.Target) is not null:
                    _building = attack.Target;
                    break;
                case AttackCommand attack:
                    _target = attack.Target;
                    break;
                case MoveCommand move:
                    _place = move.Target;
                    break;
                case WiredDashCommand dash:
                    _dash = (dash.Direction, "the bot's");
                    break;
                case WiredAbilityCommand ability:
                    _ability = (ability.Slot, ability.Aim);
                    break;
                case WiredRecallCommand:
                    _recall = true;
                    break;
                case ArenaSkillCommand skill:
                    _skill = skill.Slot;
                    break;
                case ArenaChoiceCommand choice:
                    _choice = choice.Choice;
                    break;
                case WiredBuyCommand or WiredSellCommand or WiredUpgradeCommand:
                    _byCommand.Add(order);
                    break;
            }
        }
        if (!set.ContainsKey("tour") || _target is not null || hero.HitPoints < hero.MaxHitPoints * 0.45f)
            return;
        var arena = world.Arena!;
        if ((set.ContainsKey("boss") || !_taken.Contains("boss")) && world.Find<Machine>(arena.Boss ?? -1) is { IsDead: false } boss)
        {
            if (NVector2.Distance(boss.Position, hero.Position) < 55)
                _target = boss.Id;
            else
                (_place, _building) = (boss.Position, null);
        }
        else if (!_taken.Contains("point") && _taken.Contains("lane"))
            (_place, _building) = (arena.Points[0].Place.Position, null);
    }

    private static KeyMap.Act SkillKey(int slot) => slot switch { 0 => KeyMap.Act.Ability1, 1 => KeyMap.Act.Ability2, _ => KeyMap.Act.Special };

    /// <summary>The choices due and the three abilities, one after the other, by their keys, with pictures of each.</summary>
    private async Task ShowSkills(Game game, ArenaHero hero)
    {
        Say($"skills of {hero.Line?.Id} at stage {hero.Stage}, size {game.Driven?.Size}");
        await Wait(1);
        await Picture("skills-start");
        for (var due = 0; due < 2 && hero.ChoiceDue > 0; due++)
        {
            await Tap(KeyMap.Of(due == 0 ? KeyMap.Act.Choice1 : KeyMap.Act.Choice2));
            await Wait(0.4);
        }
        Say($"chosen: {string.Join(",", hero.Choices)}");
        for (var slot = 0; slot < 3; slot++)
        {
            var id = hero.Skill(slot).Id;
            HoldKey(KeyMap.Of(SkillKey(slot)), true);
            await Wait(0.5);
            await Picture($"skill-{id}-aim");
            HoldKey(KeyMap.Of(SkillKey(slot)), false);
            for (var after = 0; after < 4; after++)
            {
                await Wait(0.45);
                await Picture($"skill-{id}-{after}");
            }
            Say($"skill {id}: ready at {hero.ReadyAt[slot]:0.0}, now {game.World.Time:0.0}");
            await Until(() => game.World.WhyNoSkill(game.World.Wired!.Heroes[Game.Me], Math.Min(slot + 1, 2)) != "not now" ? this : null, 6);
            await Wait(1.5);
        }
    }

    /// <summary>The shop as a player uses it: its key, a card's strip clicked, a look at every shelf, and out again.</summary>
    private async Task Shop(Game game)
    {
        LetGo();
        await Tap(KeyMap.Of(KeyMap.Act.Hangar));
        if (await Until(() => game.HangarShown, 10) is not { } page)
        {
            Say("the shop did not open");
            return;
        }
        await Wait(2);
        await Picture("shop");
        _taken.Add("shop");
        var bank = page.Desk.Bank;
        var bought = await Deal(page, HangarShelf.Modules, card => card.Good.Price is > 0 and var price && price <= bank, strip: true);
        await Wait(1);
        Say($"shop: dealt {bought}, {bank} before, {page.Desk.Bank} after{(page.Banner is { Length: > 0 } banner ? $", it says '{banner}'" : "")}");
        await Picture("shop-bought");
        if (page.Shelves.Contains(HangarShelf.Cores))
        {
            await Open(page, HangarShelf.Cores);
            await Wait(0.6);
            await Picture("shop-cores");
            var core = await Deal(page, HangarShelf.Cores, card => card.Good is { Locked: null, Price: > 0 }, strip: true);
            await Wait(1);
            Say($"core: dealt {core}, has {game.World.ArenaHeroOf(Game.Me)?.Core ?? "none"}");
        }
        foreach (var shelf in new[] { HangarShelf.Abilities, HangarShelf.Upgrades })
        {
            await Open(page, shelf);
            await Wait(0.6);
            await Picture($"shop-{shelf.ToString().ToLowerInvariant()}");
        }
        await PressButton("Done", 3);
        if (!await Out(game))
        {
            await Press(Key.Escape);
            Say($"left by Esc: {await Out(game)}");
        }
    }

    private async Task<bool> Out(Game game) => await Until(() => game.HangarShown is null ? this : null, 3) is not null;

    // ---- the end ----------------------------------------------------------------------------------

    private async Task End()
    {
        await Until(() => ArenaEndScreen.Current is { Done: true }, 60);
        await Wait(1);
        await Picture("end");
        if (set.ContainsKey("online"))
            return;
        await PressButton("Arena");
        await Until(() => Find<HangarPage>(), 60);
        await Wait(2);
        await Picture("after");
        await PressButton("Back");
        await Until(() => !MenuTransition.Playing, 30);
        await Wait(1);
        await Picture("after-back");
    }
}
