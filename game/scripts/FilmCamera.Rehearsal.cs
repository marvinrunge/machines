using Godot;

namespace Machines.Game;

// The cutscenes rehearsed for the warm-up: what they show put up once behind the loading screen, as their cues make it,
// so that Godot loads it and builds its pipelines there and not in the middle of the cutscene.
public abstract partial class FilmCamera
{
    // The models and sounds the rehearsal loaded, kept so the cutscene finds them loaded.
    private static readonly HashSet<Resource> Rehearsed = [];

    /// <summary>
    /// For the warm-up of a story's deck: a space stage (Showing, drawn under the loading screen) with one of each thing the
    /// deck's cutscenes (every <c>.cut</c> under data/planets) show in space: their props as their cues make them (glowing,
    /// trailing, in their bow shock), their blasts, fires, smoke, sparks, flashes and strikes on the planet, all bunched
    /// before its camera, the planet in view behind. Its first frames, drawn while the loading screen is up, built 43
    /// pipelines that held the cutscene up (the first blast on the hull 290 ms, the mothership's dive 90 ms). Null when no
    /// cutscene goes to space; the caller frees it.
    /// </summary>
    public static SpaceStage? RehearseSpace(Node parent)
    {
        var parts = Parts(Every(), deck: true).Where(p => p.HasSpace).ToList();
        if (parts.Count == 0)
            return null;
        var stage = new SpaceStage(parts[0].Options) { Name = "WarmSpace" };
        parent.AddChild(stage);
        stage.Showing = true;
        // Everything bunched round the origin, the camera far enough back to see it all and the planet below beyond it.
        stage.Camera.Fov = 75;
        stage.Camera.Position = new Vector3(0, 3000, -6000);
        stage.Camera.LookAt(Vector3.Zero, Vector3.Up);
        var spot = 0;
        Rehearse(parts.SelectMany(p => p.Cues).Where(c => c.Space), stage.Root, stage.Effects, space: true,
            () => new Vector3((spot++ % 5 - 2) * 300, 0, 0), at => at + Vector3.Back * 400);
        return stage;
    }

    /// <summary>
    /// For the warm-up of a match a story's cutscene may play in: one of each thing the cutscenes' parts for it show on the
    /// ground, put up at <paramref name="at"/> as their cues make them. On a deck that is every cutscene's deck part; outside,
    /// the outside parts of the chapter's cutscenes (the map's name up to its dash: prolog-abwurf) and of the planet's
    /// (wrackoede for act 1, whose landing lies there). Their props along their ways (trailing, glowing, in their bow
    /// shock) and landed with what that throws up, their flashes, blasts, smoke, fire and sparks, and their music and
    /// sounds loaded. Act 1's landing, not rehearsed before (its map is not named after its chapter), held its strike up
    /// for 231 ms and its first seconds three times for 70 to 190 ms; the pod streaking into Abwurf 460 ms before it was.
    /// </summary>
    public static void RehearseGround(Node3D stage, Vector3 at, string map, string planet, bool deck)
    {
        var root = System.IO.Path.Combine(Paths.Root, "data", "planets");
        var files = deck
            ? Every()
            : new[] { map.Contains('-') ? map.Split('-')[0] : null, planet }
                .Where(f => !string.IsNullOrEmpty(f) && System.IO.Directory.Exists(System.IO.Path.Combine(root, f)))
                .Distinct(StringComparer.OrdinalIgnoreCase)
                .SelectMany(f => System.IO.Directory.GetFiles(System.IO.Path.Combine(root, f!), "*.cut"));
        var cues = Parts(files, deck).SelectMany(p => p.Cues).Where(c => !c.Space).ToList();
        if (cues.Count == 0)
            return;
        var effects = new Effects { Name = "WarmCutsceneEffects" };
        stage.AddChild(effects);
        var spot = 0;
        // A little apart, so that each is drawn and none hides another wholly.
        Rehearse(cues, stage, effects, space: false, () => at + new Vector3((spot++ % 5 - 2) * 6, 0, 0), to => to + new Vector3(0, 40, 30));
    }

    // Every cutscene's script.
    private static IEnumerable<string> Every()
    {
        var planets = System.IO.Path.Combine(Paths.Root, "data", "planets");
        return System.IO.Directory.Exists(planets)
            ? System.IO.Directory.GetFiles(planets, "*.cut", System.IO.SearchOption.AllDirectories)
            : [];
    }

    // The parts of these scripts played on a deck or outside.
    private static IEnumerable<CutscenePart> Parts(IEnumerable<string> files, bool deck)
    {
        foreach (var path in files)
        {
            CutscenePart? part = null;
            try
            {
                part = CutsceneScript.Load(path).Part(deck);
            }
            catch (Exception error)
            {
                GD.PrintErr($"warm-up: cutscene {path}: {error.Message}");
            }
            if (part is not null)
                yield return part;
        }
    }

