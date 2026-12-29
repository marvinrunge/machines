using Godot;
using Machines.Import.Model;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The panel of the HD look (the user's choice of three drafts, 2026-12-23): a narrow metal rail down the left, the
/// continent map in a frame at the foot, and a drawer that comes out only for what is selected or for a page of the rail:
/// the navigators, the squadrons, the orders of every factory and lab. It works on the state, the commands and the mouse of
/// the original's panel (the other part of this class), which the Original and Overhauled looks and the hero's modes keep.
/// Everything is laid out on a screen 1080 high and scaled to the window.
/// </summary>
public partial class ClassicPanel
{
    /// <summary>Whether the drawer stands in the original panel's place.</summary>
    public bool Drawer => GraphicsSettings.Models == ModelLook.Hd && game.World is { Wired: null, Story: null, Borrowed: false };

    private const float RailWidth = 94, PaneX = 98, PaneY = 8, PaneWidth = 466, Inset = 30, Inner = PaneWidth - 2 * Inset, MapPane = 322;

    // The options' HUD size draws the drawer larger or smaller (user 2026-12-29: "Wäre ganz gut"): the layout is then less or more
    // than 1080 units high. What stands at its foot goes with the foot and the gauge between gives way, which has an end.
    private const float LargestDrawer = 1.15f;
    private float _high = 1080;

    private float MapTop => 750 + _high - 1080;

    // Pixels to a unit of the layout, and how far the panel is slid out to the left, in units.
    private float _unit = 1, _slid;
    private Rect2? _pane, _card;
    private bool _orders, _buildNext;
    private int _drawerRow, _drawerRows, _drawerCorral;

    private float RailShown => Mathf.Clamp((_edge - InEdge) / (PanelWidth - InEdge), 0, 1);

    private Rect2 U(float x, float y, float w, float h) => new((x - _slid) * _unit, y * _unit, w * _unit, h * _unit);

    private Rect2 DrawerMap => U(PaneX + 18, MapTop + 18, MapPane - 36, MapPane - 36);

    /// <summary>The first free pixel beside the panel at the top of the screen (the drawer, when it is out), for the messages.</summary>
    public float ClearLeft => !Drawer ? ScreenWidth : _pane is { } pane ? Math.Max(pane.End.X, ScreenWidth) : ScreenWidth;

    /// <summary>Where the prompt line and the line of a chat message begin, for the original's fonts.</summary>
    public Vector2 PromptOrigin => Drawer ? new Vector2(PromptLeft, Size.Y - 34 * _unit) : Position + new Vector2((PanelWidth - 7) * _scale, Size.Y - 24 * _scale);

    private float PromptLeft => Math.Max(0, PaneX + MapPane + 18 - _slid) * _unit + 12 * _unit * (1 - RailShown);

    private static readonly Color Ink = new("e6e1d3"), Dim = new("a29d90"), Amber = new("ffcf6b"), Caption = new("c9b98f"), Glass = new(0.055f, 0.068f, 0.082f, 0.9f),
        Cell = new(0.125f, 0.15f, 0.17f, 0.85f), CellEdge = new("58616a"), Dark = new("1b1206"), Lit = new("e8a63e"), Off = new("6b6a65");

    // ---- layout ---------------------------------------------------------------------------------

    private bool DrawerHas(Vector2 point) =>
        point.X < ScreenWidth || U(PaneX, MapTop, MapPane, MapPane).HasPoint(point) || _pane?.HasPoint(point) == true || _card?.HasPoint(point) == true
        || _widgets.Any(w => w.Rect.HasPoint(point));

    private void LayDrawer(Vector2 viewport)
    {
        PanelArt.Warm(Game.Look(Game.Player));
        TextureFilter = TextureFilterEnum.LinearWithMipmaps;
        (Position, Size) = (Vector2.Zero, viewport);
        _unit = viewport.Y / 1080f * Math.Min(GameOptions.HudSize, LargestDrawer);
        _high = viewport.Y / _unit;
        _slid = (1 - RailShown) * (PaneX + PaneWidth + 10);
        (_pane, _card, _iconArea) = (null, null, null);
        LayRail();
        var beacon = game.World.BeaconLevel(Game.Player) > 0;
        _widgets.Add(new Widget(MapRect, rect => DrawContinentMap(rect, beacon), null,
            !beacon ? "Build a beacon to see the planet"
            : GameOptions.ClassicMouse ? "Left click acts there, hold the right button to move the view"
            : "Left click to look there, right click to send the selection"));

        if (_navigator != NavigatorKind.None && !game.Watching)
            LayNavigator();
        else if (_squadrons != SquadronMode.None && !game.Watching)
            LaySquadrons();
        else if (_orders && !game.Watching)
            LayOrders();
        else
            LaySelection();
        PlayClicks();
    }

    // For automated checks: MACHINES_SCREENSHOT_PANEL=4:L:46,126;5:R:176,300 clicks the drawer at those seconds, on points of the
    // layout 1080 high (L, R, or H to point there only, U and D for the wheel), and logs what it changed.
    private static readonly Queue<string[]> Clicks = new((System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_PANEL") ?? "")
        .Split(';', StringSplitOptions.RemoveEmptyEntries).Select(c => c.Split(':')));

    private double? _firstLaid;

    private void PlayClicks()
    {
        _firstLaid ??= Now;
        if (!Clicks.TryPeek(out var click) || Now - _firstLaid < click[0].ToFloat())
            return;
        Clicks.Dequeue();
        var at = click[2].Split(',');
        var point = new Vector2(at[0].ToFloat(), at[1].ToFloat()) * _unit;
        var prompt = _widgets.LastOrDefault(w => w.Rect.HasPoint(point))?.Prompt?.Replace('\n', ' ');
        if (click[1] == "H")
            _GuiInput(new InputEventMouseMotion { Position = point });
        else
            foreach (var pressed in new[] { true, false })
                _GuiInput(new InputEventMouseButton { Position = point, Pressed = pressed, ButtonIndex = click[1] switch { "R" => MouseButton.Right, "U" => MouseButton.WheelUp, "D" => MouseButton.WheelDown, _ => MouseButton.Left } });
        GD.Print($"panel {string.Join(':', click)} on \"{prompt}\": selected {game.Selection.Count}, build menu {_buildMenu}, navigator {_navigator}, squadrons {_squadrons}, orders {_orders}, on {_on}, "
            + $"queued {Works().Sum(w => w.Queue.Count)}, marked {_marked.Count}, row {_drawerRow}");
    }

    // A page of the rail opens in the drawer's place of the last one; the same button shuts it.
    private void Page(NavigatorKind navigator = NavigatorKind.None, bool squadrons = false, bool orders = false)
    {
        var same = navigator != NavigatorKind.None && _navigator == navigator || squadrons && _squadrons != SquadronMode.None || orders && _orders;
        _navigator = same ? NavigatorKind.None : navigator;
        _squadrons = squadrons && !same ? SquadronMode.Select : SquadronMode.None;
        _orders = orders && !same;
        _drawerRow = 0;
    }

    private void LayRail()
    {
        var world = game.World;
        var mine = world.Actors.Where(a => a.Race == Game.Player && !a.IsDead && game.MayOrder(a)).ToList();
        var works = Works();
        var constructors = mine.OfType<Machine>().Where(m => m.Spec.Type == "CONSTRUCTOR" && m.Inside is null).ToList();
        var squadrons = mine.OfType<Machine>().Where(m => m.Squad is not null && game.InOwnSquads(m)).Select(m => m.Squad).Distinct().Count();
        var pages = _navigator != NavigatorKind.None || _squadrons != SquadronMode.None || _orders;
        void Button(float y, float h, string sign, string label, bool on, Action? act, string prompt, int count = 0, bool lit = false) =>
            _widgets.Add(new Widget(U(14, y, 65, h), rect =>
            {
                DrawFilled(rect, on ? Lit : new Color("15181b"));
                if (on)
                    DrawRect(rect, new Color("ffd98a"), filled: false, width: 1.5f * _unit);
                var ink = act is null ? Off : on ? Dark : lit ? Amber : Ink;
                Sign(sign, rect.Position + new Vector2(rect.Size.X / 2, 27 * _unit), 27, ink);
                Write(Lang.T(label), new Vector2(rect.Position.X, rect.End.Y - 22 * _unit), 12, ink, rect.Size.X, HorizontalAlignment.Center);
                if (count > 0)
                    Write(count.ToString(), rect.Position + new Vector2(0, 1) * _unit, 13, on ? Dark : Amber, rect.Size.X - 4 * _unit, HorizontalAlignment.Right);
            }, act, prompt));

        Button(8, 60, "menu", "Menu", false, game.OpenMenu, "Return to the menus (Esc)");
        Button(91, 71, "const", "Build", _buildMenu && !pages, game.Watching || constructors.Count == 0 ? null : () => Build(constructors),
            constructors.Count == 0 ? "No constructor to build with: a civilian factory makes them" : "Build: takes the nearest free constructor when none is selected");
        Button(170, 70, "machine", "Machines", _navigator == NavigatorKind.Machines, game.Watching ? null : () => Page(NavigatorKind.Machines), "Machine navigator", mine.Count(a => a is Machine));
        Button(248, 70, "building", "Buildings", _navigator == NavigatorKind.Constructions, game.Watching ? null : () => Page(NavigatorKind.Constructions), "Construction navigator", mine.Count(a => a is Construction));
        Button(326, 70, "formsqad", "Squadrons", _squadrons != SquadronMode.None, game.Watching ? null : () => Page(squadrons: true),
            "Squadrons: pick one (or its number; Ctrl and the number forms one)", squadrons);
        Button(404, 71, "list", "Orders", _orders, game.Watching ? null : () => Page(orders: true), "What every factory and lab is working on", works.Sum(w => w.Queue.Count));

        var foot = _high - 1080;
        var bmu = world.Races[Game.Player].Bmu;
        var most = world.BmuCapacity(Game.Player);
        _widgets.Add(new Widget(U(15, 523, 64, 236 + foot), rect =>
        {
            DrawFilled(rect, new Color("0c0e10"));
            DrawRect(rect, new Color("4a4f54"), filled: false, width: 2 * _unit);
            var well = new Rect2(rect.Position + new Vector2(8, 50) * _unit, rect.Size - new Vector2(16, 58) * _unit);
            var full = well.Size.Y * Mathf.Clamp(bmu / Math.Max(1f, most), 0, 1);
            DrawRect(new Rect2(well.Position.X, well.End.Y - full, well.Size.X, full), new Color("2f8f1f"));
            DrawRect(new Rect2(well.Position.X + well.Size.X * 0.3f, well.End.Y - full, well.Size.X * 0.35f, full), new Color("7be04a"));
            for (var y = 0f; y < well.Size.Y; y += 22 * _unit)
                DrawRect(new Rect2(well.Position.X, well.Position.Y + y, well.Size.X, 2 * _unit), new Color(0, 0, 0, 0.65f));
            Write($"{bmu:F0}", rect.Position + new Vector2(0, 5) * _unit, 19, new Color("9dff7a"), rect.Size.X, HorizontalAlignment.Center);
            Write($"/ {most}", rect.Position + new Vector2(0, 28) * _unit, 12, Dim, rect.Size.X, HorizontalAlignment.Center);
            Write("BMU", new Vector2(rect.Position.X, rect.End.Y - 29 * _unit), 14, full > 26 * _unit ? Dark : Dim, rect.Size.X, HorizontalAlignment.Center);
        }, null, Lang.T("BMUs {0:F0} of {1}", bmu, most)));

        // Puts the panel away; while it is away the way back stays at the screen's edge.
        var knob = new Rect2(U(15, 764 + foot, 64, 28).Position, new Vector2(64, 28) * _unit);
        if (RailShown < 1)
            knob = new Rect2(0, (764 + foot) * _unit, 26 * _unit, 40 * _unit);
        _widgets.Add(new Widget(knob, rect =>
        {
            DrawFilled(rect, new Color("15181b"));
            DrawRect(rect, new Color("4a4f54"), filled: false, width: _unit);
            Sign(_on ? "left" : "right", rect.GetCenter(), 20, Ink);
        }, () => _on = !_on, _on ? "Put the control panel away (Alt and left arrow)" : "Bring the control panel out (Alt and right arrow)"));

        var zenith = game.ZenithCamera;
        Button(845 + foot, 69, "cam", zenith ? "From above" : "Level", false, game.ToggleCamera, zenith ? "Ground camera (0 on the number pad)" : "Zenith camera (2 on the number pad)");
        var beacon = world.BeaconLevel(Game.Player) > 0;
        Button(922 + foot, 69, _mapMode switch { MapMode.UnitsOnly => "machine", MapMode.ResourcesOnly => "ore", _ => "eye" },
            _mapMode switch { MapMode.UnitsOnly => "Units", MapMode.ResourcesOnly => "Ores", _ => "All" }, false,
            beacon ? () => _mapMode = _mapMode switch { MapMode.UnitsOnly => MapMode.ResourcesOnly, MapMode.ResourcesOnly => MapMode.All, _ => MapMode.UnitsOnly } : null,
            _mapMode switch { MapMode.UnitsOnly => "Map shows machines and buildings", MapMode.ResourcesOnly => "Map shows resources", _ => "Map shows everything" });
        Button(998 + foot, 68, "hill", "Terrain", false, beacon ? () => _terrainOn = !_terrainOn : null, "Terrain on or off", lit: _terrainOn);
    }

    /// <summary>The rail's build button: the menu of the selected constructors, or that of the nearest free one, which it selects.</summary>
    private void Build(List<Machine> constructors)
    {
        var covered = _navigator != NavigatorKind.None || _squadrons != SquadronMode.None || _orders;
        Page();
        if (constructors.Any(c => game.Selection.Contains(c.Id)))
        {
            _buildMenu = covered || !_buildMenu;
            return;
        }
        var camera = GetViewport().GetCamera3D()?.GlobalPosition ?? Vector3.Zero;
        var at = new System.Numerics.Vector2(camera.X, camera.Z);
        _buildNext = true;
        game.Select([constructors.OrderBy(c => c.Order == Order.Idle ? 0 : 1).ThenBy(c => System.Numerics.Vector2.Distance(c.Position, at)).First().Id]);
    }

    /// <summary>The drawer as high as what it holds, of the rows as many as fit between the head and the foot; the wheel turns them.</summary>
    private void Lay(float head, Action<float>? layHead, List<(float High, Action<float> Lay)> rows, float foot = 0, Action<float>? layFoot = null)
    {
        var most = MapTop - PaneY - 8;
        var room = most - 2 * Inset - head - foot;
        var last = rows.Count;
        for (var high = 0f; last > 0 && high + rows[last - 1].High <= room; last--)
            high += rows[last - 1].High;
        last = Math.Min(last, Math.Max(0, rows.Count - 1));
        _drawerRow = Math.Clamp(_drawerRow, 0, last);
        _drawerRows = rows.Count;
        var used = 0f;
        var shown = new List<(float At, Action<float> Lay)>();
        for (var i = _drawerRow; i < rows.Count && used + rows[i].High <= room; i++)
        {
            shown.Add((used, rows[i].Lay));
            used += rows[i].High;
        }
        if (last > 0)
            used = room;
        _pane = U(PaneX, PaneY, PaneWidth, head + used + foot + 2 * Inset);
        var top = PaneY + Inset;
        layHead?.Invoke(top);
        foreach (var (at, lay) in shown)
            lay(top + head + at);
        layFoot?.Invoke(top + head + used);
        if (last == 0)
            return;
        _iconArea = _pane;
        var (row, count) = (_drawerRow, shown.Count);
        _widgets.Add(new Widget(U(PaneX + Inset + Inner + 3, top + head, 7, room), rect =>
        {
            DrawRect(rect, new Color(0, 0, 0, 0.6f));
            DrawRect(new Rect2(rect.Position.X, rect.Position.Y + rect.Size.Y * row / rows.Count, rect.Size.X, rect.Size.Y * count / rows.Count), Lit);
        }));
    }

    private void TurnDrawer(Vector2 mouse, int by)
    {
        if (_corralArea is { } corral && corral.HasPoint(mouse))
            _drawerCorral = Math.Max(0, _drawerCorral + by);
        else if (_pane?.HasPoint(mouse) == true)
            _drawerRow = Math.Clamp(_drawerRow + by, 0, Math.Max(0, _drawerRows - 1));
    }

    private (float, Action<float>) Section(string title, string? right = null) => (27, y =>
        _widgets.Add(new Widget(U(PaneX + Inset, y, Inner, 25), rect =>
        {
            Write(Lang.T(title).ToUpper(), rect.Position + new Vector2(0, 5) * _unit, 13, Caption, rect.Size.X);
            if (right is not null)
                Write(right, rect.Position + new Vector2(0, 5) * _unit, 13, Dim, rect.Size.X, HorizontalAlignment.Right);
        })));

    // ---- the selection --------------------------------------------------------------------------

    private sealed record Tile(string Prefix, int Level, string Suffix, string Bitmap, string Short, string Price, string Prompt, Action Act, int Ordered = 0, Action? Right = null);

    private static Tile TileOf(ResearchKey key, string price, string prompt, Action act, int ordered = 0, Action? right = null) =>
        new(MachinePrefix(key.Type, key.SubType), key.HardwareLevel, WeaponSuffix(key.WeaponCombo), MachineBitmap(key, Game.Player), Short(key), price, prompt, act, ordered, right);

    private void LaySelection()
    {
        var world = game.World;
        var actors = game.Selection.Select(world.Find).OfType<Actor>().ToList();
        if (actors.Count == 0)
        {
            // With nothing selected, what the mouse points at shows on a small card above the map.
            if (Highlighted is Machine or Construction)
            {
                _card = U(PaneX, MapTop - 130, MapPane + 40, 126);
                LayHead(Highlighted, PaneX + 22, MapTop - 109, MapPane - 4, chosen: false);
            }
            return;
        }
        var selected = actors.Where(a => a.Race == Game.Player && game.MayOrder(a)).ToList();
        var menu = _buildMenu ? "build" : string.Join(',', selected.Select(a => a.Id));
        if (menu != _iconMenu)
        {
            (_iconMenu, _drawerRow, _queueScrolled) = (menu, 0, 0);
        }
        var building = _buildMenu && selected.OfType<Machine>().Any(m => m.Spec.Type == "CONSTRUCTOR" && !game.IsHero(m));

        // The head: one with its figures, or the corral of several, five to a row.
        const int five = 5;
        const float member = 108;
        var single = actors.Count == 1;
        var all = (actors.Count + five - 1) / five;
        var most = building ? 1 : 3;
        _drawerCorral = Math.Clamp(_drawerCorral, 0, Math.Max(0, all - most));
        var corral = single ? 0 : Math.Min(all, most);
        var bars = Commands();
        var commands = (bars.Count + 5) / 6 * 49f;
        var head = (single ? 86 : 32 + corral * member) + (bars.Count > 0 ? 8 + commands : 0);
        void Head(float y)
        {
            if (single)
                LayHead(actors[0], PaneX + Inset, y, Inner, chosen: true);
            else
            {
                var squad = actors.OfType<Machine>().Select(m => m.Squad).Distinct().ToList() is [{ } one] && actors.All(a => a is Machine) ? Lang.T("Squadron {0}", one) : null;
                var from = _drawerCorral;
                _widgets.Add(new Widget(U(PaneX + Inset, y, Inner, 28), rect =>
                {
                    Write(Lang.T(actors.All(a => a is Machine) ? "{0} machines" : "{0} selected", actors.Count), rect.Position, 21, Ink, rect.Size.X);
                    Write(all > corral ? Lang.T("Row {0} of {1}", $"{from + 1}-{from + corral}", all) : squad ?? "", rect.Position + new Vector2(0, 6) * _unit, 14, Dim, rect.Size.X, HorizontalAlignment.Right);
                }));
                _corralArea = U(PaneX + Inset, y + 32, Inner, corral * member);
                var shown = actors.Skip(_drawerCorral * five).Take(corral * five).ToList();
                for (var i = 0; i < shown.Count; i++)
                {
                    var actor = shown[i];
                    _widgets.Add(new Widget(U(PaneX + Inset + i % five * 82.5f, y + 32 + i / five * member, 76, 102), rect =>
                    {
                        DrawActor(new Rect2(rect.Position, new Vector2(76, 82) * _unit), actor);
                        DrawHealth(new Rect2(rect.Position + new Vector2(0, 85) * _unit, new Vector2(76, 7) * _unit), actor);
                    }, () => CorralClick(actor), Describe(actor)));
                }
            }
            LayCommands(bars, y + (single ? 86 : 32 + corral * member) + 6);
        }

        var rows = new List<(float, Action<float>)>();
        if (game.Watching)
        {
            Lay(head, Head, rows);
            return;
        }
        if (building)
        {
            _contextPrompt = Text(14, "Select construction to build");
            var offer = world.Buildable(Game.Player).ToList();
            void Group(string title, int columns, float high, params string[] types)
            {
                var tiles = offer.Where(e => types.Contains(e.Type)).OrderBy(e => Array.IndexOf(types, e.Type)).Select(e =>
                {
                    var cost = world.Data.Parm.Construction(e.SubType is null ? e.Type : $"{e.Type} {e.SubType}").Level(e.HardwareLevel).Cost;
                    var prefix = ConstructionPrefix(e.Type, e.SubType);
                    return new Tile(prefix, e.HardwareLevel, "", $"construc/{RaceFolder(Game.Player)}/{prefix}{e.HardwareLevel}.bmp", $"{e.SubType ?? e.Type}"[..3] + e.HardwareLevel, cost.ToString(),
                        Text(1900, "Construct %1", $"{TypeName(e.Type, e.SubType)} L{e.HardwareLevel}") + "\n" + Text(2000, "COST %1", cost),
                        () => game.BeginPlacement(e.Type, e.SubType, e.HardwareLevel));
                }).ToList();
                AddTiles(rows, title, tiles, columns, high);
            }
            Group("Resources and base", 4, 96, "MINE", "SMELTER", "POD", "BEACON");
            Group("Production and research", 4, 96, "FACTORY", "HARDWARE_LAB");
            Group("Defence", 5, 86, "MISSILE_EMPLACEMENT", "GARRISON");
            Lay(head, Head, rows);
            return;
        }
        if (selected is [Construction { Complete: true } works])
        {
            var state = world.Races[Game.Player];
            if (works.IsType("FACTORY"))
            {
                _contextPrompt = Text(22, "Select machine to build");
                var tiles = world.Data.FactoryOffer(works.Spec.SubType!, works.Stats.HardwareLevel).Where(state.Researched.Contains).Select(key =>
                {
                    var last = works.ProductionQueue.LastIndexOf(key);
                    return TileOf(key, Price(key).ToString(), Text(1840, "Build %1", KeyName(key)) + "\n" + Text(2000, "COST %1", Price(key)) + (last >= 0 ? ". " + Lang.T("Right click takes one back") : ""),
                        () => game.Issue(new BuildMachineCommand(Game.Player, works.Id, key)), works.ProductionQueue.Count(k => k == key),
                        last < 0 ? null : () => TakeBack(last));
                }).ToList();
                AddTiles(rows, "Build machines", tiles, 4, 96);
                Finish(works.ProductionQueue, key => works.ProductionSpent / Math.Max(1, Price(key)),
                    (key, share) => KeyName(key) + "\n" + Text(2000, "COST %1", Price(key)) + ", " + Text(2560, "Built %1%%", (int)(share * 100))
                        + (world.MaxUnitsExist(Game.Player) ? ". " + Text(2570, "Max units already exist") : ""),
                    index => game.Issue(new CancelProductionCommand(Game.Player, works.Id, index)));
                return;
            }
            if (works.IsType("HARDWARE_LAB"))
            {
                _contextPrompt = Text(23, "Select new machine type to research");
                string Cost(ResearchItem item) => item.BuildingCost != 0
                    ? Text(2010, "COST %1 RP %2", item.BuildingCost, world.ResearchCost(Game.Player, item))
                    : Text(2012, "RP %1", world.ResearchCost(Game.Player, item));
                var tiles = world.Data.ResearchTree.Items.Where(i => world.WhyCannotResearch(Game.Player, i.Key, works) is null && !works.ResearchQueue.Contains(i.Key)).Select(item =>
                    TileOf(item.Key, $"{world.ResearchCost(Game.Player, item)} {Lang.T("RP")}", Text(1850, "Research %1", KeyName(item.Key)) + "\n" + Cost(item),
                        () => game.Issue(new ResearchCommand(Game.Player, works.Id, item.Key)))).ToList();
                AddTiles(rows, "Research", tiles, 4, 96);
                Finish(works.ResearchQueue, ResearchShare, (key, share) => KeyName(key) + "\n" + Cost(world.Data.ResearchTree.Get(key)) + ", " + Text(2550, "Researched %1%%", (int)(share * 100)),
                    index => game.Issue(new CancelResearchCommand(Game.Player, works.Id, index)));
                return;
            }
        }
        Lay(head, Head, rows);

        void Finish(List<ResearchKey> queue, Func<ResearchKey, float> progress, Func<ResearchKey, float, string> prompt, Action<int> cancel)
        {
            if (queue.Count == 0)
                Lay(head, Head, rows);
            else
                Lay(head, Head, rows, 126, y => LayQueue(queue, y, progress, prompt, cancel));
        }

        void TakeBack(int index)
        {
            if (!game.RefusesOrders() && selected is [Construction from])
                game.Issue(new CancelProductionCommand(Game.Player, from.Id, index));
        }
    }

    /// <summary>The short name on the drawer: Grunt, Reaper (the original's word for its assassin), Military Factory.</summary>
    private static string CalledBy(string type, string? subType) => Lang.T((type, subType) switch
    {
        ("AGGRESSOR", "ASSASSIN") => "Reaper",
        ("AGGRESSOR", "NINJA") => "Gorilla",
        ("AGGRESSOR" or "ADMINISTRATOR" or "CONSTRUCTOR" or "TECHNICIAN" or "MISSILE_EMPLACEMENT", { } kind) => Title(kind),
        ("APC", _) => "APC",
        ("HARDWARE_LAB", { } kind) => Title(kind) + " Lab",
        _ => TypeName(type, subType),
    });

    private int Price(ResearchKey key) => ResearchTree.FactoryPrice(game.World.Data.ResearchTree.Get(key), game.World.Data.Parm);

    private float ResearchShare(ResearchKey key)
    {
        game.World.Races[Game.Player].ResearchProgress.TryGetValue(key, out var progress);
        return progress / Math.Max(1, game.World.ResearchCost(Game.Player, game.World.Data.ResearchTree.Get(key)));
    }

    /// <summary>One actor: its picture (a click looks at it), name, what it does best, hit points and armour, and the way into its head or out of the building.</summary>
    private void LayHead(Actor actor, float x, float y, float width, bool chosen)
    {
        var world = game.World;
        _widgets.Add(new Widget(U(x, y, 84, 84), rect => DrawActor(rect, actor), chosen ? () => game.LookAtActor(actor) : null, Describe(actor)));
        var lines = Details(actor);
        var site = actor is Construction { Complete: false };
        var level = actor is Machine m ? m.Stats.HardwareLevel : ((Construction)actor).Stats.HardwareLevel;
        var name = actor is Machine n ? CalledBy(n.Spec.Type, n.Spec.SubType) : CalledBy(((Construction)actor).Spec.Type, ((Construction)actor).Spec.SubType);
        // The original's lines after the name: what it does best (the player's own), then armour and hit points, which are the bars here.
        var second = site ? lines.ElementAtOrDefault(1) : actor.Race == Game.Player ? Speciality(actor) : null;
        if (actor.SelfDestructAt is not null)
            second = lines[^1];
        Action? enter = null;
        var (sign, prompt) = ("", "");
        if (chosen && actor is Machine { Race: var r } driven && r == Game.Player && game.MayOrder(driven) && !game.Watching && !world.Options.DisableFirstPerson
            && !(driven.Inside is { } carrier && world.Find<Machine>(carrier) is not null))
            (enter, sign, prompt) = (game.EnterFirstPerson, "eye", "Drive it in first person (F)");
        else if (chosen && actor is Construction { Garrisoned.Count: > 0 } garrison && garrison.Race == Game.Player
            && garrison.Garrisoned.Where(id => world.Find<Machine>(id) is { } inside && inside.Race == Game.Player && game.MayOrder(inside)).ToList() is { Count: > 0 } ours)
            (enter, sign, prompt) = (() => game.Order(new StopCommand(Game.Player, ours)), "contents", Lang.T("Let the {0} machines inside out", ours.Count));
        _widgets.Add(new Widget(U(x + 96, y, width - 96, 84), rect =>
        {
            var room = rect.Size.X - (enter is null ? 0 : 52 * _unit);
            Write($"{name} {level}", rect.Position - new Vector2(0, 3) * _unit, 20, Ink, room);
            if (second is not null)
                Write(second, rect.Position + new Vector2(0, 22) * _unit, 14, Dim, room);
            if (site)
                return;
            void Figure(float at, string sign, int now, int full, Color colour)
            {
                var line = rect.Position + new Vector2(0, at) * _unit;
                if (sign == "HP")
                    Write("HP", line, 14, Ink);
                else
                    Sign(sign, line + new Vector2(9, 10) * _unit, 16, Ink);
                var bar = new Rect2(line + new Vector2(28, 6) * _unit, new Vector2(rect.Size.X - 100 * _unit, 9 * _unit));
                DrawBarOf(bar, now / (float)Math.Max(1, full), colour);
                Write($"{now}/{full}", line, 14, Ink, rect.Size.X, HorizontalAlignment.Right);
            }
            Figure(43, "HP", actor.HitPoints, actor.MaxHitPoints, HealthColour(actor));
            Figure(64, "shield", actor.Armour, actor.MaxArmour, new Color("4e93d6"));
        }));
        if (enter is not null)
            _widgets.Add(new Widget(U(x + width - 44, y, 44, 32), rect =>
            {
                DrawCell(rect);
                Sign(sign, rect.GetCenter(), 22, Ink);
            }, enter, prompt));
    }

    /// <summary>The commands as keys, six to a row, each its sign and its letter; the self-destruct button last, under its striped cover.</summary>
    private void LayCommands(List<Bar> bars, float y)
    {
        var ordered = bars.OrderBy(b => b.Icon.StartsWith("commands/selfdes", StringComparison.Ordinal) ? 1 : 0).ToList();
        for (var i = 0; i < ordered.Count; i++)
        {
            var bar = ordered[i];
            _widgets.Add(new Widget(U(PaneX + Inset + i % 6 * 68.5f, y + i / 6 * 49, 63.5f, 44), rect => DrawKey(rect, bar),
                () => { if (!game.RefusesOrders()) bar.Act(); }, bar.Name));
        }
    }

    private void AddTiles(List<(float, Action<float>)> rows, string title, List<Tile> tiles, int columns, float high)
    {
        if (tiles.Count == 0)
            return;
        rows.Add(Section(title));
        var width = (Inner - (columns - 1) * 6) / columns;
        foreach (var row in tiles.Chunk(columns))
            rows.Add((high + 6, y =>
            {
                for (var i = 0; i < row.Length; i++)
                {
                    var tile = row[i];
                    _widgets.Add(new Widget(U(PaneX + Inset + i * (width + 6), y, width, high), rect => DrawTile(rect, tile), tile.Act, tile.Prompt, Right: tile.Right));
                }
            }));
    }

    /// <summary>
    /// The queue at the drawer's foot: the first with its progress, five to see and arrows for the rest. A click marks a place,
    /// Backspace takes the marked off, as in the original; the right button takes one off at once.
    /// </summary>
    private void LayQueue(List<ResearchKey> queue, float y, Func<ResearchKey, float> progress, Func<ResearchKey, float, string> prompt, Action<int> cancel)
    {
        const int columns = 5;
        if (queue.Count < _queueLength)
        {
            var moved = _marked.Select(place => place - (_queueLength - queue.Count)).Where(place => place >= 0).ToList();
            _marked.Clear();
            _marked.UnionWith(moved);
        }
        _queueLength = queue.Count;
        _cancelQueued = cancel;
        var last = Math.Max(0, queue.Count - columns);
        _queueScrolled = Math.Clamp(_queueScrolled, 0, last);
        var share = Mathf.Clamp(progress(queue[0]), 0, 1);
        Section("In work", $"{CalledBy(queue[0].Type, queue[0].SubType)} {queue[0].HardwareLevel} · {(int)(share * 100)} %").Item2(y);
        _widgets.Add(new Widget(U(PaneX + Inset, y + 28, Inner, 10), rect => DrawBarOf(rect, share, Lit)));
        var arrows = queue.Count > columns;
        var (left, step) = (arrows ? 24f : 0, arrows ? 72f : 82.5f);
        for (var i = _queueScrolled; i < Math.Min(queue.Count, _queueScrolled + columns); i++)
        {
            var (key, index) = (queue[i], i);
            _widgets.Add(new Widget(U(PaneX + Inset + left + (i - _queueScrolled) * step, y + 46, step - 5, 74), rect =>
                {
                    DrawPicture(rect, PanelArt.Icon(MachinePrefix(key.Type, key.SubType), key.HardwareLevel, WeaponSuffix(key.WeaponCombo), Game.Look(Game.Player)), MachineBitmap(key, Game.Player), Short(key));
                    Write((index + 1).ToString(), rect.Position + new Vector2(4, 0) * _unit, 13, Ink);
                    if (_marked.Contains(index))
                    {
                        DrawRect(rect, new Color(0.8f, 0.15f, 0.1f, 0.35f));
                        DrawRect(rect, new Color("ff6a4a"), filled: false, width: 2 * _unit);
                    }
                    else if (index == 0)
                        DrawRect(rect, Amber, filled: false, width: 2 * _unit);
                },
                () => { if (!_marked.Remove(index)) _marked.Add(index); }, prompt(key, index == 0 ? share : 0) + ". " + Lang.T("Right click takes it back"), ClicksUp: true,
                Right: () => { if (!game.RefusesOrders()) { _marked.Clear(); cancel(index); } }));
        }
        if (!arrows)
            return;
        void Arrow(float x, string sign, bool lit, string label, Action act) =>
            _widgets.Add(new Widget(U(x, y + 46, 20, 74), rect =>
            {
                DrawCell(rect);
                Sign(sign, rect.GetCenter(), 18, lit ? Ink : Off);
            }, lit ? act : null, lit ? label : null));
        Arrow(PaneX + Inset, "left", _queueScrolled > 0, "Scroll left", () => _queueScrolled--);
        Arrow(PaneX + Inset + Inner - 20, "right", _queueScrolled < last, "Scroll right", () => _queueScrolled++);
    }

    // ---- the rail's pages -----------------------------------------------------------------------

    private static readonly string[] MachineRowNames = ["Fighters", "Administrators", "Technicians", "Constructors", "Locators", "Carriers"],
        ConstructionRowNames = ["Pods and beacons", "Missile emplacements", "Factories", "Labs", "Smelters and mines", "Garrisons"];

    private void LayNavigator()
    {
        var machines = _navigator == NavigatorKind.Machines;
        var navigation = machines ? MachineRows : ConstructionRows;
        var rows = new List<(float, Action<float>)>();
        for (var r = 0; r < navigation.Length; r++)
        {
            var (row, index) = (navigation[r], r);
            rows.Add((106, y =>
            {
                Section((machines ? MachineRowNames : ConstructionRowNames)[index]).Item2(y - 4);
                var x = PaneX + Inset;
                foreach (var button in row)
                {
                    var actors = NavActors(row, button);
                    var all = button.Bitmap == "";
                    if (!all && !NavSwitchedOn(button, actors.Count))
                        continue;
                    var picked = actors.Count > 0 && actors.All(a => game.Selection.Contains(a.Id));
                    // Its picture is that of the best one there is.
                    var best = actors.OrderByDescending(a => a is Machine m ? m.Stats.HardwareLevel : ((Construction)a).Stats.HardwareLevel).FirstOrDefault();
                    _widgets.Add(new Widget(U(x, y + 22, 62, 76), rect =>
                    {
                        if (all)
                        {
                            DrawCell(rect);
                            Sign(machines ? "machine" : "building", rect.GetCenter() - new Vector2(0, 10) * _unit, 26, actors.Count > 0 ? Ink : Off);
                            Write(Lang.T("All"), new Vector2(rect.Position.X, rect.End.Y - 26 * _unit), 14, actors.Count > 0 ? Ink : Off, rect.Size.X, HorizontalAlignment.Center);
                        }
                        else if (best is not null)
                            DrawActor(rect, best);
                        else
                            DrawPicture(rect, PanelArt.Icon(machines ? MachinePrefix(button.Type, button.SubType) : ConstructionPrefix(button.Type, button.SubType), 1, "", Game.Look(Game.Player)),
                                $"navigate/{(machines ? "machines" : "construc")}/grey/{button.Bitmap}.bmp", Short(button.Name), faint: true);
                        if (picked)
                            DrawRect(rect, new Color("7bd94c"), filled: false, width: 2 * _unit);
                        DrawCount(rect, actors.Count);
                    }, () => NavClick(actors, picked, $"{index}/{button.Type}/{button.SubType}/{button.Bitmap}"), Lang.T("Select all {0} (Ctrl adds, Alt looks at the next)", Lang.T(button.Name))));
                    x += 68.5f;
                }
            }));
        }
        LayPage(machines ? "Machines" : "Buildings", rows);
    }

    private void LaySquadrons()
    {
        var forming = _squadrons == SquadronMode.Form;
        var rows = new List<(float, Action<float>)>();
        for (var pair = 0; pair < 5; pair++)
        {
            var first = pair;
            rows.Add((84, y =>
            {
                for (var side = 0; side < 2; side++)
                {
                    var squad = (first * 2 + side + 1) % 10;
                    var members = game.World.Machines.Where(m => m.Race == Game.Player && m.Squad == squad && game.InOwnSquads(m)).ToList();
                    var commander = members.FirstOrDefault(m => m.IsType("ADMINISTRATOR"));
                    _widgets.Add(new Widget(U(PaneX + Inset + side * 206, y, 200, 78), rect =>
                    {
                        DrawCell(rect);
                        Write(squad.ToString(), rect.Position + new Vector2(10, 8) * _unit, 34, members.Count > 0 ? Amber : Off);
                        if (members.Count == 0)
                        {
                            Write(Lang.T("empty"), rect.Position + new Vector2(46, 27) * _unit, 15, Off);
                            return;
                        }
                        DrawActor(new Rect2(rect.Position + new Vector2(44, 6) * _unit, new Vector2(66, 66) * _unit), commander ?? members[0]);
                        Write(Lang.T("{0} machines", members.Count), rect.Position + new Vector2(116, 14) * _unit, 14, Ink, 80 * _unit);
                        if (commander is not null)
                            Write(Lang.T("led"), rect.Position + new Vector2(116, 38) * _unit, 14, Amber, 80 * _unit);
                    }, () =>
                    {
                        if (forming)
                            game.FormSquadron(squad);
                        else
                            game.SelectSquadron(squad);
                        _squadrons = SquadronMode.None;
                    }, (forming ? Lang.T("Form squadron {0} from the selection", squad) : Lang.T("Squadron {0}: select it", squad))
                        + " " + (commander is null ? Lang.T("({0} machines)", members.Count) : Lang.T("({0} machines, led by its administrator)", members.Count))));
                }
            }));
        }
        LayPage(forming ? "Form squadron" : "Squadrons", rows);
    }

    /// <summary>The player's factories and labs, and what each has in its queue.</summary>
    private List<(Construction Building, List<ResearchKey> Queue)> Works() => game.World.Constructions
        .Where(c => c.Race == Game.Player && c.Complete && !c.IsDead && game.MayOrder(c) && (c.IsType("FACTORY") || c.IsType("HARDWARE_LAB"))).OrderBy(c => c.Id)
        .Select(c => (c, c.IsType("FACTORY") ? c.ProductionQueue : c.ResearchQueue)).ToList();

    private void LayOrders()
    {
        var rows = new List<(float, Action<float>)>();
        foreach (var (building, queue) in Works().OrderBy(w => w.Queue.Count == 0 ? 1 : 0))
            rows.Add((84, y => _widgets.Add(new Widget(U(PaneX + Inset, y, Inner, 78), rect =>
            {
                DrawCell(rect);
                DrawActor(new Rect2(rect.Position + new Vector2(6, 6) * _unit, new Vector2(66, 66) * _unit), building);
                Write($"{CalledBy(building.Spec.Type, building.Spec.SubType)} {building.Stats.HardwareLevel}", rect.Position + new Vector2(82, 6) * _unit, 16, Ink, 300 * _unit);
                if (queue.Count == 0)
                {
                    Write(Lang.T("nothing to do"), rect.Position + new Vector2(82, 32) * _unit, 14, Dim);
                    return;
                }
                var key = queue[0];
                var share = building.IsType("FACTORY") ? building.ProductionSpent / Math.Max(1, Price(key)) : ResearchShare(key);
                Write($"{CalledBy(key.Type, key.SubType)} {key.HardwareLevel}" + (queue.Count > 1 ? " " + Lang.T("and {0} more", queue.Count - 1) : ""),
                    rect.Position + new Vector2(82, 30) * _unit, 14, Dim, 300 * _unit);
                DrawBarOf(new Rect2(rect.Position + new Vector2(82, 58) * _unit, new Vector2(Inner - 96, 10) * _unit), share, Lit);
            }, () =>
            {
                _orders = false;
                game.Select([building.Id]);
                game.LookAtActor(building);
            }, "Select it and look at it"))));
        if (rows.Count == 0)
            rows.Add((40, y => _widgets.Add(new Widget(U(PaneX + Inset, y, Inner, 36), rect => Write(Lang.T("No factory and no lab yet"), rect.Position, 15, Dim)))));
        LayPage("Orders", rows);
    }

    private void LayPage(string title, List<(float, Action<float>)> rows) => Lay(38, y =>
    {
        _widgets.Add(new Widget(U(PaneX + Inset, y, Inner - 40, 32), rect => Write(Lang.T(title), rect.Position, 22, Ink, rect.Size.X)));
        _widgets.Add(new Widget(U(PaneX + Inset + Inner - 34, y, 34, 30), rect =>
        {
            DrawCell(rect);
            Sign("x", rect.GetCenter(), 16, Ink);
        }, () => Page(), "Close"));
    }, rows);

    // ---- drawing --------------------------------------------------------------------------------

    private void DrawDrawer()
    {
        if (RailShown > 0)
        {
            // The rail's picture in its own proportions above and below, stretched only where the gauge covers it.
            var (rail, foot) = (PanelArt.Rail.GetSize(), _high - 1080);
            foreach (var (from, to, at, end) in new[] { (0f, 530f, 0f, 530f), (530, 750, 530, 750 + foot), (750, 1080, 750 + foot, _high) })
                DrawTextureRectRegion(PanelArt.Rail, U(0, at, RailWidth, end - at), new Rect2(0, from / 1080 * rail.Y, rail.X, (to - from) / 1080 * rail.Y));
            // The gauge and the knob under it stand where the rail is painted with a warning field.
            DrawRect(U(11, 519, 71, 277 + foot), new Color("26292d"));
            DrawRect(U(RailWidth, 0, 2, _high), new Color(0, 0, 0, 0.6f));
            DrawPane(U(PaneX, MapTop, MapPane, MapPane), Glass);
            if (_pane is { } pane)
                DrawPane(pane, Glass);
            if (_card is { } card)
            {
                DrawFilled(card, Glass);
                DrawRect(card, CellEdge, filled: false, width: _unit);
            }
        }
        foreach (var widget in _widgets)
            widget.Draw(widget.Rect);
        if (_hovered is { Click: not null } hovered)
            DrawRect(hovered.Rect, Amber, filled: false, width: 1.5f * _unit);
    }

    // The painted frame: a corner of 64 of its pixels is 22 units on the screen, whatever the pane's size.
    private void DrawPane(Rect2 rect, Color back)
    {
        DrawRect(rect.Grow(-9 * _unit), back);
        var scale = 22 * _unit / 64;
        DrawSetTransform(rect.Position, 0, Vector2.One * scale);
        var whole = new Rect2(Vector2.Zero, rect.Size / scale);
        DrawStyleBox(_frameBox ??= FrameBox(PanelArt.Frame, Colors.White), whole);
        var main = LackShader.Presets[Game.Look(Game.Player)].Main.Base;
        if (_paintBox is null || _paintedFor != main)
            (_paintBox, _paintedFor) = (FrameBox(PanelArt.FramePaint, new Color(main.X, main.Y, main.Z)), main);
        DrawStyleBox(_paintBox, whole);
        DrawSetTransform(Vector2.Zero, 0, Vector2.One);
    }

    private StyleBoxTexture? _frameBox, _paintBox;
    private Vector3 _paintedFor;

    private static StyleBoxTexture FrameBox(Texture2D texture, Color colour)
    {
        var box = new StyleBoxTexture { Texture = texture, ModulateColor = colour, DrawCenter = false };
        box.SetTextureMarginAll(64);
        return box;
    }

    private void DrawFilled(Rect2 rect, Color colour) => DrawRect(rect, colour);

    private void DrawCell(Rect2 rect, bool on = false)
    {
        DrawRect(rect, on ? Lit : Cell);
        DrawRect(rect, on ? new Color("ffd98a") : CellEdge, filled: false, width: _unit);
    }

    private static Font Letters => MenuTheme.Font;

    /// <summary>A line of text by its top left, <paramref name="size"/> units high, made smaller where it is wider than <paramref name="width"/> pixels and cut short below three quarters.</summary>
    private void Write(string text, Vector2 at, float size, Color colour, float width = -1, HorizontalAlignment align = HorizontalAlignment.Left)
    {
        var pixels = Math.Max(6, Mathf.RoundToInt(size * _unit));
        if (width > 0)
            for (var least = pixels * 3 / 4; pixels > least && Letters.GetStringSize(text, HorizontalAlignment.Left, -1, pixels).X > width;)
                pixels--;
        DrawString(Letters, at + new Vector2(0, (size * _unit - pixels) / 2 + Letters.GetAscent(pixels) * 0.98f), text, align, width, pixels, colour,
            TextServer.JustificationFlag.None);
    }

    private void Sign(string name, Vector2 middle, float size, Color colour)
    {
        var pixels = Math.Max(8, Mathf.RoundToInt(size * _unit));
        if (PanelArt.Sign(name, pixels) is { } sign)
            DrawTexture(sign, (middle - sign.GetSize() / 2).Round(), colour);
    }

    private void DrawBarOf(Rect2 rect, float share, Color colour)
    {
        DrawRect(rect, Colors.Black);
        var inner = rect.Grow(-_unit);
        inner.Size = new Vector2(inner.Size.X * Mathf.Clamp(share, 0, 1), inner.Size.Y);
        DrawRect(inner, colour);
        DrawRect(new Rect2(inner.Position, new Vector2(inner.Size.X, inner.Size.Y * 0.4f)), colour.Lightened(0.3f));
        DrawRect(rect, new Color(0.36f, 0.37f, 0.39f, 0.5f), filled: false, width: _unit);
    }

    private static Color HealthColour(Actor actor) => (actor.HitPoints / (float)Math.Max(1, actor.MaxHitPoints)) switch
    {
        > 0.66f => new Color("5cc436"),
        > 0.33f => new Color("e8c21a"),
        _ => new Color("e0301c"),
    };

    private void DrawHealth(Rect2 rect, Actor actor)
    {
        DrawBarOf(rect, actor.HitPoints / (float)Math.Max(1, actor.MaxHitPoints), HealthColour(actor));
        DrawBarOf(new Rect2(rect.Position + new Vector2(0, 9) * _unit, rect.Size), actor.Armour / (float)Math.Max(1, actor.MaxArmour), new Color("4e93d6"));
    }

    private void DrawActor(Rect2 rect, Actor actor)
    {
        switch (actor)
        {
            case Machine m:
                DrawPicture(rect, PanelArt.Icon(MachinePrefix(m.Key.Type, m.Key.SubType), m.Key.HardwareLevel, WeaponSuffix(m.Key.WeaponCombo), Game.Look(m.ShownRace)), MachineBitmap(m.Key, m.ShownRace), Short(m.Key),
                    // In an APC it is greyed out (MachGuiCorralResource).
                    faint: m.Inside is { } inside && game.World.Find<Machine>(inside) is not null);
                break;
            case Construction c:
                var prefix = ConstructionPrefix(c.Spec.Type, c.Spec.SubType);
                DrawPicture(rect, PanelArt.Icon(prefix, c.Stats.HardwareLevel, "", Game.Look(c.ShownRace)), $"construc/{RaceFolder(c.ShownRace)}/{prefix}{c.Stats.HardwareLevel}.bmp", "Bld");
                break;
        }
    }

    /// <summary>A picture on its ground, or the original's bitmap where there is none of the HD models.</summary>
    private void DrawPicture(Rect2 rect, Texture2D? picture, string bitmap, string fallback, bool faint = false, float foot = 0)
    {
        DrawTextureRect(TileGround, rect, false);
        var side = Math.Min(rect.Size.X, rect.Size.Y - foot) * 0.94f;
        var at = new Rect2(rect.Position + new Vector2((rect.Size.X - side) / 2, (rect.Size.Y - foot - side) / 2), new Vector2(side, side));
        var shade = new Color(1, 1, 1, faint ? 0.35f : 1);
        if (picture is not null)
        {
            DrawTextureRect(picture, new Rect2(at.Position + new Vector2(1.5f, 3) * _unit, at.Size), false, new Color(0, 0, 0, 0.45f * shade.A));
            DrawTextureRect(picture, at, false, shade);
        }
        else if (ClassicGui.Bitmap(bitmap) is { } original)
            DrawTextureRect(original, at.Grow(-side * 0.08f), false, shade);
        else
            Write(fallback, rect.Position + new Vector2(0, side / 2 - 8 * _unit), 14, Ink, rect.Size.X, HorizontalAlignment.Center);
        DrawRect(rect, new Color(0.02f, 0.02f, 0.02f), filled: false, width: _unit);
    }

    // Lighter in the middle, as the studio's light on a dark wall.
    private static readonly GradientTexture2D TileGround = new()
    {
        Width = 64, Height = 64, Fill = GradientTexture2D.FillEnum.Radial, FillFrom = new Vector2(0.5f, 0.42f), FillTo = new Vector2(1.15f, 0.42f),
        Gradient = new Gradient { Colors = [new Color("565d64"), new Color("25292d")], Offsets = [0, 1] },
    };

    private void DrawCount(Rect2 rect, int count)
    {
        if (count == 0)
            return;
        var text = count.ToString();
        var width = Math.Max(19, 9 + 8 * text.Length) * _unit;
        var badge = new Rect2(rect.End.X - width - 3 * _unit, rect.Position.Y + 3 * _unit, width, 18 * _unit);
        DrawRect(badge, Lit);
        Write(text, badge.Position, 14, Dark, width, HorizontalAlignment.Center);
    }

    private void DrawTile(Rect2 rect, Tile tile)
    {
        var foot = 19 * _unit;
        DrawPicture(rect, PanelArt.Icon(tile.Prefix, tile.Level, tile.Suffix, Game.Look(Game.Player)), tile.Bitmap, tile.Short, foot: foot);
        DrawRect(new Rect2(rect.Position.X, rect.End.Y - foot, rect.Size.X, foot), new Color(0.043f, 0.047f, 0.05f, 0.88f));
        Write(tile.Price, new Vector2(rect.Position.X, rect.End.Y - 20 * _unit), 14, Amber, rect.Size.X, HorizontalAlignment.Center);
        Write(tile.Level.ToString(), rect.Position + new Vector2(5, 0) * _unit, 13, Ink);
        DrawCount(rect, tile.Ordered);
        // What sets the machines of one level apart: the sign of the weapon, bottom left above the price.
        if (WeaponSign(tile.Suffix) is { } weapon)
        {
            var badge = new Rect2(rect.Position.X + 2 * _unit, rect.End.Y - foot - 19 * _unit, 18 * _unit, 18 * _unit);
            DrawRect(badge, new Color(0.04f, 0.045f, 0.05f, 0.75f));
            Sign(weapon.Name, badge.GetCenter(), 14, weapon.Colour);
        }
    }

    private static (string Name, Color Colour)? WeaponSign(string suffix) => suffix switch
    {
        "bolt" or "hvy1" or "hvy2" or "auto" => ("bullet", new Color("ffcf6b")),
        "elec" => ("bolt", new Color("8fd0ff")),
        "flm1" => ("flame", new Color("ff9a3d")),
        "plsm" => ("drop", new Color("8dff6a")),
        "mult" or "lmis" or "nuke" => ("rocket", new Color("ff8f7a")),
        "puls" => ("pulse", new Color("7fe0ff")),
        "schg" => ("star", new Color("fff08a")),
        "trch" or "viru" => ("treach", new Color("e39bff")),
        "vort" or "ion" => ("swirl", new Color("b9a4ff")),
        "lstg" or "mstg" or "bbmb" => ("dropmine", new Color("ffcf6b")),
        "punc" => ("selfdes", new Color("ff8f7a")),
        _ => null,
    };

    private void DrawKey(Rect2 rect, Bar bar)
    {
        var icon = Path.GetFileNameWithoutExtension(bar.Icon);
        if (icon.StartsWith("selfdes", StringComparison.Ordinal))
        {
            DrawSelfDestruct(rect, icon[^1] - '0', bar);
            return;
        }
        var on = icon == "const" && _buildMenu || icon == "formsqad" && _squadrons == SquadronMode.Form;
        DrawCell(rect, on);
        // A strike weapon fills with red as it charges.
        if (bar.Charged is { } charged)
            DrawRect(new Rect2(rect.Position, new Vector2(rect.Size.X * Mathf.Clamp(charged, 0, 1), rect.Size.Y)), charged >= 1 ? new Color("c8321c") : new Color(0.55f, 0.16f, 0.1f, 0.8f));
        var ink = bar.Off ? Off : on ? Dark : Ink;
        var sign = icon.StartsWith("defco", StringComparison.Ordinal) ? "defco" : icon.StartsWith("camo", StringComparison.Ordinal) ? "camo" : icon;
        if (icon == "camoon")
            ink = new Color("8be35a");
        var middle = rect.GetCenter();
        if (sign == "defco")
        {
            // How bold it is: one, two or three bars lit; a mixed selection lights those it has.
            for (var i = 1; i <= 3; i++)
            {
                var has = icon.Contains((char)('0' + i));
                var level = 4 - i; // defco1 is the highest
                DrawRect(new Rect2(middle.X + (level * 9 - 9) * _unit, middle.Y + (10 - level * 6) * _unit, 6 * _unit, level * 6 * _unit), has ? Amber : new Color(1, 1, 1, 0.16f));
            }
            middle.X -= 13 * _unit;
        }
        if (PanelArt.Sign(sign, 24) is not null)
            Sign(sign, middle, 24, ink);
        else
            Write(bar.Label, rect.Position + new Vector2(2, 14) * _unit, 12, ink, rect.Size.X - 4 * _unit, HorizontalAlignment.Center);
        var letter = icon switch
        {
            "assemble" => KeyMap.Name(KeyMap.Act.AssemblyPoint),
            _ when sign == "defco" => KeyMap.Name(KeyMap.Act.Initiative),
            _ when bar.Hot == Key.None || !bar.Shifted && KeyMap.Taken(bar.Hot, firstPerson: false) => "",
            _ => (bar.Shifted ? "⇧" : "") + OS.GetKeycodeString(bar.Hot),
        };
        // The font has no arrow for the shift key.
        if (letter.StartsWith('⇧'))
            letter = "+" + letter[1..];
        if (letter.Length > 0)
            Write(letter, rect.Position + new Vector2(0, 1) * _unit, 11, new Color(ink, 0.65f), rect.Size.X - 4 * _unit, HorizontalAlignment.Right);
    }

    // Under yellow and black stripes while its cover is shut (frame 1); the cover slides up (2 to 7), and it flashes as it counts down (7 and 8).
    private void DrawSelfDestruct(Rect2 rect, int frame, Bar bar)
    {
        var counting = bar.Label.Any(char.IsDigit);
        DrawRect(rect, counting && frame == 8 ? new Color("ff5a3a") : new Color("7e1409"));
        Sign("selfdes", rect.GetCenter() - (counting ? new Vector2(12, 0) * _unit : Vector2.Zero), 26, Colors.White);
        if (counting)
            Write(string.Concat(bar.Label.Where(char.IsDigit)), rect.Position + new Vector2(38, 9) * _unit, 20, Colors.White);
        var cover = counting ? 0 : Mathf.Clamp((7 - frame) / 6f, 0, 1);
        if (cover > 0)
        {
            var lid = new Rect2(rect.Position, new Vector2(rect.Size.X, rect.Size.Y * cover));
            DrawRect(lid, new Color("d9a51f"));
            var stripe = 11 * _unit;
            var bounds = new[] { lid.Position, new Vector2(lid.End.X, lid.Position.Y), lid.End, new Vector2(lid.Position.X, lid.End.Y) };
            for (var x = lid.Position.X - lid.Size.Y; x < lid.End.X; x += 2 * stripe)
            {
                var band = new[] { new Vector2(x + lid.Size.Y, lid.Position.Y), new Vector2(x + lid.Size.Y + stripe, lid.Position.Y), new Vector2(x + stripe, lid.End.Y), new Vector2(x, lid.End.Y) };
                foreach (var piece in Geometry2D.IntersectPolygons(band, bounds))
                    DrawColoredPolygon(piece, new Color("17130b"));
            }
            if (frame == 1)
            {
                DrawCircle(rect.GetCenter(), 15 * _unit, new Color("a51d0d"));
                Sign("selfdes", rect.GetCenter(), 22, Colors.White);
            }
        }
        DrawRect(rect, Colors.Black, filled: false, width: _unit);
    }

    // The original's signs for hit points, armour, BMUs and the like are letters of its own font only; here they are words.
    private static string Plain(string prompt)
    {
        var text = new System.Text.StringBuilder(prompt.Length + 24);
        foreach (var c in prompt)
            text.Append((int)c switch
            {
                0x9D => "HP ",
                0x80 or 0x20AC => Lang.T("Armour") + " ",
                0x81 => "BMU ",
                0x99 or 0x2122 => "· ",
                0x9E or 0x17E => Lang.T("RP") + " ",
                0xA2 => "A",
                0xA3 => "G",
                0xA4 => "C",
                0xA5 => "[",
                0xA6 => "]",
                0x85 => "…",
                < 0x20 and not '\n' or >= 0x7F and < 0xA0 => "",
                _ => c.ToString(),
            });
        return text.ToString();
    }

    private void DrawDrawerPrompt(string prompt)
    {
        var lines = Plain(Lang.T(prompt)).Split('\n', StringSplitOptions.RemoveEmptyEntries).Select(l => l.Trim()).ToList();
        var pixels = Mathf.RoundToInt(17 * _unit);
        var left = PromptLeft;
        var width = Math.Min(lines.Max(l => Letters.GetStringSize(l, HorizontalAlignment.Left, -1, pixels).X), Size.X - left - 44 * _unit);
        var high = (12 + 23 * lines.Count) * _unit;
        var plate = new Rect2(left, Size.Y - high - 12 * _unit, width + 32 * _unit, high);
        DrawRect(plate, new Color(0.043f, 0.047f, 0.05f, 0.82f));
        DrawRect(new Rect2(plate.Position, new Vector2(4 * _unit, high)), Lit);
        for (var i = 0; i < lines.Count; i++)
            Write(lines[i], plate.Position + new Vector2(18, 5 + 23 * i) * _unit, 17, i == 0 ? Ink : Amber, width + 2);
    }
}
