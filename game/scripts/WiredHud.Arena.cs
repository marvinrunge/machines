using Godot;
using Machines.Sim.Survival;
using Machines.Sim.World;
using PlayerId = Machines.Sim.World.PlayerId;

namespace Machines.Game;

// The screen of an arena, on the battle's plates: kills and the clock between the two teams, under them what stands in each lane
// from core to core, the points and the boss; in the foot the hero's level and credits, its abilities and the way home; over the
// view what is left of the buildings and troops near by, the point it stands at and the shop where it opens. Everything it says
// comes from ArenaReadout and BattleReadout. Arena is the remake's own addition.
public partial class WiredHud
{
    // Sizes in pixels of a window 1080 high: the strip of the lanes under the teams' plate, a row of it, a building's sign.
    private const float LaneStrip = 70, LaneRow = 20, Sign = 30;

    /// <summary>How far off buildings, and troops, still show what is left of them, in metres.</summary>
    private const float BuildingReach = 190, TroopReach = 95;

    private ArenaReadout? _arena;
    private readonly Dictionary<int, float> _buildingTrail = [];
    private float _credits;
    private double _creditsRose = -10, _levelRose = -10, _recallReadyAt = -10;
    private int _levelSeen;
    private bool _recallWasReady = true, _arenaFresh = true;

    /// <summary>The arena as the HUD shows it now; null in any other match.</summary>
    public ArenaReadout? Arena => _arena;

    private float ArenaHanging => (BattlePlateHeight + 6 + LaneStrip + Gap) * _u;

    /// <summary>A lane's, a point's or a map's name in the player's language (de.po has them under the context arena).</summary>
    public static string PlaceName(string name) => TranslationServer.Translate(name, "arena");

    /// <summary>What a building of the arena is called.</summary>
    public static string BuildingName(ArenaKind kind) => Lang.T(kind switch
    {
        ArenaKind.Gate => "Military Factory",
        ArenaKind.Core => "Pod",
        ArenaKind.BaseTower => "Turret at the pod",
        _ => "Turret",
    });

    private void FollowArena(ArenaReadout now, float delta)
    {
        if (_arenaFresh)
        {
            _arenaFresh = false;
            (_credits, _levelSeen) = (now.Bank, now.Level);
        }
        if (now.Bank > _credits + 15)
            _creditsRose = _time;
        _credits = Mathf.MoveToward(_credits, now.Bank, Mathf.Max(Mathf.Abs(now.Bank - _credits) * 6, 30) * delta);
        if (now.Level > _levelSeen)
            _levelRose = _time;
        _levelSeen = now.Level;
        foreach (var building in now.Ours.Buildings.Concat(now.Theirs.Buildings))
        {
            var trail = _buildingTrail.GetValueOrDefault(building.Id, building.Left);
            _buildingTrail[building.Id] = Mathf.Max(building.Left, Mathf.MoveToward(trail, building.Left, 0.15f * delta));
        }
        FollowSkills(now);
        var ready = now.RecallWait <= 0;
        if (ready && !_recallWasReady)
            _recallReadyAt = _time;
        _recallWasReady = ready;
    }

    private void DrawArena(BattleReadout now, ArenaReadout arena)
    {
        DrawDanger();
        if (now.Outcome is null)
        {
            DrawLocated();
            DrawArenaBars();
            DrawArenaPointers(arena);
            DrawHeroMarks();
        }
        DrawFloats();
        DrawRefused();
        DrawCall();
        DrawArenaTeams(now, arena);
        DrawArenaFoot(now, arena);
        if (now.Outcome is null)
        {
            DrawChoice(arena);
            DrawArenaPrompts(now, arena);
        }
        DrawBattleDown(now);
        DrawWatching(now);
        DrawOpening(now);
    }

    // ---- the plate at the top ---------------------------------------------------------------------

