using Godot;

namespace Machines.Game;

/// <summary>
/// The HUD's own lines at the left of the view, under where the boot writes (docs/STORY.md: "Das Tutorial steckt in der
/// Handlung"): the hints the director gives as the chapter goes (the lamp after the boot, keeping still and the scanner's
/// pulse on the dark decks, the ducts), and the core's decryption with its bar running up to 37 % (P_HUD_DECRYPT, which
/// act 1 takes up again). Each types itself out and fades after a while.
/// </summary>
public partial class StoryHud
{
    /// <summary>How far the decryption gets before the Locator breaks free (docs/STORY.md, Erwachen).</summary>
    public const int DecryptShare = 37;

    /// <summary>The hints by the director's word ("hint lamp"): the key they name, if any, and the English with {0} for it.</summary>
    public static readonly IReadOnlyDictionary<string, (KeyMap.Act? Key, string Text)> Hints = new Dictionary<string, (KeyMap.Act?, string)>
    {
        ["lamp"] = (KeyMap.Act.Light, "[{0}] Lamp: lights your way, and gives you away"),
        ["still"] = (null, "Standing still in the dark, you are all but unseen"),
        ["pulse"] = (KeyMap.Act.Scan, "[{0}] Scanner pulse: shows the hunters near you, and they hear it"),
        // On act 1's open ground by day, the HUD's own reminder (PulseReminder; play test 2026-12-12, A1-07).
        ["scan"] = (KeyMap.Act.Scan, "[{0}] Scanner pulse: shows what there is to find near you"),
        ["duct"] = (null, "Only you fit through the ducts: the Grunts take the long way"),
        // For a Grunt's player only (Game.StoryCue), as the Locator starts on the core.
        ["crates"] = (null, "Drive into a crate to push it; at a door's barricade it locks into place. Back up to set it down"),
        // For the Locator's player only, at the break-in.
        ["cover"] = (null, "Into cover: the Reapers take aim for a moment before they fire"),

        // Stage 7 (plan stufe7 §6.4; their German comes with package V's de.po, each said once).
        // Section 2, the Thresher (package S). Creep is a key of its own (KeyMap.Act.Creep, Ctrl at first) and the pad's R3 (Game.StoryCreepHeld).
        ["creep"] = (KeyMap.Act.Creep, "[{0}] hold: creep, half as fast and barely heard"),
        ["lamp_off"] = (KeyMap.Act.Light, "[{0}] Lamp off: with it on he sees you to the end of his beam"),
        ["shadow"] = (null, "Still in the dark: his light only shows you up close"),
        ["lane"] = (null, "He stops at the ends of his round. Cross while he stands there."),
        ["lure"] = (KeyMap.Act.GruntDistract, "[{0}] at a valve: a Grunt draws him off"),
        // For a Grunt's player only.
        ["pipe"] = (KeyMap.Act.Use, "[{0}] Bang the valve: the noise comes out at the pipe's end"),
        // The armoury (package W), the Locator's.
        ["assemble"] = (KeyMap.Act.Use, "[{0}] hold: put the Grunt back together (4 s, you stand still)"),
        ["strip"] = (KeyMap.Act.Use, "[{0}] hold at a wreck: strip it for parts"),
        ["mount"] = (KeyMap.Act.Use, "[{0}] hold at an unarmed Grunt: mount the Bolter you carry"),
        ["mend"] = (KeyMap.Act.Use, "[{0}] hold at a hurt Grunt: patch it up. Between batches nobody else will"),
        ["batch"] = (null, "The next batch comes when the bar is full. Your Grunts can block its door with crates"),
        ["zap"] = (null, "It charges up before it strikes: ram it, shoot it, or sprint out of its reach"),
        ["charge"] = (null, "When the heavy one revs, sprint out of its line: it cannot turn once it runs"),
        // Old Iron's armour has held off a dozen hits (play test 2026-12-12, P-14): the Locator's, and a Grunt's player's.
        ["barrels"] = (KeyMap.Act.GruntCarry, "[{0}] A Grunt fetches a barrel to where you look. Bolters hardly dent him: shoot a barrel beside him, or let him charge into it"),
        ["barrel_push"] = (null, "Drive into a barrel to take it up, back up to set it down. Hit while you carry it, it goes off"),
        ["salvage"] = (KeyMap.Act.Use, "[{0}] hold at a marked wreck: take the part along for later"),
        // The escape (package E).
        ["valve"] = (null, "Stand on the valve: the jet stays off"),
        ["wheel"] = (KeyMap.Act.Use, "[{0}] Hand wheel: the jet stays off for a while"),
        ["chock"] = (KeyMap.Act.Use, "[{0}] Push the chock into the lane"),
        ["lever"] = (KeyMap.Act.Use, "[{0}] Lane lever: two lanes stop for a moment"),
        ["gas"] = (null, "Shoot the gas main beside door Y: its fire holds the pack in the doorway"),
        // Act 2's squad, as the first recruit is freed.
        ["squad"] = (KeyMap.Act.SquadStrike, "[{0}] Squad: attack your target. Follow and wait order it too"),
        // Act 2's base, as the Dozer rolls out.
        ["sites"] = (KeyMap.Act.Use, "Hold [{0}] at a marked place: the Dozer builds there. Keep watch at the pod's door when the base is ready"),
        // Act 1's first foe's wreck (StoryScrap.WreckSeen): where BMU come from and what they pay for (play test 2026-12-12, A1-05).
        ["scrap"] = (null, "The foes' wrecks are BMU: drive over them. BMU pay for mending and for waking old Grunts"),
        // The quest log's key, as a goal of act 1's open middle is done (play test 2026-12-12, A1-06).
        ["log"] = (KeyMap.Act.Log, "[{0}] Quest log: what is done and what is still to find"),
        // The crash planet's map, by day (StoryHud.Map; play test 2026-12-12, A1-02).
        ["map"] = (KeyMap.Act.Map, "[{0}] Map: where you have been, your goals and the quest log"),
        // The camera drone taken (Act1.Drone.cs; play test 2026-12-12, A1-38): its key, until it is pressed.
        ["drone"] = (KeyMap.Act.DroneView, "[{0}] Camera drone: third person, or first person again"),
    };

