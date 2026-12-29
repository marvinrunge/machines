using Godot;
using Machines.Import.Audio;
using Machines.Sim.Presentation;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The original sounds, played straight from the player's own copy of the game (its <c>sounds</c> folder) as
/// the definitions in <c>data/original/sounds</c> name them. Which sound goes with which weapon, explosion and
/// machine follows machphys (bolter.cpp, pulsewep.cpp, mulaunch.cpp, machine.cpp, objexplo.cpp, ...). Without a
/// game copy the game is silent.
/// </summary>
public partial class GameAudio : Node
{
    /// <summary>
    /// One-shot sounds playing at once, as a sound card's voices. When all are busy a new sound takes the voice of
    /// the least important one playing if its definition's priority is higher (explosions above weapons above
    /// engines), and is dropped otherwise.
    /// </summary>
    private const int Voices = 32;

    /// <summary>
    /// Heard as in a film: every sound from where it happens whatever the options say, and the engines, which in a
    /// match sit under the battle and fade within a few metres, heard as loud as weapons and three times as far.
    /// </summary>
    public static bool Film { get; set; }

    private readonly Dictionary<string, SoundDefinition> _sounds = [];
    private readonly Dictionary<string, VoiceMailDefinition> _voiceMail = [];
    private readonly Dictionary<string, AudioStream?> _streams = [];
    private readonly List<AudioStreamPlayer3D> _players = [];
    private readonly Dictionary<AudioStreamPlayer3D, int> _priority = [];
    private readonly Dictionary<string, double> _lastPlayed = [];
    private readonly RandomNumberGenerator _random = new();
    private AudioStreamPlayer _voice = null!;
    private string? _gameFolder;

    /// <summary>
    /// The bus the game's own sounds play on (not the music), so that their volume is set apart; made on first
    /// use at the volume kept in <c>user://settings.cfg</c>.
    /// </summary>
    public static StringName EffectsBus
    {
        get
        {
            const string name = "Effects";
            if (AudioServer.GetBusIndex(name) < 0)
            {
                AudioServer.AddBus();
                var index = AudioServer.BusCount - 1;
                AudioServer.SetBusName(index, name);
                AudioServer.SetBusSend(index, "Master");
                AudioServer.SetBusVolumeDb(index, Mathf.LinearToDb(Mathf.Max(0.001f, SoundVolume)));
            }
            return name;
        }
    }

    /// <summary>The volume of the game's own sounds, 0 to 1 (the options' sound volume).</summary>
    public static float SoundVolume
    {
        get
        {
            var config = new ConfigFile();
            return config.Load("user://settings.cfg") == Error.Ok ? (float)(double)config.GetValue("audio", "sound_volume", 1.0) : 1;
        }
        set
        {
            var config = new ConfigFile();
            config.Load("user://settings.cfg");
            // The voices were part of the sounds until they had a volume of their own: they keep the one they had.
            if (!config.HasSectionKey("audio", "voice_volume"))
                config.SetValue("audio", "voice_volume", config.GetValue("audio", "sound_volume", 1.0));
            config.SetValue("audio", "sound_volume", (double)value);
            config.Save("user://settings.cfg");
            if (AudioServer.GetBusIndex("Effects") is var index and >= 0)
                AudioServer.SetBusVolumeDb(index, Mathf.LinearToDb(Mathf.Max(0.001f, value)));
            StoryAudio.SoundVolumeChanged(value);
        }
    }

    /// <summary>The bus the spoken reports play on ("Grunt reporting"), so that they are set apart from the battle's sounds; made on first use.</summary>
    public static StringName ReportsBus
    {
        get
        {
            const string name = "Reports";
            if (AudioServer.GetBusIndex(name) < 0)
            {
                AudioServer.AddBus();
                var index = AudioServer.BusCount - 1;
                AudioServer.SetBusName(index, name);
                AudioServer.SetBusSend(index, "Master");
                AudioServer.SetBusVolumeDb(index, Mathf.LinearToDb(Mathf.Max(0.001f, VoiceVolume)));
            }
            return name;
        }
    }