    private void DrawArenaTeams(BattleReadout now, ArenaReadout arena)
    {
        var middle = Left + (_size.X - Left) / 2;
        if (arena.Standing is { } standing)
        {
            DrawProving(middle, "Arena proving ground", standing);
            return;
        }
        var height = BattlePlateHeight * _u;
        var width = (2 * TeamWidth + ClockWidth + 4 * PlatePad) * _u;
        var box = new Rect2(middle - width / 2, 0, width, height);
        if (_hud.Weapons.Visible && _hud.Weapons.Area.End.X > box.Position.X + 22 * _u)
            PanelsTop = BattleHanging;
        Plate(Corners(box, 0, 0, 22, 22), Plating, MenuTheme.Edge, 2);
        var ours = new Rect2(box.Position.X + PlatePad * _u, PlateTop * _u, TeamWidth * _u, height - PlateTop * _u);
        var theirs = new Rect2(box.End.X - (PlatePad + TeamWidth) * _u, PlateTop * _u, TeamWidth * _u, height - PlateTop * _u);
        DrawTeam(now.Ours, ours, Lang.T("Your team"), MenuTheme.Glow);
        DrawTeam(now.Theirs, theirs, Lang.T("Enemy team"), Danger);

        // The kills of both sides, and the match's time under them.
        var line = 52 * _u;
        Say(new Vector2(middle, line), ":", 34, MenuTheme.Dim, 0.5f);
        Say(new Vector2(middle - 14 * _u, line), arena.Ours.Kills.ToString(), 44, MenuTheme.Glow, 1);
        Say(new Vector2(middle + 14 * _u, line), arena.Theirs.Kills.ToString(), 44, Danger);
        Say(new Vector2(middle, 13 * _u), Lang.T("Kills").Caps(), 11, MenuTheme.Dim, 0.5f);
        Say(new Vector2(middle, 80 * _u), ArenaReadout.Clock(arena.Elapsed), 21, MenuTheme.Text, 0.5f);
        Say(new Vector2(middle, 98 * _u), arena.Wave == 0 ? Lang.T("Troops in {0} s", arena.WaveIn) : Lang.T("Wave {0} in {1} s", arena.Wave + 1, arena.WaveIn), 12, MenuTheme.Dim, 0.5f);
        DrawLanes(arena, new Rect2(box.Position.X + 22 * _u, height + 6 * _u, width - 44 * _u, LaneStrip * _u));
    }

    /// <summary>
    /// What stands between the two cores, as on the ground: the own core on the left, a row for each lane with the own gate and
    /// towers, its name, and the enemy's towers and gate; the enemy's core on the right; and between them the points and the boss.
    /// </summary>
    private void DrawLanes(ArenaReadout arena, Rect2 box)
    {
        Plate(box, Plating, arena.HomeStruck ? Danger.Lerp(MenuTheme.Edge, (MathF.Sin((float)_time * 10) + 1) / 2) : MenuTheme.Edge, 8);
        const float Core = 128;
        DrawCore(arena.Ours.Core, new Rect2(box.Position + new Vector2(10, 8) * _u, new Vector2(Core, 54) * _u), Lang.T("Your pod"), MenuTheme.Glow);
        DrawCore(arena.Theirs.Core, new Rect2(new Vector2(box.End.X - (Core + 10) * _u, box.Position.Y + 8 * _u), new Vector2(Core, 54) * _u), Lang.T("Enemy pod"), Danger);
        var middle = box.GetCenter().X;
        var inner = box.Size.X / 2 - (Core + 26) * _u;
        for (var lane = 0; lane < arena.Lanes.Count; lane++)
        {
            var y = box.Position.Y + (7 + lane * LaneRow) * _u;
            Say(new Vector2(middle, y + 13 * _u), Fit(PlaceName(arena.Lanes[lane]).Caps(), 12, 96), 12, MenuTheme.Text, 0.5f);
            DrawLane(arena.Ours.InLane(lane).ToList(), middle - 54 * _u, y, -1, inner - 54 * _u, MenuTheme.Glow);
            DrawLane(arena.Theirs.InLane(lane).ToList(), middle + 54 * _u, y, 1, inner - 54 * _u, Danger);
        }

        // The last row: the points left and right of the boss' clock.
        var row = box.Position.Y + (7 + arena.Lanes.Count * LaneRow) * _u;
        var boss = arena.Boss is { } left ? Lang.T("{0} {1} %", arena.BossFight?.Name ?? Lang.T("Boss"), Mathf.CeilToInt(left * 100))
            : Lang.T("{0} in {1}", arena.NextBoss ?? Lang.T("Boss"), ArenaReadout.Clock(arena.BossIn ?? 0));
        if (arena.Ours.BoostLeft is { } ourBoost)
            boss = Lang.T("Stronger: {0} s", Mathf.CeilToInt(ourBoost));
        else if (arena.Theirs.BoostLeft is { } theirBoost)
            boss = Lang.T("Enemy stronger: {0} s", Mathf.CeilToInt(theirBoost));
        var bossColour = arena.Ours.BoostLeft is not null ? MenuTheme.Glow : arena.Theirs.BoostLeft is not null ? Danger : arena.Boss is not null ? Gold : MenuTheme.Dim;
        Say(new Vector2(middle, row + 13 * _u), Fit(boss, 13, 170), 13, bossColour, 0.5f);
        for (var i = 0; i < arena.Points.Count; i++)
        {
            var point = arena.Points[i];
            var side = i % 2 == 0 ? -1 : 1;
            var at = new Vector2(middle + side * 100 * _u, row + 8 * _u);
            var colour = SideColour(point.Owner);
            DrawPoint(at, 7, point);
            Say(at + new Vector2(side * 13 * _u, 5 * _u), Fit(PlaceName(point.Name), 13, 96), 13, point.Owner == 0 ? MenuTheme.Dim : colour, side < 0 ? 1 : 0);
        }
    }