    /// <summary>How long a hint stays, seconds.</summary>
    public const float HintSeconds = 9;

    /// <summary>
    /// How long the wrecks' hint stays at most: it comes in the middle of a fight, so it waits until the trio has taken its
    /// first wreck (<see cref="Heeded"/>) rather than run out unread.
    /// </summary>
    public const float ScrapHintSeconds = 30;

    /// <summary>
    /// The hints that stay until the player has done what they say (<see cref="Heeded"/>), by their word, each with how
    /// long it stays at most; in gold, as the sprint's. Every other hint goes after <see cref="HintSeconds"/>.
    /// </summary>
    private static readonly IReadOnlyDictionary<string, float> Lasting = new Dictionary<string, float>
    {
        ["scrap"] = ScrapHintSeconds,
        ["lamp_off"] = LampHintSeconds,
        ["scan"] = PulseReminder.Seconds,
        ["log"] = 20,
        ["map"] = 20,
        ["drone"] = 30,
    };

    /// <summary>
    /// How long the lamp's hint stays at most while the lamp stays on. It comes as the Thresher is first heard (the
    /// director's cue "steps") and again at the niche; it was a line of <see cref="HintSeconds"/> at the niche alone, and
    /// the tester never saw which key puts the lamp out (play test 2026-12-12, P-04).
    /// </summary>
    public const float LampHintSeconds = 60;

    /// <summary>The lamp's hint: shown only while the player's lamp is on, gone as soon as it is off.</summary>
    public const string LampHint = "lamp_off";

    /// <summary>The scanner pulse's reminder on open ground (<see cref="PulseReminder"/>): gone as soon as the player's pulse goes out.</summary>
    public const string ScanHint = "scan";

    /// <summary>The quest log's hint (StoryHud.Log): gone as soon as the log is opened.</summary>
    public const string LogHint = "log";