    /// <summary>The volume of all that is spoken, the reports and the story's voices, 0 to 1; until it is set, the sounds' volume, which it was part of.</summary>
    public static float VoiceVolume
    {
        get
        {
            var config = new ConfigFile();
            return config.Load("user://settings.cfg") == Error.Ok && config.HasSectionKey("audio", "voice_volume")
                ? (float)(double)config.GetValue("audio", "voice_volume") : SoundVolume;
        }
        set
        {
            var config = new ConfigFile();
            config.Load("user://settings.cfg");
            config.SetValue("audio", "voice_volume", (double)value);
            config.Save("user://settings.cfg");
            if (AudioServer.GetBusIndex("Reports") is var index and >= 0)
                AudioServer.SetBusVolumeDb(index, Mathf.LinearToDb(Mathf.Max(0.001f, value)));
            StoryAudio.VoiceVolumeChanged(value);
        }
    }

    private static bool? _german;

    /// <summary>
    /// Whether the reports and briefings speak German (<see cref="GameVoices"/>): the player's choice, and until there is one
    /// the language of the remake's words. Without the German recordings they speak as the game copy does. It holds from
    /// the next report on. MACHINES_VOICES=de or en sets it for one run, unsaved.
    /// </summary>
    public static bool GermanVoices
    {
        get
        {
            if (_german is null)
            {
                var config = new ConfigFile();
                var kept = config.Load("user://settings.cfg") == Error.Ok ? (string)config.GetValue("audio", "voice_language", "") : "";
                var asked = System.Environment.GetEnvironmentVariable("MACHINES_VOICES") ?? "";
                if (Lang.Codes.Contains(asked))
                    _german = asked == "de";
                else if (Lang.Codes.Contains(kept))
                    _german = kept == "de";
            }
            return (_german ?? Lang.Code == "de") && GameVoices.Has(Paths.Root);
        }
        set
        {
            _german = value;
            var config = new ConfigFile();
            config.Load("user://settings.cfg");
            config.SetValue("audio", "voice_language", value ? "de" : "en");
            config.Save("user://settings.cfg");
        }
    }

    /// <summary>
    /// The Effects and Reports buses at the volumes the options keep, as their sliders set them. The buses live as long as
    /// the game, so whatever left one lowered (a film's silence, play test 2026-12-12, A1-33) would keep every match after
    /// it quiet; each match and the menus' sounds set them again when they begin (<see cref="Create"/>).
    /// </summary>
    public static void ApplyVolumes()
    {
        AudioServer.SetBusVolumeDb(AudioServer.GetBusIndex(EffectsBus), Mathf.LinearToDb(Mathf.Max(0.001f, SoundVolume)));
        AudioServer.SetBusVolumeDb(AudioServer.GetBusIndex(ReportsBus), Mathf.LinearToDb(Mathf.Max(0.001f, VoiceVolume)));
        TraceBuses("set");
    }

    public static GameAudio Create(string? gameFolder)
    {
        ApplyVolumes();
        var audio = new GameAudio { Name = "Audio", _gameFolder = gameFolder };
        var definitions = System.IO.Path.Combine(Paths.OriginalData, "sounds", "snddef64.dat");
        var voiceMail = System.IO.Path.Combine(Paths.OriginalData, "sounds", "vemail", "vemail.dat");
        if (gameFolder is not null && File.Exists(definitions))
        {
            foreach (var sound in SoundDefinitionParser.Load(definitions))
                audio._sounds[sound.Id] = sound;
            if (File.Exists(voiceMail))
                foreach (var mail in VoiceMailParser.Load(voiceMail))
                    audio._voiceMail[mail.Id] = mail;
        }
        // The remake's own, for what the original had no sound for (the virus): in the game itself, so without a game copy too.
        foreach (var sound in SoundTable.Own)
            audio._sounds[sound.Id] = sound;
        audio._voice = new AudioStreamPlayer { Name = "VoiceMail", Bus = ReportsBus };
        audio._voice.Finished += audio.SpeakNext;
        audio.AddChild(audio._voice);
        return audio;
    }