    private static Color SideColour(int side) => side > 0 ? MenuTheme.Glow : side < 0 ? Danger : MenuTheme.Text;

    /// <summary>A point as a diamond in its owner's colour, filled as far as it is held, beating while somebody takes it.</summary>
    private void DrawPoint(Vector2 at, float size, ArenaPointReadout point)
    {
        var r = size * _u;
        Vector2[] Diamond(float s) => [at + new Vector2(0, -s), at + new Vector2(s, 0), at + new Vector2(0, s), at + new Vector2(-s, 0)];
        var beat = point.Taking != 0 || point.Contested ? (MathF.Sin((float)_time * 9) + 1) / 2 : 0;
        DrawColoredPolygon(Diamond(r + 2 * _u), new Color(0, 0, 0, 0.8f));
        var held = Mathf.Abs(point.Held);
        if (held > 0.02f)
            DrawColoredPolygon(Diamond(r * Mathf.Sqrt(held)), SideColour(point.Held > 0 ? 1 : -1));
        var outline = Diamond(r);
        var edge = point.Contested ? Warning : point.Taking != 0 ? SideColour(point.Taking) : SideColour(point.Owner);
        DrawPolyline([.. outline, outline[0]], edge.Lerp(Colors.White, beat * 0.7f), Mathf.Max(1.5f * _u, 1), true);
    }

    private void DrawCore(ArenaBuildingReadout core, Rect2 box, string title, Color colour)
    {
        var beat = core.Struck ? (MathF.Sin((float)_time * 12) + 1) / 2 : 0;
        Say(box.Position + new Vector2(0, 14 * _u), Fit(title.Caps(), 12, box.Size.X / _u), 12, colour);
        Say(new Vector2(box.Position.X, box.Position.Y + 34 * _u), core.Down ? Lang.T("Destroyed") : core.Open ? $"{Mathf.CeilToInt(core.Left * 100)} %" : Lang.T("Shielded"),
            core.Open || core.Down ? 18 : 14, core.Open ? Colors.White.Lerp(Danger, beat) : MenuTheme.Dim);
        DrawBuildingBar(new Rect2(box.Position + new Vector2(0, 42 * _u), new Vector2(box.Size.X, 9 * _u)), core, colour, beat);
    }

