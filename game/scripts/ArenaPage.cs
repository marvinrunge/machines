using Godot;
using Machines.Import.Model;
using Machines.Net;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The arena as the main menu opens it: the hangar's screen over an <see cref="ArenaDraftDesk"/> with the lines to choose
/// from, the player's name and the team's colour over the values, and below it all the map, the bots, the view and the way in. In
/// an arena room it is the same page over the room's settings, and its way in is Ready. Arena is the remake's own addition.
/// </summary>
public static class ArenaPage
{
    /// <summary>What an arena asks of the player, in a sentence: the opening's goal line.</summary>
    public static string Goal => Lang.T("Break through a lane and destroy the enemy pod");

    /// <summary>An arena map's name in the player's language.</summary>
    public static string MapName(string scenario) => ArenaCatalogue.Ground(scenario) is { } ground ? TranslationServer.Translate(ground.Name, "arena") : scenario;

    /// <summary>How well the bots play, in a word.</summary>
    public static string BotsName(ArenaBots bots) => Lang.T(bots switch { ArenaBots.Easy => "Easy", ArenaBots.Hard => "Hard", _ => "Normal" });

    /// <summary>The page; for an arena <paramref name="room"/> it goes back to the room.</summary>
    public static HangarPage Page(MenuScreens screens, RoomState? room = null)
    {
        var desk = new ArenaDraftDesk(Paths.Data, screens.Assets);
        void Back()
        {
            if (room is null)
            {
                screens.ShowSinglePlayer();
                return;
            }
            MultiplayerPage.FromPod(ready: false);
            screens.ShowRoom();
        }
        var page = new HangarPage(desk, Back, page => Plate(page, room is not null), page => room is null ? Bar(page, screens) : RoomBar(page, screens, room));
        if (room is null && !ArenaSettings.Told)
            page.Announce(Lang.T("New here? The rules explain how an arena is played."));
        return page;
    }

    /// <summary>The player's hero for an arena as the settings have it; the race is the seat's.</summary>
    public static BattleHero Hero(Race race) => new(race, BattleDraft.ShortName(NetLink.OfflineName), ArenaSettings.Machine, ArenaLines.StartKit(ArenaSettings.Variant))
    {
        Paint = ArenaSettings.Paint, Variant = ArenaSettings.Variant.Id,
    };