    /// <summary>The map's hint (StoryHud.Map): gone as soon as the map is opened.</summary>
    public const string MapHint = "map";

    /// <summary>The camera drone's hint (Game.StoryDrone): gone as soon as the view is switched.</summary>
    public const string DroneHint = "drone";

    private readonly PulseReminder _pulseReminder = new();

    /// <summary>The player's lamp is off: the lamp's hint has done its work and fades out.</summary>
    private void FollowLamp(StoryReadout now)
    {
        if (!now.LampOn)
            Heeded(LampHint);
    }

    /// <summary>
    /// Act 1 by day, for the Locator's player while it drives and something is left to find: the scanner pulse's reminder
    /// when it is due (<see cref="PulseReminder"/>; at the day's start only when the chapter began at the morning or before
    /// it, not from the crater's rim), and not while the blueprint downloads (a fight).
    /// </summary>
    private void FollowPulse(StoryReadout now)
    {
        if (_game.World is not { Story: { } run } world)
            return;
        var open = now.IsLocator && Driving && now.Ending is null && run.Options.Chapter == Machines.Sim.Story.StoryOptions.Act1
            && run.Flags.Contains(Machines.Sim.Story.StoryMarks.Daylight) && !run.Flags.Contains(Machines.Sim.Story.Act1.Downloading) && Finds(run).Any();
        if (_pulseReminder.Due(world.Time, open, now.Found, now.PulsedAt, atStart: run.Options.Checkpoint <= 3 && !_game.PutBackFromSave))
            Hint(ScanHint);
    }

    private sealed record ConsoleLine(string Text, double Since, float Seconds, float? Bar)
    {
        /// <summary>Its colour: the console's glow, else a readout's warning.</summary>
        public Color? Colour { get; init; }

        /// <summary>A hint that goes once done (the sprint's, once the player sprinted), by its word.</summary>
        public string? Tag { get; init; }

        public float Seconds { get; set; } = Seconds;
    }

    /// <summary>A readout of the hero's own systems on the console (the drive's limiter, its heat), in its colour.</summary>
    public void Readout(string text, Color colour) => _console.Add(new ConsoleLine(text, _time, 5, null) { Colour = colour });

    /// <summary>How long the sprint's hint stays at most, if the player does not sprint before.</summary>
    public const float SprintHintSeconds = 12;

    /// <summary>The sprint freed: how to sprint, until the player has sprinted (or <see cref="SprintHintSeconds"/>).</summary>
    public void SprintHint()
    {
        if (_sprinted)
            return;
        _console.Add(new ConsoleLine(Lang.T("[{0}] hold: Sprint", Lang.T("Shift")), _time, SprintHintSeconds, null) { Tag = "sprint", Colour = HudInk.Gold });
    }

    // Whether the player has sprinted once this chapter: the sprint's hint then goes, and does not come again.
    private bool _sprinted;

    /// <summary>
    /// The player sprints: the sprint's hint fades out. It is looked at every frame, so the console's other lasting hints
    /// are followed from here too: the lamp's and the scanner pulse's.
    /// </summary>
    private void FollowSprint(StoryReadout now)
    {
        FollowLamp(now);
        FollowPulse(now);
        if (!now.Sprinting || _sprinted)
            return;
        _sprinted = true;
        foreach (var line in _console.Where(l => l.Tag == "sprint"))
            line.Seconds = MathF.Min(line.Seconds, (float)(_time - line.Since) + 0.6f);
    }

    private readonly List<ConsoleLine> _console = [];

    /// <summary>
    /// A hint by its word (<see cref="Hints"/>); none for a word it does not know, nor the lamp's while the player's lamp
    /// is off. One that stays until heeded (<see cref="Lasting"/>) is not shown twice at a time.
    /// </summary>
    public void Hint(string word)
    {
        if (!Hints.TryGetValue(word, out var hint) || word == LampHint && _now is { LampOn: false })
            return;
        var text = hint.Key is { } key ? Lang.T(hint.Text, KeyMap.Name(key)) : Lang.T(hint.Text);
        if (!Lasting.TryGetValue(word, out var seconds))
            _console.Add(new ConsoleLine(text, _time, HintSeconds, null));
        else if (!_console.Any(line => line.Tag == word))
            _console.Add(new ConsoleLine(text, _time, seconds, null) { Tag = word, Colour = HudInk.Gold });
    }