    /// <summary>A side's buildings of a lane from the middle outwards: the tower furthest out first, the gate last and larger.</summary>
    private void DrawLane(IReadOnlyList<ArenaBuildingReadout> buildings, float from, float y, int way, float room, Color colour)
    {
        var gap = 5 * _u;
        var width = Mathf.Min((room - gap * (buildings.Count - 1)) / Mathf.Max(1, buildings.Count), (Sign + 34) * _u);
        for (var i = 0; i < buildings.Count; i++)
        {
            var building = buildings[i];
            var gate = building.Kind == ArenaKind.Gate;
            var x = way > 0 ? from + i * (width + gap) : from - i * (width + gap) - width;
            var beat = building.Struck ? (MathF.Sin((float)_time * 12) + 1) / 2 : 0;
            var bar = new Rect2(x, y + (gate ? 2 : 4) * _u, width, (gate ? 13 : 9) * _u);
            DrawBuildingBar(bar, building, colour, beat);
        }
    }

    /// <summary>What is left of a building: bright where it can be hurt, dim behind what still stands before it, crossed out once down.</summary>
    private void DrawBuildingBar(Rect2 bar, ArenaBuildingReadout building, Color colour, float beat)
    {
        DrawRect(bar, MenuTheme.Well);
        if (building.Down)
        {
            DrawRect(bar, new Color(MenuTheme.Edge, 0.5f), false, 1);
            DrawLine(bar.Position, bar.End, new Color(colour, 0.45f), Mathf.Max(1.5f * _u, 1), true);
            return;
        }
        DrawRect(new Rect2(bar.Position, new Vector2(bar.Size.X * _buildingTrail.GetValueOrDefault(building.Id, building.Left), bar.Size.Y)), new Color(1, 0.86f, 0.74f, 0.8f));
        var fill = building.Open ? colour : colour.Darkened(0.5f);
        DrawRect(new Rect2(bar.Position, new Vector2(bar.Size.X * building.Left, bar.Size.Y)), fill.Lerp(Colors.White, beat * 0.5f));
        DrawRect(bar, building.Open ? MenuTheme.Text.Lerp(Colors.White, beat) : MenuTheme.Edge, false, Mathf.Max(1, _u));
    }

    // ---- over the view ----------------------------------------------------------------------------