    // One of each thing these cues show, put up under root (each at the next spot, a prop coming from where `from` says)
    // and run through as the cutscene runs it: its props along their ways, shocked, then landed.
    private static void Rehearse(IEnumerable<CutsceneCue> cues, Node3D root, Effects effects, bool space, Func<Vector3> next, Func<Vector3, Vector3> from)
    {
        var props = new List<(string Name, SceneProp Prop, CutsceneCue Cue)>();
        foreach (var cue in cues)
        {
            switch (cue.Kind)
            {
                case "explosion" when space:
                    effects.SpaceBlast(next(), cue.Number(1));
                    break;
                case "explosion":
                    effects.Explosion(next(), cue.Number(1));
                    break;
                case "impact" when space:
                    effects.PlanetImpact(next(), Vector3.Up, cue.Number(1));
                    break;
                // As the cutscene strikes the ground: a flash, a blast and a column of smoke.
                case "impact":
                    var struck = next();
                    RehearseFlash(root, struck, cue.Number(1), new Color(1, 0.85f, 0.6f));
                    effects.Explosion(struck, cue.Number(1));
                    Emit(effects, Effects.Plume(8, 20, cue.Number(1) * 2, cue.Number(1) / 3, new Color(0.16f, 0.15f, 0.14f, 0.85f)), next());
                    break;
                case "sparks":
                    effects.SparkShower(next(), null, (int)cue.Number("amount", 40));
                    break;
                case "fire" when (space ? Effects.HullFire(cue.Number(1), cue.Number(2)) : Effects.DamageFire(cue.Number(1), cue.Number(2))) is { } fire:
                    Emit(effects, fire, next());
                    break;
                case "smoke":
                    var size = cue.Number(1);
                    Emit(effects, space ? Effects.SpaceSmoke(size, cue.Number("rise", 14))
                        : Effects.Plume(8, cue.Number("rise", 14), size * 6, size, new Color(0.16f, 0.15f, 0.14f, 0.85f)), next());
                    break;
                case "flash":
                    var colour = cue.Text("colour") is { } rgb && CutscenePoint.Parse(rgb)[0] is var c ? new Color(c.X, c.Y, c.Up) : new Color(1, 0.85f, 0.6f);
                    RehearseFlash(root, next(), cue.Number(1), colour);
                    break;
                case "shot" when !space && cue.Args.Count > 0:
                    var muzzle = next();
                    effects.Shot(muzzle, muzzle + Vector3.Forward * 20, cue.Args[0], cue.Number("speed", 90));
                    effects.EnergySplat(muzzle + Vector3.Forward * 20, cue.Args[0], Vector3.Forward);
                    break;
                case "prop":
                    var path = cue.Args[1].Contains('/') ? $"res://assets/story/{cue.Args[1]}.glb" : $"res://assets/story/props/{cue.Args[1]}.glb";
                    if (!ResourceLoader.Exists(path) || GD.Load<PackedScene>(path) is not { } scene || scene.Instantiate() is not Node3D model)
                        break;
                    Rehearsed.Add(scene);
                    root.AddChild(model);
                    var to = next();
                    var prop = new SceneProp(model, from(to), to, cue, effects);
                    if (cue.Number("engines", 0) > 0)
                        Effects.Engines(model, cue.Args[1], cue.Number("engines", 0));
                    // Moved along a little, so that its trail has a way to draw.
                    for (var step = 0; step < 4; step++)
                        prop.Update(null!, cue.At + Mathf.Max(cue.Number(4), 0.01f) * step / 4);
                    props.Add((cue.Args[0], prop, cue));
                    break;
                case "bowshock" when props.FindLast(p => p.Name == cue.Args[0]) is { Prop: { } shocked, Cue: { } shockedCue }:
                    shocked.Bowshock(Mathf.Max(cue.Number(1), 1), 0, 0, cue.Number("size", 0));
                    shocked.Update(null!, shockedCue.At + Mathf.Max(shockedCue.Number(4), 0.01f) * 0.8f);
                    break;
                // The music and sounds loaded before (the music's first frame held the cutscene's first frame up).
                case "music" when ResourceLoader.Exists($"res://assets/{cue.Args[0]}.ogg"):
                    Rehearsed.Add(GD.Load<AudioStream>($"res://assets/{cue.Args[0]}.ogg"));
                    break;
                case "sound" when ResourceLoader.Exists($"res://assets/story/sfx/{cue.Args[0]}.ogg"):
                    Rehearsed.Add(GD.Load<AudioStream>($"res://assets/story/sfx/{cue.Args[0]}.ogg"));
                    break;
                case "line":
                    var voice = $"res://assets/story/voice/{Lang.Code}/{cue.Args[0]}.ogg";
                    if (!ResourceLoader.Exists(voice))
                        voice = $"res://assets/story/voice/en/{cue.Args[0]}.ogg";
                    if (ResourceLoader.Exists(voice))
                        Rehearsed.Add(GD.Load<AudioStream>(voice));
                    break;
            }
        }
        // Those that land, landed: what their strike throws up (the blast in a ring round a wide hull, the sand shot up
        // and the dust rolling out, the scorch, the embers about a hot bow), and a moment of each after.
        foreach (var (_, prop, cue) in props.Where(p => p.Cue.Number("land", 0) > 0))
        {
            var down = cue.At + Mathf.Max(cue.Number(4), 0.01f);
            foreach (var after in new[] { 0f, 0.05f, 0.3f, 1f })
                prop.Update(null!, down + after);
        }
    }

    // Particles put up emitting, as a cue's are.
    private static void Emit(Node parent, GpuParticles3D particles, Vector3 at)
    {
        parent.AddChild(particles);
        particles.GlobalPosition = at;
        particles.Emitting = true;
    }

    // A cue's flash at its brightest, and its light.
    private static void RehearseFlash(Node3D root, Vector3 at, float size, Color colour)
    {
        var flash = FxShaders.NewFlash(colour, 6, size, 6);
        flash.SetInstanceShaderParameter("energy", 6f);
        root.AddChild(flash);
        flash.GlobalPosition = at;
        var light = new OmniLight3D { LightColor = colour, LightEnergy = 12, OmniRange = Mathf.Max(size, 1) * 2, ShadowEnabled = false };
        root.AddChild(light);
        light.GlobalPosition = at;
    }
}
