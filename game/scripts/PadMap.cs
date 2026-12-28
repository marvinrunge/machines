using Godot;

namespace Machines.Game;

/// <summary>
/// What the buttons of a gamepad do while a machine is driven, for each kind of match (<see cref="Set"/>): every action of
/// <see cref="KeyMap"/> a match has use for lies on a button, or on one with the left shoulder held (<see cref="Chord"/>).
/// The player can change them (<see cref="PadPage"/>); the choices are kept in <c>user://settings.cfg</c> under
/// <c>[pad_run]</c>, <c>[pad_battle]</c>, <c>[pad_story]</c> and <c>[pad_drive]</c>. The sticks (move and look) and Start (menus)
/// are fixed, and in a story the sticks' clicks: sprint and creep.
/// </summary>
public static class PadMap
{
    private const string Settings = "user://settings.cfg";

    /// <summary>The triggers, as buttons beside Godot's own numbers.</summary>
    public const int LeftTrigger = 100, RightTrigger = 101;

    /// <summary>The button that gives the others a second use while it is held.</summary>
    public const int Layer = (int)JoyButton.LeftShoulder;

    public enum Set { Run, Battle, Story, Drive }

    /// <summary>A button, alone or with <see cref="Layer"/> held.</summary>
    public readonly record struct Chord(int Button, bool Layered = false)
    {
        public override string ToString() => (Layered ? ButtonName(Layer) + "+" : "") + ButtonName(Button);
    }

    private static Chord B(JoyButton button, bool layered = false) => new((int)button, layered);

    private static readonly Dictionary<Set, (KeyMap.Act Act, Chord Chord)[]> Defaults = new()
    {
        [Set.Run] =
        [
            (KeyMap.Act.FireLeft, new(LeftTrigger)), (KeyMap.Act.FireRight, new(RightTrigger)), (KeyMap.Act.FireTop, B(JoyButton.RightShoulder)),
            (KeyMap.Act.Dash, B(JoyButton.A)), (KeyMap.Act.Ability1, B(JoyButton.X)), (KeyMap.Act.Ability2, B(JoyButton.Y)), (KeyMap.Act.Special, B(JoyButton.B)),
            (KeyMap.Act.SquadAttack, B(JoyButton.DpadUp)), (KeyMap.Act.SquadHold, B(JoyButton.DpadDown)),
            (KeyMap.Act.SquadFollow, B(JoyButton.DpadLeft)), (KeyMap.Act.SquadBack, B(JoyButton.DpadRight)),
            (KeyMap.Act.ChaseView, B(JoyButton.RightStick)), (KeyMap.Act.AutoGuns, B(JoyButton.LeftStick)), (KeyMap.Act.Hangar, B(JoyButton.Back)),
        ],
        [Set.Battle] =
        [
            (KeyMap.Act.FireLeft, new(LeftTrigger)), (KeyMap.Act.FireRight, new(RightTrigger)), (KeyMap.Act.FireTop, B(JoyButton.RightShoulder)),
            (KeyMap.Act.Dash, B(JoyButton.A)), (KeyMap.Act.Ability1, B(JoyButton.X)), (KeyMap.Act.Ability2, B(JoyButton.Y)), (KeyMap.Act.Special, B(JoyButton.B)),
            (KeyMap.Act.ArenaMap, B(JoyButton.DpadUp)), (KeyMap.Act.ArenaRecall, B(JoyButton.DpadDown)),
            (KeyMap.Act.Choice1, B(JoyButton.DpadLeft)), (KeyMap.Act.Choice2, B(JoyButton.DpadRight)), (KeyMap.Act.Bought, B(JoyButton.X, true)),
            (KeyMap.Act.ChaseView, B(JoyButton.RightStick)), (KeyMap.Act.AutoGuns, B(JoyButton.LeftStick)), (KeyMap.Act.Hangar, B(JoyButton.Back)),
        ],
        [Set.Story] =
        [
            (KeyMap.Act.FireLeft, new(LeftTrigger)), (KeyMap.Act.FireRight, new(RightTrigger)), (KeyMap.Act.FireTop, B(JoyButton.RightShoulder)),
            (KeyMap.Act.Use, B(JoyButton.Y)), (KeyMap.Act.Dash, B(JoyButton.A)), (KeyMap.Act.Scan, B(JoyButton.B)),
            (KeyMap.Act.Ability1, B(JoyButton.X)), (KeyMap.Act.Ability2, B(JoyButton.X, true)), (KeyMap.Act.Light, B(JoyButton.B, true)),
            (KeyMap.Act.GruntFollow, B(JoyButton.DpadLeft)), (KeyMap.Act.GruntWait, B(JoyButton.DpadRight)),
            (KeyMap.Act.GruntDistract, B(JoyButton.DpadUp)), (KeyMap.Act.GruntCarry, B(JoyButton.DpadDown)),
            (KeyMap.Act.SquadStrike, B(JoyButton.DpadUp, true)), (KeyMap.Act.Recall, B(JoyButton.DpadDown, true)),
            (KeyMap.Act.Log, B(JoyButton.DpadLeft, true)), (KeyMap.Act.DroneView, B(JoyButton.DpadRight, true)),
            (KeyMap.Act.Map, B(JoyButton.Back)), (KeyMap.Act.Hangar, B(JoyButton.Y, true)),
        ],
        [Set.Drive] =
        [
            (KeyMap.Act.FireLeft, new(LeftTrigger)), (KeyMap.Act.FireRight, new(RightTrigger)), (KeyMap.Act.FireTop, B(JoyButton.RightShoulder)),
            (KeyMap.Act.CentreView, B(JoyButton.X)), (KeyMap.Act.FirstPerson, B(JoyButton.Y)),
        ],
    };

