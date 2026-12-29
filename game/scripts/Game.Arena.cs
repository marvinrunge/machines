using Godot;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

// An arena in the match: its keys, what the world does called out with the original's sounds, and the effects of what falls.
// Arena is the remake's own addition.
public partial class Game
{
    // Seconds between two calls that the same kind of thing lies under fire, so that a siege is not one long alarm.
    private const double AlarmEvery = 12;

    private readonly Dictionary<string, double> _alarms = [];

    /// <summary>How high above the ground the top of a building or a machine stands, as it is drawn.</summary>
    public float TopOf(Actor building) => _views.TryGetValue(building.Id, out var view)
        ? Mathf.Max(4, view.Top - ActorView.World(building.Position).Y) : 10;

    /// <summary>An arena's own keys beside a battle's: the shop, the way home and the corner map.</summary>
    private void ArenaInput(InputEvent @event)
    {
        if (KeyMap.Is(@event, KeyMap.Act.Hangar))
            OpenHangar();
        else if (KeyMap.Is(@event, KeyMap.Act.ArenaRecall))
            CallHome();
        else if (KeyMap.Is(@event, KeyMap.Act.ArenaMap))
        {
            _hud.Radar.Whole = !_hud.Radar.Whole;
            _audio.PlayGui("gui/sounds/listclik.wav");
        }
    }

    /// <summary>The way home is called, or called off while it is under way.</summary>
    private void CallHome()
    {
        if (World.Wired?.Heroes.GetValueOrDefault(Me) is not { } state || World.ArenaHeroOf(Me) is not { } hero)
            return;
        if (hero.RecallAt is null && World.WhyNoRecall(state) is { } why)
        {
            RunRefused(HangarText.Reason(why));
            return;
        }
        Issue(new WiredRecallCommand(Player, hero.RecallAt is null));
    }

    private bool Alarm(string what)
    {
        var now = Time.GetTicksMsec() / 1000.0;
        if (_alarms.TryGetValue(what, out var last) && now - last < AlarmEvery)
            return false;
        _alarms[what] = now;
        return true;
    }

    /// <summary>What the world did in an arena, called out, floated up, heard and seen.</summary>
    private void ShowArenaEvents(WiredHud hud, int own)
    {
        if (World.Arena is not { } arena || World.Battle is not { } run)
            return;
        foreach (var e in World.Events)
        {
            var at = ActorView.World(e.Position);
            ShowSkillEvent(hud, e, at);
            switch (e.Kind)
            {
                case GameEventKind.ArenaWave when e.Other == 1:
                    hud.Call(Lang.T("The troops set out"), Lang.T("Go with them: turrets fire at troops first"), MenuTheme.Glow, 3);
                    _audio.PlayGui("gui/sounds/ctrlpon.wav");
                    break;
                case GameEventKind.ArenaBuildingFell when e.Other is { } loser && ArenaPlaceOf(e.Detail) is var (kind, lane):
                    BuildingFalls(hud, at, kind, lane, loser == own);
                    if (e.By == Me)
                        hud.Float(at + Vector3.Up * 6, Lang.T("{0} destroyed", WiredHud.BuildingName(kind)));
                    break;
                case GameEventKind.ArenaUnderAttack when e.Other == own && ArenaPlaceOf(e.Detail) is var (kind, lane) && Alarm(e.Detail ?? ""):
                    var where = lane < 0 ? WiredHud.BuildingName(kind) : $"{WiredHud.BuildingName(kind)}, {WiredHud.PlaceName(arena.Map.Lanes[lane].Name)}";
                    _hud.Message(Lang.T("Under attack: {0}", where));
                    if (kind is ArenaKind.Core or ArenaKind.Gate)
                        _audio.PlayGui("gui/sounds/hpcritic.wav");
                    break;
                case GameEventKind.ArenaPointTaken when e.Other is { } taker && int.TryParse(e.Detail, out var index):
                    var ours = taker == own;
                    var name = WiredHud.PlaceName(arena.Points[index].Place.Name);
                    hud.Call(ours ? Lang.T("{0} is yours", name) : Lang.T("The enemy holds {0}", name),
                        Lang.T(ours ? "More damage and credits for the whole team" : "More damage and credits for them"), ours ? MenuTheme.Glow : HudInk.Danger, 2.2f);
                    _audio.PlayGui(ours ? "gui/sounds/taskmach.wav" : "gui/sounds/hpcritic.wav");
                    _effects.LocatePulse(at, arena.Points[index].Place.Radius * 1.6f, ours ? MenuTheme.Glow : HudInk.Danger);
                    break;
                case GameEventKind.ArenaPointLost when e.Other == own && int.TryParse(e.Detail, out var lost):
                    _hud.Message(Lang.T("{0} is lost", WiredHud.PlaceName(arena.Points[lost].Place.Name)));
                    _audio.PlayGui("gui/sounds/ctrlpoff.wav");
                    break;
                case var _ when World.Growing && ShowBossEvent(hud, e, at, own):
                    break;
                case GameEventKind.ArenaBossCame:
                    hud.Call(Lang.T("The boss is here"), Lang.T("Whoever beats it: {0} s more damage for the team and its troops", (int)ArenaBalance.BossBoost), HudInk.Gold, 3.2f);
                    _audio.PlayGui("gui/sounds/waypoint.wav");
                    _effects.LocatePulse(at, 40, HudInk.Gold);
                    break;
                case GameEventKind.ArenaBossFell when e.Other is { } winner:
                    hud.Call(Lang.T(winner == own ? "Your team beat the boss" : "The enemy beat the boss"),
                        Lang.T(winner == own ? "Push now: {0} s of more damage" : "Hold out for {0} s", (int)ArenaBalance.BossBoost), winner == own ? HudInk.Gold : HudInk.Danger, 3.2f);
                    _audio.PlayGui(winner == own ? "gui/sounds/taskmach.wav" : "gui/sounds/hpcritic.wav");
                    CameraRig.Shake(at, 0.5f, 0.8f);
                    break;
                case GameEventKind.ArenaLevelUp:
                    if (World.Find<Machine>(e.Actor) is { } grown && _views.TryGetValue(grown.Id, out var view))
                        _effects.LocatePulse(view.Centre, grown.Radius * 2.5f, HudInk.Gold);
                    if (e.Player == Me)
                    {
                        hud.Float(at + Vector3.Up * 4, Lang.T("Level {0}", e.Detail ?? ""), Colors.White);
                        _audio.PlayGui("gui/sounds/stats.wav");
                    }
                    break;
                case GameEventKind.ArenaPaid when e.Player == Me:
                    hud.Float(at + Vector3.Up * 2, $"+{Lang.T("{0} Cr", e.Detail ?? "")}");
                    break;
                case GameEventKind.ArenaRecall:
                    ShowRecall(e, at);
                    break;
            }
        }
    }