    public bool Enabled => _sounds.Count > 0;

    /// <summary>
    /// The world falls silent (in the dark of the fog of war, as W4dSoundManager::setPlayingSoundsStatus did);
    /// every world sound is positional, so the view's 3D listener is switched off. Reports still speak.
    /// </summary>
    public bool Muted
    {
        set
        {
            if (IsInsideTree() && GetViewport().AudioListenerEnable3D == value)
                GetViewport().AudioListenerEnable3D = !value;
        }
    }

    // ---- one-shot sounds ------------------------------------------------------------------------

    /// <summary>Plays a sound effect once at a point of the world.</summary>
    public void Play(string? id, Vector3 at)
    {
        if (id is null || !_sounds.TryGetValue(id, out var sound) || Stream(sound.File) is not { } stream)
            return;
        // The same sound started within a few frames is heard once: a burst of 20 grunts firing is one bang.
        var now = FrameClock.Now;
        if (_lastPlayed.TryGetValue(id, out var last) && now - last < 0.06)
            return;
        _lastPlayed[id] = now;

        var player = _players.FirstOrDefault(p => !p.Playing);
        if (player is null && _players.Count >= Voices)
        {
            // Every voice busy: the least important sound playing gives way to a more important one.
            var least = _players.MinBy(p => _priority.GetValueOrDefault(p))!;
            if (_priority.GetValueOrDefault(least) >= sound.Priority)
                return;
            least.Stop();
            player = least;
        }
        if (player is null)
        {
            player = new AudioStreamPlayer3D { Bus = EffectsBus };
            AddChild(player);
            _players.Add(player);
        }
        _priority[player] = sound.Priority;
        Configure(player, sound, stream);
        // Each shot, blast and clank a little higher or lower than the last (SoundVariation); engines and loops keep theirs.
        player.PitchScale = SoundVariation.Varied(1, _random.Randf());
        player.GlobalPosition = at;
        player.Play();
        Trace(id);
    }

    /// <summary>For automated checks: MACHINES_AUDIO_TRACE=1 prints every sound and report played.</summary>
    private static void Trace(string id)
    {
        if (Tracing)
            GD.Print($"audio {id}");
    }

    /// <summary>Whether MACHINES_AUDIO_TRACE=1 asks for every sound, report and bus level to be printed.</summary>
    public static bool Tracing { get; } = System.Environment.GetEnvironmentVariable("MACHINES_AUDIO_TRACE") == "1";

    /// <summary>
    /// For automated checks (MACHINES_AUDIO_TRACE=1): every bus's volume as <c>audio buses &lt;when&gt;: Master 0.0,
    /// Effects -80.0, ...</c>, in decibels with a point whatever the system's language.
    /// </summary>
    public static void TraceBuses(string when)
    {
        if (!Tracing)
            return;
        var buses = Enumerable.Range(0, AudioServer.BusCount)
            .Select(i => FormattableString.Invariant($"{AudioServer.GetBusName(i)} {AudioServer.GetBusVolumeDb(i):0.0}"));
        GD.Print($"audio buses {when}: {string.Join(", ", buses)}");
    }