    private static readonly Dictionary<Set, Dictionary<KeyMap.Act, Chord>> Read = [];

    /// <summary>The actions a kind of match has on the pad, in the page's order.</summary>
    public static IEnumerable<KeyMap.Act> Acts(Set set) => Defaults[set].Select(entry => entry.Act);

    private static string Section(Set set) => "pad_" + set.ToString().ToLowerInvariant();

    private static Dictionary<KeyMap.Act, Chord> Of(Set set)
    {
        if (Read.TryGetValue(set, out var read))
            return read;
        read = Defaults[set].ToDictionary(entry => entry.Act, entry => entry.Chord);
        var config = new ConfigFile();
        if (config.Load(Settings) == Error.Ok && config.HasSection(Section(set)))
        {
            var kept = new Dictionary<KeyMap.Act, Chord>(read);
            foreach (var act in Acts(set))
            {
                var value = (int)config.GetValue(Section(set), act.ToString(), Pack(read[act]));
                kept[act] = new Chord(value % 1000, value >= 1000);
            }
            // A file changed by hand that puts two actions on one button, or one on a button that is not free, counts for nothing.
            if (kept.Values.Distinct().Count() == kept.Count && kept.Values.All(chord => !Refuses(set, chord)))
                read = kept;
        }
        return Read[set] = read;
    }

    private static int Pack(Chord chord) => chord.Button + (chord.Layered ? 1000 : 0);

    /// <summary>The button an action lies on, if this kind of match has it.</summary>
    public static Chord? ChordOf(Set set, KeyMap.Act act) => Of(set).TryGetValue(act, out var chord) ? chord : null;

    /// <summary>What a button does; with the layer held its second use, or its first where it has no second.</summary>
    public static KeyMap.Act? ActOf(Set set, int button, bool layer)
    {
        KeyMap.Act? plain = null;
        foreach (var (act, chord) in Of(set))
        {
            if (chord.Button != button)
                continue;
            if (chord.Layered == layer)
                return act;
            if (!chord.Layered)
                plain = act;
        }
        return plain;
    }

    /// <summary>Whether a button keeps a use of its own.</summary>
    public static bool Refuses(Set set, Chord chord) => chord.Button is Layer or (int)JoyButton.Start or (int)JoyButton.Guide or < 0
        || set == Set.Story && chord.Button is (int)JoyButton.LeftStick or (int)JoyButton.RightStick;

    /// <summary>Puts an action on a button; the one that had it takes this one's old button, and is returned.</summary>
    public static KeyMap.Act? Change(Set set, KeyMap.Act act, Chord chord)
    {
        var map = Of(set);
        if (map[act] == chord)
            return null;
        KeyMap.Act? swapped = null;
        foreach (var (other, its) in map)
        {
            if (its == chord)
                swapped = other;
        }
        if (swapped is { } gave)
            map[gave] = map[act];
        map[act] = chord;
        var config = new ConfigFile();
        config.Load(Settings);
        foreach (var (each, its) in map)
            config.SetValue(Section(set), each.ToString(), Pack(its));
        config.Save(Settings);
        return swapped;
    }

    /// <summary>Every button back on its first use.</summary>
    public static void Reset(Set set)
    {
        Read.Remove(set);
        var config = new ConfigFile();
        if (config.Load(Settings) != Error.Ok || !config.HasSection(Section(set)))
            return;
        config.EraseSection(Section(set));
        config.Save(Settings);
    }

    /// <summary>A button's name as an Xbox pad has it, or a PlayStation's on one of those.</summary>
    public static string ButtonName(int button)
    {
        var sony = Gamepad.Sony;
        return button switch
        {
            LeftTrigger => sony ? "L2" : "LT",
            RightTrigger => sony ? "R2" : "RT",
            (int)JoyButton.LeftShoulder => sony ? "L1" : "LB",
            (int)JoyButton.RightShoulder => sony ? "R1" : "RB",
            (int)JoyButton.LeftStick => "L3",
            (int)JoyButton.RightStick => "R3",
            (int)JoyButton.A => sony ? "X" : "A",
            (int)JoyButton.B => sony ? "O" : "B",
            (int)JoyButton.X => sony ? Lang.T("Square") : "X",
            (int)JoyButton.Y => sony ? Lang.T("Triangle") : "Y",
            (int)JoyButton.Back => sony ? "Share" : "View",
            (int)JoyButton.Start => sony ? "Options" : "Menu",
            (int)JoyButton.DpadUp => Lang.T("D-up"),
            (int)JoyButton.DpadDown => Lang.T("D-down"),
            (int)JoyButton.DpadLeft => Lang.T("D-left"),
            (int)JoyButton.DpadRight => Lang.T("D-right"),
            _ => Lang.T("Button {0}", button),
        };
    }
}