    /// <summary>The name, the team's colour and what the machine is for.</summary>
    private static Control Plate(HangarPage page, bool room)
    {
        var rows = MenuPage.Column(8);
        if (!room)
        {
            // In a room the seats have the colours.
            var lamps = new List<ColourLamp>();
            var row = MenuPage.Line(8);
            row.Alignment = BoxContainer.AlignmentMode.Center;
            foreach (var race in ArenaSettings.Colours)
            {
                var lamp = new ColourLamp { Colour = HangarCreation.Colours.First(c => c.Race == race).Colour, On = race == ArenaSettings.Colour };
                lamp.Pressed += () =>
                {
                    ArenaSettings.Colour = race;
                    for (var i = 0; i < lamps.Count; i++)
                        lamps[i].On = ArenaSettings.Colours[i] == race;
                    page.Recompose();
                };
                lamps.Add(lamp);
                row.AddChild(lamp);
            }
            rows.AddChild(row);
        }
        var desk = (ArenaDraftDesk)page.Desk;
        var name = MenuTheme.Label("", 24, MenuTheme.Bright);
        var about = MenuTheme.Paragraph("", 15, MenuTheme.Text);
        foreach (var label in new[] { name, about })
            label.AutoTranslateMode = Node.AutoTranslateModeEnum.Disabled;
        rows.AddChild(name);
        rows.AddChild(about);

        // What it is armed with, for the whole match; a line with one kind of weapon has nothing to choose.
        var weapons = new ChipChoice([""]) { Name = "Weapons", CustomMinimumSize = new Vector2(0, 50), SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
        weapons.ItemSelected += at =>
        {
            desk.Variant = ArenaSettings.Line.Variants[at];
            page.Refresh();
        };
        var armed = Titled("Weapons, for the whole match", weapons);
        rows.AddChild(armed);

        // The line's three machines, to be looked at: the match begins with the first.
        var stages = MenuPage.Line(6);
        var steps = new List<ChipButton>();
        for (var i = 0; i < ArenaLines.Stages; i++)
        {
            var stage = i;
            var step = MenuPage.Button("", () =>
            {
                desk.Stage = stage;
                page.Refresh();
            }, 54, 16);
            step.AutoTranslateMode = Node.AutoTranslateModeEnum.Disabled;
            step.SizeFlagsHorizontal = Control.SizeFlags.ExpandFill;
            steps.Add(step);
            stages.AddChild(step);
        }
        rows.AddChild(Titled("Grows at levels 5 and 9", stages));
        var skills = new ArenaSkillRows();
        rows.AddChild(skills);
        void Show()
        {
            var (line, variant) = (ArenaSettings.Line, ArenaSettings.Variant);
            name.Text = $"{Lang.T(line.Name)}  ·  {ArenaDesk.Role(line)}";
            about.Text = Lang.T(line.About);
            weapons.SetItems(line.Variants.Select(v => Lang.T(v.Name)), line.Variants.ToList().IndexOf(variant));
            armed.Visible = line.Variants.Count > 1;
            for (var i = 0; i < steps.Count; i++)
            {
                steps[i].Text = HangarText.Name(line.Stages[i].Chassis);
                steps[i].Modulate = i == desk.Stage ? Colors.White : new Color(1, 1, 1, 0.5f);
            }
            skills.Show(line, variant);
        }
        rows.AddChild(new PodWatch(() => HashCode.Combine(ArenaSettings.Machine, ArenaSettings.Variant.Id, desk.Stage), Show));
        Show();
        return rows;
    }

    private static Control Titled(string title, Control choice)
    {
        var column = MenuPage.Column(4, MenuTheme.Label(title, 17, MenuTheme.Dim), choice);
        column.SizeFlagsVertical = Control.SizeFlags.ShrinkCenter;
        return column;
    }

    private static TextureRect Picture(string scenario, ClassicAssets assets) => new()
    {
        Texture = MapPicture(scenario, assets),
        CustomMinimumSize = new Vector2(80, 54),
        ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize,
        StretchMode = TextureRect.StretchModeEnum.KeepAspectCentered,
        SizeFlagsVertical = Control.SizeFlags.ShrinkCenter,
    };

    public static Texture2D? MapPicture(string scenario, ClassicAssets assets) =>
        MiniMaps.For(scenario) ?? (ArenaCatalogue.Ground(scenario) is { } ground ? assets.PlanetMap(ground.Planet) : null);

    private static ChipButton BackButton(HangarPage page)
    {
        var back = MenuPage.Button("Back", page.Back, 72, 26);
        back.CustomMinimumSize = new Vector2(130, 72);
        back.SizeFlagsVertical = Control.SizeFlags.ShrinkCenter;
        return back;
    }

    private static ChipButton RulesButton(MenuScreens screens, Action back)
    {
        var rules = MenuPage.Button("The rules", () => screens.ShowArenaRules(back), 62, 20);
        rules.CustomMinimumSize = new Vector2(170, 62);
        rules.SizeFlagsVertical = Control.SizeFlags.ShrinkEnd;
        return rules;
    }

    /// <summary>The chip under it all: back, the arena to play, the rules, and the way in.</summary>
    private static Control Bar(HangarPage page, MenuScreens screens)
    {
        var chip = new ChipPanel { Padding = 10 };
        var row = MenuPage.Line(14);
        row.AddChild(BackButton(page));

        var maps = ArenaCatalogue.Maps.ToList();
        var map = new ChipChoice(maps.Select(m => MapName(m.Scenario)), Math.Max(0, maps.FindIndex(m => m.Scenario == ArenaSettings.Map))) { CustomMinimumSize = new Vector2(290, 62) };
        var picture = Picture(ArenaSettings.Map, screens.Assets);
        var bots = new ChipChoice(Enum.GetValues<ArenaBots>().Select(BotsName), (int)ArenaSettings.Bots) { CustomMinimumSize = new Vector2(190, 62) };
        var view = new ChipChoice([Lang.T("Third person"), Lang.T("First person")], GameOptions.ThirdPerson ? 0 : 1) { CustomMinimumSize = new Vector2(230, 62) };
        void Show()
        {
            picture.Texture = MapPicture(ArenaSettings.Map, screens.Assets);
            page.Bar = Detail(ArenaSettings.Map, ArenaSettings.Bots);
        }
        map.ItemSelected += at => { ArenaSettings.Map = maps[at].Scenario; Show(); };
        bots.ItemSelected += at => { ArenaSettings.Bots = (ArenaBots)at; Show(); };
        view.ItemSelected += at => GameOptions.ThirdPerson = at == 0;
        row.AddChild(Titled("Map", map));
        row.AddChild(picture);
        row.AddChild(Titled("Bots", bots));
        row.AddChild(Titled("View", view));
        row.AddChild(RulesButton(screens, screens.ShowArena));
        var fight = MenuPage.Button("Into the arena", () => Start(page.GetTree()), 72, 24);
        fight.CustomMinimumSize = new Vector2(280, 72);
        fight.SizeFlagsVertical = Control.SizeFlags.ShrinkCenter;
        fight.SizeFlagsHorizontal = Control.SizeFlags.ShrinkEnd | Control.SizeFlags.Expand;
        row.AddChild(fight);
        chip.AddChild(row);
        Show();
        return chip;
    }

    /// <summary>The chip under it all in an arena room: back to the room, the room's arena as its host set it, and Ready.</summary>
    private static Control RoomBar(HangarPage page, MenuScreens screens, RoomState room)
    {
        var chip = new ChipPanel { Padding = 10 };
        var row = MenuPage.Line(22);
        row.AddChild(BackButton(page));
        Control Told(string title, string value, float width)
        {
            var text = MenuTheme.Label(value, 22, MenuTheme.Text);
            text.AutoTranslateMode = Node.AutoTranslateModeEnum.Disabled;
            text.ClipText = title == "Room";
            text.CustomMinimumSize = new Vector2(width, 0);
            return Titled(title, text);
        }
        var bots = room.Options.Battle?.Arena?.Bots ?? ArenaBots.Normal;
        row.AddChild(Told("Room", room.Name, 280));
        row.AddChild(Picture(room.Scenario, screens.Assets));
        row.AddChild(Told("Map", MapName(room.Scenario), 240));
        row.AddChild(Told("Bots", BotsName(bots), 110));
        row.AddChild(RulesButton(screens, () => screens.ShowPod(room)));
        page.Bar = $"{room.Name} · {Detail(room.Scenario, bots)}";
        var ready = MenuPage.Button("Ready", () =>
        {
            MultiplayerPage.FromPod(ready: true);
            screens.ShowRoom();
        }, 72, 26);
        ready.CustomMinimumSize = new Vector2(230, 72);
        ready.SizeFlagsVertical = Control.SizeFlags.ShrinkCenter;
        ready.SizeFlagsHorizontal = Control.SizeFlags.ShrinkEnd | Control.SizeFlags.Expand;
        row.AddChild(ready);
        chip.AddChild(row);
        return chip;
    }

    /// <summary>The loading screen's title for an arena.</summary>
    public static string Title => Lang.T("Arena");

    /// <summary>An arena in a line: three against three, the map and the bots.</summary>
    public static string Detail(string scenario, ArenaBots bots) => $"{Lang.T("3 against 3")}   ·   {MapName(scenario)}   ·   {Lang.T("Bots: {0}", BotsName(bots))}";

    /// <summary>The in-game menu's briefing for an arena: what is played, and how, in the rules' words.</summary>
    public static string Briefing(BattleOptions battle, string scenario) =>
        string.Join("\n\n", new[] { Detail(scenario, battle.Arena?.Bots ?? ArenaBots.Normal), Goal }.Concat(Rules().Select(r => $"{r.Head}: {r.Text}")));

    /// <summary>How an arena is played, in a few short parts.</summary>
    public static IReadOnlyList<(string Head, string Text)> Rules() =>
    [
        (Lang.T("Goal"), Lang.T("Destroy the enemy pod. It is shielded until one of its two military factories has fallen, and in each lane the turrets fall before the factory.")),
        (Lang.T("Troops"), Lang.T("Every {0} seconds troops set out from both bases and march down both lanes. Attack turrets together with them: turrets fire at troops first, and without troops near by a building takes far less damage.", (int)ArenaBalance.WaveEvery)),
        (Lang.T("Turrets"), Lang.T("A turret turns on you if you hit an enemy hero under it, and hits harder each time. A fallen military factory makes the attackers' troops in that lane stronger.")),
        (Lang.T("Middle"), Lang.T("Hold a point by standing in its circle for {0} seconds: the whole team deals more damage and earns more.", (int)ArenaBalance.CaptureTime)),
        (Lang.T("Bosses"), Lang.T("Bumblebee and Gorilla take turns between the points, the first after {0} minutes. Leave the ground they mark before it is struck, and hit them only from inside their circle. Gorilla is weak at its back, where a sign glows after its attacks: its fall means more damage. Bumblebee is weak while its blue ball charges and when it has landed: its fall makes the team faster.",
            (int)(ArenaBalance.BossFirst / 60))),
        (Lang.T("Growing"), Lang.T("At levels 5 and 9 your hero becomes the next machine of its line, once it has not been hit for {0} s or is at its pod. Each time you choose one of two upgrades for its abilities with {1} and {2}.",
            (int)ArenaPower.ChangeQuiet, KeyMap.Name(KeyMap.Act.Choice1), KeyMap.Name(KeyMap.Act.Choice2))),
        (Lang.T("Abilities"), Lang.T("Each line has two abilities on {0} and {1}, and a great one on {2} from the second machine on. Hold the key to see where it goes, let go to use it; another ability's key calls it off.",
            KeyMap.Name(KeyMap.Act.Ability1), KeyMap.Name(KeyMap.Act.Ability2), KeyMap.Name(KeyMap.Act.Special))),
        (Lang.T("Shop"), Lang.T("Credits come by themselves, and for heroes, troops and buildings that fall near you. Spend them at your own pod ({0}), or while you are down. The way home is on {1}.",
            KeyMap.Name(KeyMap.Act.Hangar), KeyMap.Name(KeyMap.Act.ArenaRecall))),
        (Lang.T("Hero down"), Lang.T("Whoever falls stands at the pod again after a few seconds, later in the match after up to {0} seconds. Nothing carries over: everyone starts each arena at level 1.", 30)),
    ];

    /// <summary>
    /// The match against the computer as the settings have it: the player with two bots against three. Blue is the other side's
    /// seat, any other colour is worn on the first side's, as a colour belongs to one team only.
    /// </summary>
    public static MatchRequest Request(string scenario, ArenaBots bots, Race colour, BattleHero? hero, bool watch, int level = 1, string? boss = null, bool proving = false, string? foe = null)
    {
        var settled = new BattleOptions { Arena = new ArenaOptions { Bots = bots, Growth = true, TurretSize = ArenaCatalogue.TurretSize, Level = level, Boss = boss, Proving = proving } };
        var map = ArenaCatalogue.MapFor(settled, scenario)!;
        var side = colour == map.TeamB[0] ? map.TeamB[0] : map.TeamA[0];
        var me = PlayerId.Of(side);
        List<BattleHero> given = hero is null || watch ? [] : [hero with { Race = side, Player = me }];
        // For automated checks: a bot of a line that would not come by itself.
        if (ArenaLines.Find(foe) is { } line && (side == map.TeamB[0] ? map.TeamA[0] : map.TeamB[0]) is var other)
            given.Add(new BattleHero(other, BattleBots.TeamName(side == map.TeamB[0] ? 0 : 1, 0), line.Chassis, [], Bot: true) { Player = PlayerId.Of(other) });
        var options = ArenaCatalogue.Compose(ArenaCatalogue.Settled(settled with { TeamA = map.TeamA, TeamB = map.TeamB }), given);
        var request = MatchRequest.ForBattle(map, options, me, watch);
        if (side == colour)
            return request;
        var colours = request.Starts.Colours.ToDictionary(c => c.Key, c => c.Value);
        colours[side] = colour;
        return request with { Starts = request.Starts with { Colours = colours } };
    }

    /// <summary>The proving ground: the map, the colours and the machine last chosen for an arena.</summary>
    public static MatchRequest ProvingRequest() =>
        Request(ArenaSettings.Map, ArenaSettings.Bots, ArenaSettings.Colour, Hero(Race.Red), watch: false, proving: true);

    /// <summary>
    /// For automated checks: MACHINES_ARENA=&lt;map&gt;[,machine=&lt;chassis or line&gt;][,variant=&lt;id&gt;][,bots=easy|normal|hard][,colour=&lt;race&gt;]
    /// [,level=&lt;n&gt;][,boss=gorilla|bumblebee][,foe=&lt;line&gt;][,watch] starts an arena straight away, "level" with every hero at that level, "boss" with that
    /// boss first and soon, "watch" with a bot in the player's seat too; "proving" is the proving ground.
    /// </summary>
    public static MatchRequest FromEnvironment(string setting, HeroPaint? paint)
    {
        var parts = setting.Split(',', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries);
        if (parts.Length == 0 || ArenaCatalogue.Ground(parts[0]) is not { } ground)
            throw new ArgumentException($"MACHINES_ARENA: no arena '{(parts.Length > 0 ? parts[0] : "")}'; the maps are {string.Join(", ", ArenaCatalogue.Maps.Select(m => m.Scenario))}");
        var values = parts.Skip(1).Select(p => p.Split('=', 2)).Where(p => p.Length == 2).ToDictionary(p => p[0].ToLowerInvariant(), p => p[1]);
        var line = ArenaLines.Of(values.GetValueOrDefault("machine")) ?? ArenaLines.Find(values.GetValueOrDefault("machine")) ?? ArenaLines.All[0];
        var variant = line.Variant(values.GetValueOrDefault("variant"));
        var level = int.TryParse(values.GetValueOrDefault("level"), out var from) ? from : 1;
        var bots = Enum.TryParse<ArenaBots>(values.GetValueOrDefault("bots"), true, out var strength) ? strength : ArenaBots.Normal;
        var colour = Enum.TryParse<Race>(values.GetValueOrDefault("colour"), true, out var race) && ArenaSettings.Colours.Contains(race) ? race : Race.Red;
        var hero = new BattleHero(Race.Red, BattleDraft.ShortName(NetLink.OfflineName), line.Chassis, ArenaLines.StartKit(variant)) { Paint = paint, Variant = variant.Id };
        return Request(ground.Scenario, bots, colour, hero, parts.Contains("watch"), level, values.GetValueOrDefault("boss"), parts.Contains("proving"), values.GetValueOrDefault("foe"));
    }

    private static void Start(SceneTree tree)
    {
        MatchRequest.Current = Request(ArenaSettings.Map, ArenaSettings.Bots, ArenaSettings.Colour, Hero(Race.Red), watch: false);
        LoadingScreen.Show(tree, Title, Detail(ArenaSettings.Map, ArenaSettings.Bots).ToUpperInvariant());
    }
}

/// <summary>How an arena is played, on a page of its own: the map with all that stands on it, and the rules beside it.</summary>
public partial class ArenaRulesPage(ClassicAssets assets, string scenario, Action back) : MenuPage(back)
{
    protected override void Build()
    {
        ArenaSettings.Told = true;
        var column = Column(18);
        AddChild(column);
        column.AddChild(Heading("How an arena is played"));
        var row = Line(22);
        row.SizeFlagsVertical = SizeFlags.ExpandFill;
        column.AddChild(row);
        var left = new ChipPanel { Padding = 14, SizeFlagsHorizontal = SizeFlags.ExpandFill, SizeFlagsStretchRatio = 1.15f };
        var ground = Paths.Data.LoadPlanet(ArenaCatalogue.Ground(scenario)!.Planet).Surface;
        left.AddChild(new ArenaPlan(ArenaMap.Load(Paths.Data, scenario), ArenaPage.MapPicture(scenario, assets), new Vector2(ground.Width, ground.Depth)));
        row.AddChild(left);
        var right = new ChipPanel { Padding = 22, SizeFlagsHorizontal = SizeFlags.ExpandFill };
        var scroll = new ScrollContainer { HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled };
        var rules = Column(14);
        rules.SizeFlagsHorizontal = SizeFlags.ExpandFill;
        foreach (var (head, text) in ArenaPage.Rules())
        {
            var title = MenuTheme.Label(head, 24, MenuTheme.Bright);
            var body = MenuTheme.Paragraph(text, 19, MenuTheme.Text);
            title.AutoTranslateMode = body.AutoTranslateMode = AutoTranslateModeEnum.Disabled;
            rules.AddChild(Column(3, title, body));
        }
        scroll.AddChild(rules);
        right.AddChild(scroll);
        row.AddChild(right);
        var foot = Line(20);
        var leave = Button("Back", Back, 72, 28);
        leave.CustomMinimumSize = new Vector2(260, 72);
        foot.AddChild(leave);
        column.AddChild(foot);
        SwitchOn();
        Focus(leave);
    }
}