    /// <summary>
    /// A looping player for a machine's engine: its idle sound, or its movement sound while it moves
    /// (MachPhysMachine::getLocomotionSounds). Null when the game copy or the sounds are missing.
    /// </summary>
    public EngineSound? EngineFor(Machine machine)
    {
        var (move, idle) = SoundTable.LocomotionSounds(machine.Spec.Type, machine.Spec.SubType, machine.Stats.HardwareLevel);
        var flies = move == "SID_FLY_BLAST";
        var idleSound = idle is not null && _sounds.TryGetValue(idle, out var i) ? i : null;
        var moveSound = !flies && move is not null && _sounds.TryGetValue(move, out var m) ? m : idleSound;
        if (idleSound is null || moveSound is null)
            return null;
        var idleStream = Looping(idleSound.File);
        var moveStream = Looping(moveSound.File);
        if (idleStream is null || moveStream is null)
            return null;
        var player = new AudioStreamPlayer3D { Name = "Engine", Bus = EffectsBus };
        return new EngineSound(player, idleSound, idleStream, moveSound, moveStream)
        {
            OnThrust = flies ? MachineThrust(SoundTable.GliderSounds(machine.Spec.Type, machine.Stats.HardwareLevel)) : null,
        };
    }

    private Action<bool, Vector3> MachineThrust((string Blast, string Brake) sounds) =>
        (moving, at) => Play(moving ? sounds.Blast : sounds.Brake, at);

    public sealed class EngineSound(AudioStreamPlayer3D player, SoundDefinition idle, AudioStream idleStream, SoundDefinition move, AudioStream moveStream)
    {
        // A stop this short between the legs of a route is no landing.
        private const double ThrustGap = 1;

        private bool? _moving;
        private double _changed;

        public AudioStreamPlayer3D Player { get; } = player;

        /// <summary>A flying machine's thrust as it sets off (true) or brakes (false).</summary>
        public Action<bool, Vector3>? OnThrust { get; init; }

        public void Update(bool moving)
        {
            if (_moving == moving && Player.Playing)
                return;
            if (OnThrust is not null && _moving is not null && _moving != moving && FrameClock.Now - _changed > ThrustGap)
            {
                _changed = FrameClock.Now;
                OnThrust(moving, Player.GlobalPosition);
            }
            _moving = moving;
            Configure(Player, moving ? move : idle, moving ? moveStream : idleStream);
            // Engines sit under the battle: quieter than weapons.
            if (Film)
            {
                Player.VolumeDb += 6;
                Player.MaxDb = 6;
                Player.UnitSize *= 3;
                Player.MaxDistance *= 2;
                Player.AttenuationFilterDb = 0;
            }
            else
                Player.VolumeDb -= 6;
            Player.Play();
            Trace(moving ? move.Id : idle.Id);
        }
    }

    /// <summary>
    /// A sound that runs on where its node stands, as W4dSoundManager's sounds on an entity did: a building's hum, a
    /// constructor at work, a fire. Add <see cref="LoopSound.Player"/> to the node before playing.
    /// </summary>
    public LoopSound Loop(string name = "Loop") => new(this, new AudioStreamPlayer3D { Name = name, Bus = EffectsBus });

    public sealed class LoopSound(GameAudio audio, AudioStreamPlayer3D player)
    {
        private string? _id;
        private double _until;

        public AudioStreamPlayer3D Player { get; } = player;

        /// <summary>Plays this sound over and over, in place of the last; null stops it.</summary>
        public void Play(string? id)
        {
            if (id == _id)
                return;
            _id = id;
            Player.Stop();
            if (id is null || !audio._sounds.TryGetValue(id, out var sound) || audio.Looping(sound.File) is not { } stream)
                return;
            Configure(Player, sound, stream);
            Player.Play();
            Trace(id);
        }

        /// <summary>As <see cref="Play"/> for so many seconds (W4dSoundManager::playForDuration); played again it lasts longer.</summary>
        public void PlayFor(string id, float seconds)
        {
            Play(id);
            _until = FrameClock.Now + seconds;
            Player.GetTree().CreateTimer(seconds).Timeout += () =>
            {
                if (IsInstanceValid(Player) && FrameClock.Now >= _until - 0.05)
                    Play(null);
            };
        }
    }