    /// <summary>
    /// The player has done what a lasting hint says (<see cref="Lasting"/>): it fades out, once it has been up for
    /// <paramref name="least"/> seconds (the wrecks' hint is still to be read when the first wreck is taken at once).
    /// </summary>
    public void Heeded(string word, float least = 0)
    {
        foreach (var line in _console.Where(l => l.Tag == word))
            line.Seconds = MathF.Min(line.Seconds, MathF.Max(least, (float)(_time - line.Since) + 0.6f));
    }

    /// <summary>The core's decryption: its line, the share counting up to <see cref="DecryptShare"/> % on a bar under it.</summary>
    public void Decrypt() => _console.Add(new ConsoleLine(Lang.T("Decrypting protected core: {0} %"), _time, 10, DecryptShare / 100f));

    /// <summary>
    /// Act 1's radio mast and stern console: the survivors restoring the ship's core, on the same bar the prologue's
    /// decryption ran on, counting up to <paramref name="percent"/> %. At the mast (<paramref name="halted"/>) a second line
    /// under it says what became of that other number: the decryption of L-7's core stands where the prologue's hack stopped
    /// it (<see cref="DecryptShare"/> %), so the two bars are not taken for one (review 2026-12-05: three per cent figures
    /// counted three things, and "37 → 4" read as one bar falling).
    /// </summary>
    public void Restore(int percent, bool halted)
    {
        _console.Add(new ConsoleLine(Lang.T("Core restore: {0} %"), _time, 14, percent / 100f));
        if (halted)
            _console.Add(new ConsoleLine(Lang.T("Decryption of L-7's core: halted at {0} %", DecryptShare), _time, 14, null));
    }

    private void DrawConsole()
    {
        _console.RemoveAll(line => _time - line.Since > line.Seconds);
        if (_console.Count == 0)
            return;
        // Below the boot's three lines, one under the other.
        var at = new Vector2(Left + 48 * _u, _size.Y * 0.36f + 110 * _u);
        foreach (var line in _console)
        {
            var age = (float)(_time - line.Since);
            var alpha = Mathf.Clamp(Mathf.Min(age / 0.2f, (line.Seconds - age) / 0.6f), 0, 1);
            var text = line.Text;
            var share = 0f;
            if (line.Bar is { } full)
            {
                share = Mathf.Clamp(age / 3f, 0, 1) * full;
                text = string.Format(text, Mathf.RoundToInt(share * 100));
            }
            var typed = text[..Mathf.Clamp(Mathf.CeilToInt(age / 0.025f), 0, text.Length)];
            var cursor = typed.Length < text.Length || (int)(_time * 3) % 2 == 0 ? "_" : " ";
            // A dark plate behind the line (and its bar): the glow reads on the dark decks by itself, but not before act 1's
            // bright sky, where the mast's two lines were all but lost. As wide as the whole line, so it does not grow as it types.
            var wide = MathF.Max(_ink.Width("> " + text + "_", 20), line.Bar is null ? 0 : 318 * _u);
            DrawRect(new Rect2(at + new Vector2(-8, -19) * _u, new Vector2(wide + 16 * _u, (line.Bar is null ? 26 : 42) * _u)), new Color(HudInk.Plating, HudInk.Plating.A * 0.6f * alpha));
            _ink.Say(at, "> " + typed + cursor, 20, new Color(line.Colour ?? MenuTheme.Glow, alpha), outline: 1);
            at.Y += 26 * _u;
            if (line.Bar is not null)
            {
                var bar = new Rect2(at + new Vector2(18, -14) * _u, new Vector2(300, 9) * _u);
                _ink.Bar(bar, share, new Color(HudInk.Warning, alpha));
                at.Y += 16 * _u;
            }
        }
    }
}