    /// <summary>What a building's event says of it: its kind and its lane, -1 in a base.</summary>
    private static (ArenaKind Kind, int Lane) ArenaPlaceOf(string? detail) =>
        detail?.Split(':') is [var kind, var lane] && Enum.TryParse<ArenaKind>(kind, out var parsed) && int.TryParse(lane, out var number) ? (parsed, number) : (ArenaKind.Tower, -1);

    /// <summary>A building falls: louder and wider the more it means.</summary>
    private void BuildingFalls(WiredHud hud, Vector3 at, ArenaKind kind, int lane, bool ours)
    {
        var place = lane < 0 ? "" : WiredHud.PlaceName(World.Arena!.Map.Lanes[lane].Name);
        var (title, line) = (kind, ours) switch
        {
            (ArenaKind.Gate, true) => (Lang.T("Your military factory has fallen"), Lang.T("{0}: their troops there grow stronger, and your pod lies open", place)),
            (ArenaKind.Gate, false) => (Lang.T("Enemy military factory destroyed"), Lang.T("{0}: your troops there grow stronger, and their pod lies open", place)),
            (ArenaKind.Tower, true) => (Lang.T("You lost a turret"), place),
            (ArenaKind.Tower, false) => (Lang.T("Enemy turret destroyed"), place),
            (ArenaKind.BaseTower, true) => (Lang.T("You lost a turret at the pod"), ""),
            (ArenaKind.BaseTower, false) => (Lang.T("Enemy turret at the pod destroyed"), ""),
            _ => ("", ""),
        };
        // The core's fall is the battle's end, which has its own call.
        if (title.Length > 0)
            hud.Call(title, line.Length > 0 ? line : null, ours ? HudInk.Danger : MenuTheme.Glow, kind == ArenaKind.Gate ? 3.6f : 2.4f);
        _audio.PlayGui(ours ? "gui/sounds/hpcritic.wav" : "gui/sounds/taskmach.wav");
        var size = kind switch { ArenaKind.Core => 26f, ArenaKind.Gate => 17f, _ => 9f };
        _effects.Explosion(at + Vector3.Up * 3, size);
        _effects.SparkShower(at + Vector3.Up * 5, Vector3.Up, 40);
        CameraRig.Shake(at, kind == ArenaKind.Core ? 1.4f : kind == ArenaKind.Gate ? 0.9f : 0.5f, kind == ArenaKind.Core ? 2.5f : 1.1f);
    }

    /// <summary>A hero called home: a ring that draws in where it stands, and a flash at both ends once it goes.</summary>
    private void ShowRecall(GameEvent e, Vector3 at)
    {
        var ice = HudInk.Ice;
        switch (e.Detail)
        {
            case "start":
                _effects.LocatePulse(at, 9, ice);
                if (e.Player == Me)
                    _audio.PlayGui("gui/sounds/ctrlpon.wav");
                break;
            case "broken":
                if (e.Player == Me)
                {
                    RunRefused(Lang.T("The way home was broken off"));
                    _audio.PlayGui("gui/sounds/ctrlpoff.wav");
                }
                break;
            case "home":
                _effects.LocatePulse(at, 14, ice);
                _audio.Play("SID_ENTERED_APC", at);
                if (World.Find<Machine>(e.Actor) is { } home)
                    _effects.LocatePulse(ActorView.World(home.Position), 14, ice);
                if (_views.TryGetValue(e.Actor, out var view))
                    view.TeleportAway();
                break;
        }
    }
}