    /// <summary>What is left of the buildings and troops near by, over them: green the own, red the enemy's, gold the boss.</summary>
    private void DrawArenaBars()
    {
        // Over the static of a lost body nothing stands.
        if (_game.HeroDown && _game.WatchedName is null || GetViewport().GetCamera3D() is not { } camera || _game.World.Arena is not { } arena || _arena is not { } now)
            return;
        bool Over(Vector3 place, float reach, out Vector2 at, out float distance)
        {
            at = default;
            distance = camera.GlobalPosition.DistanceTo(place);
            if (distance > reach || camera.IsPositionBehind(place))
                return false;
            at = camera.UnprojectPosition(place);
            return at.X > Left && at.X < _size.X && at.Y > BattleHanging && at.Y < _size.Y;
        }
        var own = now.Ours.Team;
        foreach (var troop in arena.Troops)
        {
            if (troop.Machine.IsDead || !Over(ActorView.World(troop.Machine.Position) + Vector3.Up * (troop.Machine.Radius * 1.4f + 3), TroopReach, out var at, out var distance))
                continue;
            var alpha = Mathf.Lerp(0.9f, 0.3f, distance / TroopReach);
            var share = (troop.Machine.HitPoints + troop.Machine.Armour) / (float)Math.Max(1, troop.Machine.MaxHitPoints + troop.Machine.MaxArmour);
            var bar = new Rect2(at - new Vector2(16, 2) * _u, new Vector2(32, 4) * _u);
            DrawRect(bar.Grow(_u), new Color(0, 0, 0, 0.7f * alpha));
            DrawRect(new Rect2(bar.Position, new Vector2(bar.Size.X * Mathf.Clamp(share, 0, 1), bar.Size.Y)), new Color(troop.Team == own ? MenuTheme.Glow : Danger, alpha));
        }
        foreach (var building in now.Ours.Buildings.Concat(now.Theirs.Buildings))
        {
            if (building.Down || _game.World.Find<Construction>(building.Id) is not { } standing)
                continue;
            var place = ActorView.World(standing.Position) + Vector3.Up * (_game.TopOf(standing) + 4);
            if (!Over(place, BuildingReach, out var at, out _))
                continue;
            var ours = now.Ours.Buildings.Contains(building);
            var width = building.Kind is ArenaKind.Core or ArenaKind.Gate ? 150 : 110;
            var bar = new Rect2(at - new Vector2(width / 2f, 0) * _u, new Vector2(width, 8) * _u);
            DrawRect(bar.Grow(2 * _u), new Color(0, 0, 0, 0.75f));
            DrawBuildingBar(bar, building, ours ? MenuTheme.Glow : Danger, building.Struck ? (MathF.Sin((float)_time * 12) + 1) / 2 : 0);
            Say(at - new Vector2(0, 6 * _u), building.Open ? BuildingName(building.Kind) : Lang.T("{0} · shielded", BuildingName(building.Kind)), 14,
                building.Open ? Colors.White : MenuTheme.Dim.Lightened(0.3f), 0.5f, outline: 3);
        }
        // Of a boss close by, whose head is out of the picture, the bar stays at the upper edge.
        if (arena.Boss is { } id && _game.World.Find<Machine>(id) is { IsDead: false } boss && now.Boss is { } left
            && ActorView.World(boss.Position) + Vector3.Up * (_game.TopOf(boss) + 3) is var head && camera.GlobalPosition.DistanceTo(head) < BuildingReach
            && !camera.IsPositionBehind(head) && camera.UnprojectPosition(head) is var over && over.X > Left && over.X < _size.X && over.Y < _size.Y)
        {
            over.Y = Mathf.Max(over.Y, BattleHanging + 26 * _u);
            var bar = new Rect2(over - new Vector2(100, 0) * _u, new Vector2(200, 11) * _u);
            DrawRect(bar.Grow(2 * _u), new Color(0, 0, 0, 0.75f));
            DrawRect(new Rect2(bar.Position, new Vector2(bar.Size.X * left, bar.Size.Y)), Gold);
            Say(over - new Vector2(0, 7 * _u), (now.BossFight?.Name ?? Lang.T("Boss")).Caps(), 17, Gold, 0.5f, outline: 3);
            if (now.BossFight is { } fight)
                DrawBossState(fight, over);
        }
    }

    /// <summary>Under a boss' bar: its patience once that runs out, and what to do now while its weak spot is open.</summary>
    private void DrawBossState(ArenaBossReadout fight, Vector2 over)
    {
        var y = 14f;
        if (fight.Patience < 0.995f && !fight.GoesHome)
        {
            var left = new Rect2(over + new Vector2(-100, y) * _u, new Vector2(200, 4) * _u);
            DrawRect(left.Grow(_u), new Color(0, 0, 0, 0.75f));
            DrawRect(new Rect2(left.Position, new Vector2(left.Size.X * fight.Patience, left.Size.Y)), Colors.White);
            y += 8;
        }
        var (text, colour) = fight.GoesHome ? (Lang.T("Goes home and mends"), MenuTheme.Dim.Lightened(0.3f))
            : fight.Weak switch
            {
                "core" => (Lang.T("Core open: hit its back"), Warning),
                "ball" => (Lang.T("Shoot the ball"), HudInk.Ice),
                "landed" => (Lang.T("Landed: takes more"), Warning),
                "slumped" => (Lang.T("Lies still"), Warning),
                _ => fight.Patience < 0.6f ? (Lang.T("Losing patience"), Colors.White) : ("", Colors.White),
            };
        if (text.Length == 0)
            return;
        Say(over + new Vector2(0, y + 14) * _u, text, 14, colour, 0.5f, outline: 3);
        if (fight.Weak is not ("core" or "ball"))
            return;
        var load = new Rect2(over + new Vector2(-60, y + 20) * _u, new Vector2(120, 6) * _u);
        DrawRect(load.Grow(_u), new Color(0, 0, 0, 0.75f));
        DrawRect(new Rect2(load.Position, new Vector2(load.Size.X * fight.Load, load.Size.Y)), colour);
    }