    private static void Configure(AudioStreamPlayer3D player, SoundDefinition sound, AudioStream stream)
    {
        player.Stream = stream;
        player.VolumeDb = Mathf.LinearToDb(Mathf.Clamp(sound.MaxVolumePercent / 100f, 0.01f, 1f));
        // Full volume up to the definition's near distance, fading with distance, silent beyond the far one.
        player.UnitSize = Mathf.Max(4, sound.NearDistance);
        player.MaxDistance = Mathf.Max(sound.FarDistance, 50);
        player.AttenuationModel = AudioStreamPlayer3D.AttenuationModelEnum.InverseDistance;
        // Without the options' 3D Sound only the distance tells where a sound is, as the original's 2D sounds did.
        player.PanningStrength = GameOptions.Sound3d || Film ? 1 : 0;
    }

    // ---- voice mail -----------------------------------------------------------------------------

    /// <summary>
    /// Speaks a report such as <c>VID_GRUNT_SELECTED</c>, picking one of its numbered variants. A report that
    /// arrives while another is playing is dropped, as the original's voice-mail queue did for minor ones; with
    /// <paramref name="queue"/> it waits its turn instead, as the mission scripts' mails did (MachLogVoiceMailManager
    /// keeps every mail of the full-function kind). <paramref name="speaker"/> is the machine reporting, if one is.
    /// With <paramref name="story"/> it speaks in a story too: the hero's near-death warning (Machines.Sim.Story.StoryReports).
    /// </summary>
    public void Say(string id, bool queue = false, int speaker = 0, bool story = false)
    {
        // A film (Cinematic) has the battle and the music, no one talking: the reports and the base's mails ("BMUs
        // low", the machines reporting in) spoke over the trailer's first shots.
        // The story has its own voices (StoryAudio): the original's reports (a Grunt or the Locator damaged, selected,
        // moving) do not speak there (play test 2026-11-24), all but the hero's near-death warning.
        if (Film || MatchRequest.Current.Options.Story is not null && !story || _voice.Playing && !queue)
            return;
        var variants = _voiceMail.Keys.Where(k => k == id || k.Length == id.Length + 1 && k.StartsWith(id, StringComparison.Ordinal) && char.IsDigit(k[^1])).ToList();
        if (variants.Count == 0)
            return;
        var mail = _voiceMail[variants[_random.RandiRange(0, variants.Count - 1)]];
        if (_voice.Playing)
        {
            _waiting.Enqueue((mail.File, speaker));
            return;
        }
        _speaker = speaker;
        Speak(mail.File, mail.Id);
    }

    /// <summary>
    /// A machine died: what it still had to say is dropped, and if it was speaking a burst of static cuts it off
    /// (MachLogVoiceMailManager::postDeathMail).
    /// </summary>
    public void SpeakerLost(int actor)
    {
        if (_waiting.Any(w => w.Speaker == actor))
            _waiting = new(_waiting.Where(w => w.Speaker != actor));
        if (actor != _speaker || !_voice.Playing)
            return;
        _speaker = 0;
        _voice.Stop();
        var noise = $"VID_INTERFERENCE_{Math.Min(5, _random.RandiRange(0, 6))}";
        if (_voiceMail.TryGetValue(noise, out var mail))
            Speak(mail.File, mail.Id);
        else
            SpeakNext();
    }

    /// <summary>Speaks a recording of the game copy, e.g. a briefing's <c>Sounds/menus/tut01ob1.wav</c>, in place of what is speaking.</summary>
    public void SayFile(string file)
    {
        _waiting.Clear();
        Speak(file, file);
    }

    /// <summary>Stops what is speaking and what waits to be spoken.</summary>
    public void Hush()
    {
        _waiting.Clear();
        if (IsInstanceValid(_voice))
            _voice.Stop();
    }

    private Queue<(string File, int Speaker)> _waiting = [];
    private int _speaker;

    private void Speak(string file, string id)
    {
        if (!IsInsideTree() || Stream(file) is not { } stream)
            return;
        _voice.Stream = stream;
        _voice.Play();
        Trace(Tracing && GermanVoices && GameVoices.Of(Paths.Root, file) is not null ? $"{id} (de)" : id);
    }