    /// <summary>The ways: to the enemy's building that lies open nearest, to a point somebody takes from the team, and home once the hero is hurt.</summary>
    private void DrawArenaPointers(ArenaReadout now)
    {
        if (GetViewport().GetCamera3D() is not { } camera || _game.World.Arena is not { } arena)
            return;
        var world = _game.World;
        var from = world.HeroOf(Game.Me) ?? (_game.WatchedHero is { } watched ? world.Find<Machine>(watched) : null);
        if (from is null)
            return;
        var next = now.Theirs.Buildings.Where(b => b.Open).Select(b => (Readout: b, Actor: world.Find<Construction>(b.Id))).Where(b => b.Actor is not null)
            .OrderBy(b => System.Numerics.Vector2.DistanceSquared(b.Actor!.Position, from.Position)).FirstOrDefault();
        // Near by, the bar over it says the same.
        if (next.Actor is { } target && from.DistanceTo(target) is var away && away > BuildingReach)
            Pointer(camera, ActorView.World(target.Position) + Vector3.Up * (_game.TopOf(target) + 6), next.Readout.Kind == ArenaKind.Core ? Danger : Gold,
                Lang.T("{0} {1} m", BuildingName(next.Readout.Kind), Mathf.RoundToInt(away)).Caps(), next.Readout.Kind == ArenaKind.Core, clearSight: true);
        for (var i = 0; i < now.Points.Count; i++)
        {
            var place = arena.Points[i].Place;
            var distance = System.Numerics.Vector2.Distance(place.Position, from.Position);
            if (distance > place.Radius + 5 && (now.Points[i].Taking < 0 && now.Points[i].Owner > 0 || distance < 160))
                Pointer(camera, ActorView.World(place.Position) + Vector3.Up * 8, SideColour(now.Points[i].Owner), Lang.T("{0} {1} m", PlaceName(now.Points[i].Name), Mathf.RoundToInt(distance)).Caps(),
                    now.Points[i].Taking < 0, clearSight: true);
        }
        var hurt = from.HitPoints < from.MaxHitPoints * 0.35f;
        if ((hurt || now.Ours.Core.Struck) && !now.AtHome && world.Find<Construction>(now.Ours.Core.Id) is { } core)
            Pointer(camera, ActorView.World(core.Position) + Vector3.Up * 14, now.Ours.Core.Struck ? Danger : MenuTheme.Glow,
                Lang.T("{0} {1} m", Lang.T("Your pod"), Mathf.RoundToInt(from.DistanceTo(core))).Caps(), now.Ours.Core.Struck, clearSight: true);
    }