    /// <summary>The next mail waiting, once the voice is free.</summary>
    private void SpeakNext()
    {
        _speaker = 0;
        if (_waiting.TryDequeue(out var next))
        {
            _speaker = next.Speaker;
            Speak(next.File, next.File);
        }
    }

    /// <summary>
    /// A sound of the interface (MachGuiSoundManager), e.g. <c>gui/sounds/attackon.wav</c>: not placed, never muted; at
    /// <paramref name="pitch"/> (the interface's own clicks always at 1).
    /// </summary>
    public void PlayGui(string file, float pitch = 1)
    {
        if (!IsInsideTree() || Stream(file) is not { } stream)
            return;
        // Several interface sounds may sound together (a panel click and the order it gives); the same one asked
        // for twice at once is heard once.
        var now = FrameClock.Now;
        if (_lastPlayed.TryGetValue(file, out var last) && now - last < 0.06)
            return;
        _lastPlayed[file] = now;
        var player = _gui.FirstOrDefault(p => !p.Playing);
        if (player is null)
        {
            if (_gui.Count >= GuiVoices)
                return;
            player = new AudioStreamPlayer { Name = $"Gui{_gui.Count}", Bus = EffectsBus };
            AddChild(player);
            _gui.Add(player);
        }
        player.Stream = stream;
        player.PitchScale = pitch;
        player.Play();
        Trace(file);
    }

    /// <summary>A sound effect by its id, not placed, for a screen with no world to hear it in (the hangar's guns on their turntable).</summary>
    public void PlayFlat(string? id)
    {
        if (id is not null && _sounds.TryGetValue(id, out var sound))
            PlayGui(sound.File, SoundVariation.Varied(1, _random.Randf()));
    }

    private const int GuiVoices = 4;
    private readonly List<AudioStreamPlayer> _gui = [];

    // ---- loading ------------------------------------------------------------------------------

    /// <summary>
    /// Every recording a match may play: the sound definitions', the voice mails' and the panel's (for
    /// <see cref="Warmup"/>, which loads them beforehand with <see cref="Preload"/>).
    /// </summary>
    public IEnumerable<string> Files()
    {
        var files = _sounds.Values.Select(s => s.File).Concat(_voiceMail.Values.Select(m => m.File));
        if (_gameFolder is not null && CaseFiles.Resolve(System.IO.Path.Combine(_gameFolder, "gui", "sounds")) is var gui && Directory.Exists(gui))
            files = files.Concat(Directory.GetFiles(gui, "*.wav").Select(f => "gui/sounds/" + System.IO.Path.GetFileName(f)));
        return files.Distinct(StringComparer.OrdinalIgnoreCase);
    }

    /// <summary>Loads a recording now, so that it plays at once when its time comes.</summary>
    public void Preload(string file) => Stream(file);

    private AudioStream? Stream(string file)
    {
        // The definitions and the code spell the same file in different ways (Sounds\Bolter.wav, gui/sounds/waypoint.wav).
        var key = file.Replace('\\', '/').ToLowerInvariant();
        // The spoken words in German, where the player wants them and has them.
        var spoken = key.StartsWith("sounds/vemail/", StringComparison.Ordinal) || key.StartsWith("sounds/menus/", StringComparison.Ordinal);
        var german = spoken && GermanVoices ? GameVoices.Of(Paths.Root, key) : null;
        if (german is not null)
            key = $"de:{key}";
        if (_streams.TryGetValue(key, out var cached))
            return cached;
        var start = HitchLog.Start;
        AudioStream? stream = null;
        // The remake's own sounds are the game's (SoundTable.Own), Ogg like the story's.
        if (file.StartsWith("res://", StringComparison.Ordinal))
            stream = ResourceLoader.Exists(file) ? GD.Load<AudioStream>(file) : null;
        else if (german is not null)
            stream = DecodeWav(File.ReadAllBytes(german));
        else if (_gameFolder is not null)
        {
            var path = CaseFiles.Resolve(System.IO.Path.Combine(_gameFolder, file.Replace('\\', '/')));
            // The game ships Waypoint.wav beside waypoint names in the code: match regardless of case.
            if (!File.Exists(path) && System.IO.Path.GetDirectoryName(path) is { } folder && Directory.Exists(folder))
                path = Directory.EnumerateFiles(folder).FirstOrDefault(f => System.IO.Path.GetFileName(f).Equals(System.IO.Path.GetFileName(path), StringComparison.OrdinalIgnoreCase)) ?? path;
            if (File.Exists(path))
                stream = DecodeWav(File.ReadAllBytes(path));
            if (stream is null)
                GD.PushWarning($"sound not loaded: {path}");
        }
        _streams[key] = stream;
        HitchLog.Loaded($"sound {key}", start);
        return stream;
    }

    /// <summary>
    /// Reads an uncompressed PCM WAV (the game's are 8- or 16-bit, mostly 11 kHz mono). Only the <c>fmt </c> and
    /// <c>data</c> chunks are read: some files carry text chunks that Godot's own loader complains about.
    /// </summary>
    private static AudioStreamWav? DecodeWav(byte[] bytes)
    {
        if (bytes.Length < 12 || System.Text.Encoding.ASCII.GetString(bytes, 0, 4) != "RIFF" || System.Text.Encoding.ASCII.GetString(bytes, 8, 4) != "WAVE")
            return null;
        int channels = 0, rate = 0, bits = 0;
        byte[]? data = null;
        for (var at = 12; at + 8 <= bytes.Length;)
        {
            var id = System.Text.Encoding.ASCII.GetString(bytes, at, 4);
            var size = BitConverter.ToInt32(bytes, at + 4);
            var body = at + 8;
            size = Math.Clamp(size, 0, bytes.Length - body);
            if (id == "fmt " && size >= 16)
            {
                if (BitConverter.ToUInt16(bytes, body) != 1)
                    return null; // not PCM
                channels = BitConverter.ToUInt16(bytes, body + 2);
                rate = BitConverter.ToInt32(bytes, body + 4);
                bits = BitConverter.ToUInt16(bytes, body + 14);
            }
            else if (id == "data")
            {
                data = bytes.AsSpan(body, size).ToArray();
            }
            at = body + size + (size & 1);
        }
        if (data is null || rate <= 0 || channels is < 1 or > 2 || bits is not (8 or 16))
            return null;
        if (bits == 8)
        {
            // WAV stores 8-bit samples unsigned, Godot wants them signed.
            for (var i = 0; i < data.Length; i++)
                data[i] = (byte)(data[i] - 128);
        }
        return new AudioStreamWav
        {
            Data = data,
            Format = bits == 8 ? AudioStreamWav.FormatEnum.Format8Bits : AudioStreamWav.FormatEnum.Format16Bits,
            MixRate = rate,
            Stereo = channels == 2,
        };
    }

    /// <summary>A second copy of the stream that loops over its whole length.</summary>
    private AudioStream? Looping(string file)
    {
        var key = file + "#loop";
        if (_streams.TryGetValue(key, out var cached))
            return cached;
        AudioStream? loop = null;
        if (Stream(file) is AudioStreamWav wav)
        {
            var copy = (AudioStreamWav)wav.Duplicate();
            copy.LoopMode = AudioStreamWav.LoopModeEnum.Forward;
            copy.LoopBegin = 0;
            copy.LoopEnd = (int)(wav.GetLength() * wav.MixRate);
            loop = copy;
        }
        // The remake's own (SoundTable.Own) are Ogg.
        else if (Stream(file) is AudioStreamOggVorbis ogg)
        {
            var copy = (AudioStreamOggVorbis)ogg.Duplicate();
            copy.Loop = true;
            loop = copy;
        }
        _streams[key] = loop;
        return loop;
    }
}