    /// <summary>Under the sight: the way home under way, the point the hero stands at, the shop where it opens, and home as a way out once it is hurt.</summary>
    private void DrawArenaPrompts(BattleReadout now, ArenaReadout arena)
    {
        if (_game.Watching || now.Opening is not null || _game.World.HeroOf(Game.Me) is not { } hero)
            return;
        var middle = Left + (_size.X - Left) / 2;
        var y = _size.Y * 0.7f;
        void Going(string title, float share, Color colour)
        {
            var box = new Rect2(middle - 190 * _u, y - 24 * _u, 380 * _u, 58 * _u);
            Plate(box, Plating, colour, 10);
            Say(new Vector2(middle, box.Position.Y + 26 * _u), Fit(title, 19, 360), 19, Colors.White, 0.5f);
            Thin(new Rect2(box.Position + new Vector2(16, 40) * _u, new Vector2(box.Size.X - 32 * _u, 8 * _u)), share, colour);
        }
        if (arena.RecallLeft is { } left)
        {
            Going(Lang.T("Back to the pod in {0} s: stand still", Mathf.CeilToInt(left)), 1 - left / ArenaBalance.RecallTime, Ice);
            return;
        }
        if (arena.Next is { } next)
        {
            var name = HangarText.Name(next);
            if (arena.Changing is { } share)
                Going(Lang.T("Changing into {0}", name), share, Gold);
            else if (arena.QuietLeft > 0 && !arena.AtHome)
                Going(Lang.T("{0}: {1} s without a hit, or go home", name, Mathf.CeilToInt(arena.QuietLeft)), 1 - arena.QuietLeft / ArenaPower.ChangeQuiet, Gold);
            return;
        }
        var run = _game.World.Arena!;
        for (var i = 0; i < run.Points.Count; i++)
        {
            if (System.Numerics.Vector2.Distance(run.Points[i].Place.Position, hero.Position) > run.Points[i].Place.Radius)
                continue;
            var point = arena.Points[i];
            var name = PlaceName(point.Name);
            if (point.Contested)
                Going(Lang.T("{0}: contested", name), Mathf.Abs(point.Held), Warning);
            else if (point.Held < 1)
                Going(Lang.T("Taking {0}", name), (point.Held + 1) / 2, MenuTheme.Glow);
            else
                Prompt(new Vector2(middle, y), Lang.T("{0} is yours", name), MenuTheme.Glow, 20);
            return;
        }
        if (arena.ShopHere && arena.Standing is null)
            Prompt(new Vector2(middle, y), Lang.T("Open the shop ({0})", KeyMap.Name(KeyMap.Act.Hangar)), arena.Bank >= 150 ? Gold : MenuTheme.Glow, 24);
        else if (hero.HitPoints < hero.MaxHitPoints * 0.35f && arena.RecallWait <= 0)
            Prompt(new Vector2(middle, y), Lang.T("Hurt: back to the pod with {0}", KeyMap.Name(KeyMap.Act.ArenaRecall)), Warning, 20);
    }

    // ---- the plates out of the lower bar ----------------------------------------------------------

    /// <summary>The hero's level and credits, then what the battle's foot has, and the way home.</summary>
    private void DrawArenaFoot(BattleReadout now, ArenaReadout arena)
    {
        var blocks = new List<Block> { new(Foot(250), at => DrawGrowth(now, arena, at)) };
        foreach (var skill in arena.Skills)
            blocks.Add(new Block(Foot(Rise), at => DrawSkill(skill, at)));
        if (arena.Cloak is { } cloak)
            blocks.Add(new Block(Foot(CloakWidth), at => DrawCloak(cloak, at)));
        foreach (var ability in now.Abilities)
            blocks.Add(new Block(Foot(Rise), at => DrawAbility(ability, at)));
        if (now.Dash is { } dash)
            blocks.Add(new Block(Foot(Rise), at => DrawDash(dash, at, DashName(now.SpecialView))));
        // A line has its own great ability where a chassis has its special.
        if (arena.Skills.Count == 0 && OwnBlock(now.SpecialView) is { } special)
            blocks.Add(new Block(Foot(SpecialWidth), at => DrawSpecial(special, at)));
        blocks.Add(new Block(Foot(Rise), at => DrawRecall(arena, at)));
        var end = _hud.Radar.Visible ? _size.X - _hud.Radar.ScreenWidth - Gap * _u : _size.X - 16 * _u;
        var (x, y) = (Left + 16 * _u, _size.Y - (Rise + 8 + (Driving ? 0 : PromptLine)) * _u);
        foreach (var block in blocks)
        {
            if (x + block.Width > end && x > Left + 16 * _u)
                (x, y) = (Left + 16 * _u, y - (Rise + 8) * _u);
            block.Draw(new Vector2(x, y));
            x += block.Width + Gap * _u;
        }
        _footTop = y;
    }

    private void DrawGrowth(BattleReadout now, ArenaReadout arena, Vector2 at)
    {
        var box = new Rect2(at, new Vector2(250, Rise) * _u);
        var rose = Fading(_levelRose, 1.2);
        Plate(box, Plating, MenuTheme.Edge.Lerp(Gold, rose), 10);
        var badge = new Rect2(at + new Vector2(10, 10) * _u, new Vector2(52, 52) * _u);
        Plate(badge, new Color(Gold, 0.12f + 0.5f * rose), Gold, 8);
        Say(badge.GetCenter() + new Vector2(0, 12 * _u), arena.Level.ToString(), 32 + rose * 8, Colors.White, 0.5f);
        var paid = Fading(_creditsRose, 0.6);
        Say(at + new Vector2(74, 34) * _u, Lang.T("{0} Cr", Thousands(Mathf.RoundToInt(_credits))), 26 + paid * 2, MenuTheme.Bright.Lerp(Colors.White, paid * 0.8f));
        Say(at + new Vector2(74, 56) * _u, Fit(Lang.T("{0} kills · {1} assists", now.You.Kills, arena.Assists), 14, 168), 14, MenuTheme.Text);
        var bar = new Rect2(at + new Vector2(10, 70) * _u, new Vector2(230, 7) * _u);
        DrawRect(bar, MenuTheme.Well);
        DrawRect(new Rect2(bar.Position, new Vector2(bar.Size.X * arena.Towards, bar.Size.Y)), Gold);
        DrawRect(bar, MenuTheme.Edge, false, 1);
        Say(at + new Vector2(10, 90) * _u, arena.TopLevel ? Lang.T("Highest level") : Lang.T("Level {0}", arena.Level), 12, MenuTheme.Dim);
        Say(at + new Vector2(240, 90) * _u, arena.TopLevel ? "" : $"{Mathf.FloorToInt(arena.Towards * 100)} %", 12, MenuTheme.Dim, 1);
    }

    /// <summary>The way home on its key: a house, dark while it cannot be called.</summary>
    private void DrawRecall(ArenaReadout arena, Vector2 at)
    {
        var box = new Rect2(at, new Vector2(Rise, Rise) * _u);
        var ready = arena.RecallWait <= 0;
        var flash = Fading(_recallReadyAt, 0.6);
        var colour = arena.RecallLeft is not null ? Colors.White : ready && !arena.AtHome ? Ice : MenuTheme.Dim;
        Plate(box, Plating, ready ? Ice.Lerp(Colors.White, flash) : MenuTheme.Edge, 10);
        var c = box.GetCenter() - new Vector2(0, 6 * _u);
        var r = 20 * _u;
        DrawPolyline([c + new Vector2(-r, 0), c + new Vector2(0, -r), c + new Vector2(r, 0)], colour, 3 * _u, true);
        DrawPolyline([c + new Vector2(-r * 0.7f, 0), c + new Vector2(-r * 0.7f, r * 0.8f), c + new Vector2(r * 0.7f, r * 0.8f), c + new Vector2(r * 0.7f, 0)], colour, 3 * _u, true);
        if (!ready)
        {
            Sweep(box.Grow(-4 * _u), 1 - arena.RecallWait / ArenaBalance.RecallWait);
            Say(box.GetCenter() + new Vector2(0, 11) * _u, $"{Mathf.CeilToInt(arena.RecallWait)}", 30, Colors.White, 0.5f, outline: 3);
        }
        Say(box.Position + new Vector2(Rise / 2, 88) * _u, Fit(Lang.T("Pod"), 13, Rise - 8), 13, colour, 0.5f);
        Cap(box, Driving ? KeyMap.Name(KeyMap.Act.ArenaRecall) : null);
    }

    /// <summary>A hero's level at the end of its row, where a battle has its lives. Returns how wide it is in pixels.</summary>
    private float DrawLevel(PlayerId player, float right, float top)
    {
        var level = _arena!.Ours.Levels.TryGetValue(player, out var own) ? own : _arena.Theirs.Levels.GetValueOrDefault(player, 1);
        var text = Lang.T("Level {0}", level);
        Say(new Vector2(right, top + 8 * _u), text, 11, MenuTheme.Text, 1);
        return Width(text, 11) + 6 * _u;
    }
}
