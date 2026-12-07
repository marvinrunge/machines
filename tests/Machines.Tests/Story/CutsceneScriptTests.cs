using System.Text.Json;
using Machines.Game;
using Machines.Import.Model;
using Machines.Import.Planets;
using Machines.Import.Scenarios;

namespace Machines.Tests.Story;

/// <summary>
/// The story's cutscenes as data (plan WP-N): the script format, and the prologue's script, "Abwurf" (Erwischt is played now, not filmed),
/// checked against the deck, the voice lines, the sounds and the props they name.
/// </summary>
public class CutsceneScriptTests
{
    private static string Repo => Path.GetFullPath(Path.Combine(RepoPaths.OriginalDataFolder(), "..", ".."));

    private static string Prologue(string file) => Path.Combine(Repo, "data", "planets", "prolog", file);

    // A script by its name, in whichever planet's folder it lies (the prologue's, Wracköde's).
    private static CutsceneScript Script(string name) =>
        CutsceneScript.Load(Directory.GetFiles(Path.Combine(Repo, "data", "planets"), name + ".cut", SearchOption.AllDirectories).Single());

    private static readonly Lazy<Deck> DeckLoader = new(() => DeckParser.Load(Prologue("prolog.deck")));

    private static readonly string[] Names = ["abwurf", "landung", "kraterrand"];

    // ---- the format ------------------------------------------------------------------------------

    [Fact]
    public void A_script_reads_its_parts_takes_and_cues()
    {
        var script = CutsceneScript.Parse("""
            // a comment
            cutscene probe
            bars 0.1
            blend 0.4
            part inside deck
            take one 2 cockpit locator look=core@4 rate=2
            take two 1.5 cam cam_x fov=38 // a comment after a line
            at 1 shake core@4 12 2
            at 0.5 line P_ANN_C1
            part out outside
            take far 3 fixed 1,2,3 look=ship
            at 0 prop ship mothership 0,0,100 10,0,50 3 nose=-x glow=3
            """);
        Assert.Equal("probe", script.Name);
        Assert.Equal(0.1f, script.Bars);
        Assert.Equal(0.4f, script.Blend);
        var inside = script.Part(onDeck: true)!;
        Assert.Equal("inside", inside.Name);
        Assert.Equal(3.5f, inside.Length);
        Assert.Equal(2f, inside.StartOf(1));
        Assert.Equal(["one", "two"], inside.Takes.Select(t => t.Name));
        Assert.Equal("locator", inside.Takes[0].Subject);
        Assert.Equal("core@4", inside.Takes[0].Text("look"));
        Assert.Equal(38, inside.Takes[1].Number("fov", 0));
        // Cues are kept in the order of their moments.
        Assert.Equal(["line", "shake"], inside.Cues.Select(c => c.Kind));
        Assert.Equal(12, inside.Cues[1].Number(1));
        var outside = script.Part(onDeck: false)!;
        Assert.Equal("mothership", outside.Cues[0].Args[1]);
        Assert.Equal("-x", outside.Cues[0].Text("nose"));
    }

    [Theory]
    [InlineData("take a 1 cockpit locator", "outside a part")]
    [InlineData("part p deck\ntake a 1 dolly x", "no camera kind 'dolly'")]
    [InlineData("part p deck\ntake a 0 cam x", "more than 0 seconds")]
    [InlineData("part p deck\ntake a 1 cockpit", "names its who")]
    [InlineData("part p deck\ntake a 1 cam c\nat 1 boom x", "no cue 'boom'")]
    [InlineData("part p deck\ntake a 1 cam c\nat 1 shake core 4", "takes 3 arguments, not 2")]
    [InlineData("part p deck\ntake a 1 cam c\nat soon line X", "'soon' is not a number")]
    [InlineData("part p sky\ntake a 1 cam c", "deck|outside")]
    [InlineData("part p deck\ntake a 1 cam c fov=3 fov=4", "'fov=' twice")]
    [InlineData("frame 3", "is not a cutscene line")]
    public void A_wrong_line_is_told_with_its_number(string body, string why)
    {
        var error = Assert.Throws<FormatException>(() => CutsceneScript.Parse("cutscene probe\n" + body, "probe.cut"));
        Assert.Contains(why, error.Message);
        Assert.StartsWith("probe.cut:", error.Message);
    }

    [Fact]
    public void A_script_without_a_name_or_a_take_is_refused()
    {
        Assert.Throws<FormatException>(() => CutsceneScript.Parse("part p deck\ntake a 1 cam c"));
        Assert.Throws<FormatException>(() => CutsceneScript.Parse("cutscene probe\npart p deck"));
    }

    [Fact]
    public void Points_are_names_lifted_names_or_metres_with_alternatives()
    {
        Assert.Equal([new CutscenePoint("core", 0, 0, 4)], CutscenePoint.Parse("core@4"));
        Assert.Equal([new CutscenePoint(null, 88, 133.5f, -2)], CutscenePoint.Parse("88,133.5,-2"));
        Assert.Equal([new CutscenePoint("reaper", 0, 0, 3.2f), new CutscenePoint(null, 80, 125, 3)], CutscenePoint.Parse("reaper@3.2|80,125,3"));
        // A point on a prop in its own metres, turning with it.
        Assert.Equal([new CutscenePoint("ship", 150, -200, -60, Local: true)], CutscenePoint.Parse("ship@150,-200,-60"));
        Assert.Throws<FormatException>(() => CutscenePoint.Parse("1,2"));
        Assert.Throws<FormatException>(() => CutscenePoint.Parse("ship@1,2"));
        Assert.Throws<FormatException>(() => CutscenePoint.Parse("core@high"));
    }

    [Fact]
    public void Space_parts_play_with_the_map_part_beside_them()
    {
        var script = CutsceneScript.Parse("""
            cutscene probe
            part before space planet=0,9000,-9000 radius=9000 sun=200,30
            take a 2 chase ship offset=1,2,3 to=4,5,6 look=ship@-10,0,0
            at 0 prop ship space/mothership 0,0,0 0,100,0 5 nose=-x
            at 1 explosion ship@1,2,3 40
            part bay deck
            take b 3 cam cam_x
            at 0.5 line P_ANN_C1
            part after space
            take c 4 fixed ship@10,-20,30 look=pod|ship
            at 1 impact 0,10,-20 300
            at 2 bowshock ship 2 ease=1
            part out outside
            take d 1 fixed 1,2,3
            """);
        // The space part before the deck's plays first, the one after it next: one run, as one part.
        var run = script.Part(onDeck: true)!;
        Assert.Equal("bay", run.Name);
        Assert.True(run.HasSpace);
        Assert.Equal(["a", "b", "c"], run.Takes.Select(t => t.Name));
        Assert.Equal([true, false, true], run.Takes.Select(t => t.Space));
        Assert.Equal(9, run.Length);
        // Cues keep their moments within the run, and whether they belong to space.
        Assert.Equal([(0f, true), (1f, true), (2.5f, false), (6f, true), (7f, true)], run.Cues.Select(c => (c.At, c.Space)));
        Assert.Equal("200,30", run.Options["sun"]);
        // The outside part has no space beside it.
        var outside = script.Part(onDeck: false)!;
        Assert.False(outside.HasSpace);
        Assert.Equal(1, outside.Length);
    }

    [Theory]
    [InlineData("part p space\ntake a 1 cam c", "space")]
    [InlineData("part p space\ntake a 1 fixed 0,0,0", "goes with a deck or outside part")]
    public void Space_parts_are_filmed_fixed_or_chasing_beside_a_map_part(string body, string why)
    {
        var error = Assert.Throws<FormatException>(() => CutsceneScript.Parse("cutscene probe\n" + body, "probe.cut"));
        Assert.Contains(why, error.Message);
    }

    // ---- the prologue's scripts --------------------------------------------------------------------

    [Fact]
    public void Abwurf_burns_drops_and_strikes_in_space_around_the_bay_then_lands_outside()
    {
        var script = Script("abwurf");
        var bay = script.Part(onDeck: true)!;
        Assert.True(bay.HasSpace);
        Assert.All(bay.Takes.Where(t => !t.Space), t => Assert.Equal("cam_abwurf_1", t.Subject));
        // The burning ship first (cut 1), then the bay, then the fall (cuts 2 to 4).
        Assert.True(bay.Takes[0].Space && bay.Takes[^1].Space);
        var first = bay.Takes.ToList().FindIndex(t => !t.Space);
        Assert.InRange(bay.StartOf(first), 8, 15);
        var ship = bay.Cues.First(c => c is { Kind: "prop", Space: true } && c.Args[1] == "space/mothership");
        Assert.Equal(0, ship.At);
        var from = CutscenePoint.Parse(ship.Args[2]).Single();
        var to = CutscenePoint.Parse(ship.Args[3]).Single();
        var descentAngle = Math.Atan2(from.Up - to.Up, to.Y - from.Y) * 180 / Math.PI;
        Assert.InRange(descentAngle, 4, 7);
        Assert.Contains(bay.Cues, c => c is { Kind: "explosion", Space: true } && c.At < bay.StartOf(first));
        // It races into the planet: glowing, trailing, in its bow shock, and strikes.
        var dive = bay.Cues.Last(c => c is { Kind: "prop" } && c.Args[1] == "space/mothership");
        Assert.True(dive.Number("glow", 0) > 0 && dive.Number("trail", 0) > 0);
        Assert.Contains(bay.Cues, c => c is { Kind: "bowshock" } && c.Args[0] == "ship");
        Assert.Contains(bay.Cues, c => c.Kind == "impact" && c.At >= dive.At);
        // The pod's own entry in its shock.
        Assert.Contains(bay.Cues, c => c is { Kind: "bowshock" } && c.Args[0] == "pod");
        // The run ends black: the story loads the outside then.
        var black = bay.Cues.Last(c => c.Kind == "fade");
        Assert.Equal(1, black.Number(0));
        Assert.True(black.At + black.Number(1) <= bay.Length);

        var outside = script.Part(onDeck: false)!;
        Assert.False(outside.HasSpace);
        Assert.InRange(outside.Length, 10, 20);
        // The mothership's smoke has had time to rise since the strike, but is not already at the end of its plume.
        var smoke = Assert.Single(outside.Cues, c => c.Kind == "smoke" && c.At == 0);
        var impact = Assert.Single(bay.Cues, c => c.Kind == "impact");
        Assert.InRange(Math.Abs(smoke.Number("early", 0) - (bay.Length - impact.At)), 0, 1);
        var pod = outside.Cues.Last(c => c is { Kind: "prop" } && c.Args[1] == "pod_drop");
        Assert.True(pod.Number("land", 0) > 0, "the pod lands hard");
        // Dusk, and darker than the planet's own dusk (FilmCamera's dim): the ship's glow has to carry the picture.
        var dusk = Assert.Single(outside.Cues, c => c.Kind == "dusk");
        Assert.InRange(dusk.Number(0), 0.7f, 1);
        Assert.InRange(dusk.Number("dim", 0), 0.3f, 0.9f);
        Assert.Contains(outside.Cues, c => c.Kind == "silence" && c.At > pod.At + pod.Number(4));
        var end = outside.Cues.Last(c => c.Kind == "fade");
        Assert.Equal(1, end.Number(0));
        Assert.True(end.At + end.Number(1) <= outside.Length);
        Assert.True(File.Exists(Path.Combine(Repo, "game", "assets", "story", "space", "mothership.glb")));
    }

    [Theory]
    [MemberData(nameof(Scripts))]
    public void Every_name_a_script_uses_is_there(string name)
    {
        var script = Script(name);
        var deck = DeckLoader.Value;
        var lines = VoiceLines();
        var table = TableLines();
        // Each run as it plays: a space part with the map part it goes with, so its points may name that part's props.
        foreach (var part in new[] { script.Part(onDeck: true), script.Part(onDeck: false) }.OfType<CutscenePart>())
        {
            var props = part.Cues.Where(c => c.Kind == "prop").Select(c => c.Args[0]).ToHashSet();
            bool Known(string text) => CutscenePoint.Parse(text).All(p => p.Name is null
                || CutsceneScript.Special.Contains(p.Name) || CutsceneScript.Roles.ContainsKey(p.Name) || props.Contains(p.Name)
                || (part.OnDeck && (deck.Markers.Any(m => m.Name == p.Name) || deck.Cameras.Any(c => c.Name == p.Name)
                    || deck.Zones.Any(z => z.Name == p.Name))));
            foreach (var take in part.Takes)
            {
                var where = $"{name}.cut:{take.Line}";
                switch (take.Kind)
                {
                    case "cam":
                        Assert.True(part.OnDeck && deck.Cameras.Any(c => c.Name == take.Subject), $"{where}: no deck camera {take.Subject}");
                        break;
                    case "rail":
                        Assert.True(part.OnDeck && deck.Rails.Any(r => r.Name == take.Subject), $"{where}: no deck rail {take.Subject}");
                        break;
                    case "cockpit":
                        Assert.True(CutsceneScript.Special.Contains(take.Subject!) || CutsceneScript.Roles.ContainsKey(take.Subject!), $"{where}: nobody called {take.Subject}");
                        break;
                    case "fixed":
                        Assert.True(Known(take.Subject!), $"{where}: no point {take.Subject}");
                        break;
                    case "chase":
                        Assert.True(props.Contains(take.Subject!), $"{where}: no prop {take.Subject}");
                        break;
                }
                foreach (var key in new[] { "look", "lookto", "to" })
                    if (take.Text(key) is { } point)
                        Assert.True(Known(point), $"{where}: no point {point}");
            }
            foreach (var cue in part.Cues)
            {
                var where = $"{name}.cut:{cue.Line}";
                Assert.InRange(cue.At, 0, part.Length);
                var points = cue.Kind switch
                {
                    "shake" or "explosion" or "sparks" or "fire" or "smoke" or "flash" or "impact" => [cue.Args[0]],
                    "shot" => [cue.Args[1], cue.Args[2]],
                    "prop" => [cue.Args[2], cue.Args[3]],
                    _ => Array.Empty<string>(),
                };
                foreach (var point in points.Concat(new[] { cue.Text("at"), cue.Text("toward") }.OfType<string>()))
                    Assert.True(Known(point), $"{where}: no point {point}");
                // A line is voiced, or one of the game's table shown as text only (act 1's HUD).
                if (cue.Kind == "line")
                    Assert.True(lines.ContainsKey(cue.Args[0]) || table.Contains(cue.Args[0]), $"{where}: no line {cue.Args[0]}");
                if (cue.Kind == "sound")
                    Assert.True(File.Exists(Path.Combine(Repo, "game", "assets", "story", "sfx", cue.Args[0] + ".ogg")), $"{where}: no sound {cue.Args[0]}");
                if (cue.Kind == "bowshock")
                    Assert.True(props.Contains(cue.Args[0]), $"{where}: no prop {cue.Args[0]}");
                // A model by its bare name is a prop (game/assets/story/props); one with a folder is under game/assets/story; a
                // machine of Wired's is its model's id (HeroDonors: the Löscher is the Widow's).
                if (cue.Kind == "prop" && cue.Args[1] != "pod" && !HeroDonors.Chassis.Values.Contains(cue.Args[1]))
                    Assert.True(File.Exists(Path.Combine(Repo, "game", "assets", "story", cue.Args[1].Contains('/') ? cue.Args[1] + ".glb" : Path.Combine("props", cue.Args[1] + ".glb"))), $"{where}: no prop model {cue.Args[1]}");
            }
        }
    }

    public static TheoryData<string> Scripts() => new(Names);

    [Fact]
    public void Abwurf_is_also_a_film_on_its_own_desert_map_outside_the_menus()
    {
        var films = File.ReadAllLines(Path.Combine(Repo, "tools", "cinematic", "films.txt"));
        var film = Assert.Single(films, l => l.StartsWith("prolog-abwurf ")).Split(' ');
        Assert.Equal("prolog-abwurf,m_desert", film[1]);
        var scenario = ScenarioParser.Load(Path.Combine(Repo, "data", "maps", "prolog-abwurf.scn"));
        Assert.Equal(2, scenario.Races.Count);
        Assert.DoesNotContain(File.ReadAllLines(Path.Combine(Repo, "data", "maps", "maps.txt")), l => l.Contains("prolog-abwurf"));
    }

    [Fact]
    public void Act_1_opens_with_the_pods_landing_at_night_on_the_pad_where_its_pod_stands()
    {
        var script = Script("landung");
        Assert.Null(script.Part(onDeck: true));
        var outside = Assert.IsType<CutscenePart>(script.Part(onDeck: false));
        // Seen from the ground alone (the ride beside the pod is out: user 2026-12-07, no good).
        Assert.All(outside.Takes, t => Assert.True(t.Kind == "fixed", $"take {t.Name}"));
        // The drop pod comes down where act 1's pod stands, from high up out of the wreck's way, and lands hard. Its way
        // has two legs (far off, then close by), changed on a cut.
        var legs = outside.Cues.Where(c => c.Kind == "prop").ToList();
        Assert.Equal(2, legs.Count);
        Assert.All(legs, leg => Assert.Equal("pod", leg.Args[0]));
        // Its trail is a cloud of motes that scatter and go out, not a band (user 2026-12-07).
        Assert.All(legs, leg => Assert.True(leg.Number("trail", 0) > 0 && leg.Number("motes", 0) > 0, "the pod's trail is a band"));
        var pod = legs[^1];
        var cutAt = 0f;
        Assert.Contains(outside.Takes, t => MathF.Abs((cutAt += t.Seconds) - pod.At) < 0.01f);
        // It is seen falling from the first second on, for a good while (it was a far streak for four seconds after four
        // of waiting), and the camera stays on the strike long enough for the sand to go up and come down again.
        Assert.True(legs[0].At < 1, "the pod is in the sky from the start");
        var strike = pod.At + pod.Number(4);
        Assert.True(strike - legs[0].At >= 8, "the pod falls for eight seconds or more");
        // The long lens lets it run out of its picture at the end and lasts up to the strike's own cut, less than a
        // second before the strike; the wind of a pod let go is not heard (user 2026-12-07); the camera stays on the
        // strike for seven seconds.
        var far = outside.Takes.Single(t => t.Name == "verfolgung");
        Assert.InRange(far.Number("letgo", 0), 0.5f, far.Seconds - 0.5f);
        Assert.True(far.Seconds >= 6, "the long lens is cut short");
        Assert.InRange(strike - pod.At, 0.3f, 1f);
        Assert.DoesNotContain(outside.Cues, c => c.Kind == "sound" && c.Args[0] == "pod_drop_wind");
        Assert.True(outside.Takes.Single(t => t.Name == "einschlag").Seconds - (strike - pod.At) >= 7, "the strike is left too soon");
        // Its music's bass drum falls on the strike, and from there the music goes slowly; nothing of the match is heard
        // under the film (a constant rush of wind), no bed of noise is played, and no silence is cut into its end, which
        // fell into a hole (user 2026-12-07).
        var music = outside.Cues.Single(c => c.Kind == "music" && c.Args[0] != "off");
        Assert.True(File.Exists(Path.Combine(Repo, "game", "assets", music.Args[0] + ".ogg")), "the film's music is not there");
        Assert.InRange(music.Number("beat", -1), 16f, 17f);
        Assert.Equal(strike, music.Number("on", -1), 2);
        Assert.True(music.Number("beat", -1) - (strike - music.At) >= 0, "the track is not that long before its beat");
        // The film opens the act: the night's own music comes back after it.
        Assert.True(music.Number("back", 0) > 0, "act 1 stays without its music after the film");
        var off = outside.Cues.Single(c => c.Kind == "music" && c.Args[0] == "off");
        Assert.InRange(off.At, strike, strike + 2);
        Assert.True(off.Number("fade", 0) >= 8, "the music does not go slowly");
        Assert.True(script.World <= -60, "the match is heard under the film");
        Assert.DoesNotContain(outside.Cues, c => c.Kind == "silence" || (c.Kind == "sound" && c.Args[0] == "amb_fire"));
        // The strike's glare stands before the pod and outshines it (user 2026-12-07: not inside or behind it), and
        // the strike is heard in a wide hall with the same sound an octave down under it, a little quieter.
        var glare = outside.Cues.Single(c => c.Kind == "flash" && Math.Abs(c.At - strike) < 0.01);
        Assert.InRange(glare.Number("before", 0), 8, 30);
        var blows = outside.Cues.Where(c => c.Kind == "sound" && c.Args[0] == "pod_impact" && Math.Abs(c.At - strike) < 0.01).ToList();
        Assert.Equal(2, blows.Count);
        Assert.All(blows, blow => Assert.True(blow.Number("hall", 0) > 0, "the strike is heard dry"));
        var (blow, under) = (blows.Single(b => b.Number("pitch", 1) == 1), blows.Single(b => b.Number("pitch", 1) == 0.5f));
        Assert.InRange(blow.Number("db", 0) - under.Number("db", 0), 2, 6);
        // It comes down as act 1's pod will stand (upright, leaning as its pad does), so the pod the film leaves is the
        // one the trio wakes in, and along that axis (stand=1 takes its start's distance alone: its trail stands straight
        // behind it, as far off its base leads along its way, nose=-y, not tipped by a guess). It drives into the ground
        // (it hardly touched it, and seemed to hover) and throws up a wall of sand, which the game is told of at the
        // strike; and its bow goes on glowing.
        Assert.True(pod.Number("stand", 0) > 0, "the pod does not stand as act 1's pod does");
        Assert.Equal(0, pod.Number("lean", 0));
        Assert.Equal("-y", legs[0].Text("nose"));
        Assert.Equal(0, legs[0].Number("lean", 0));
        Assert.InRange(pod.Number("sink", 0), 5, 12);
        Assert.Contains(outside.Cues, c => c.Kind == "event" && c.Args[0] == "crater" && MathF.Abs(c.At - (pod.At + pod.Number(4))) < 0.1f);
        Assert.True(pod.Number("heat", 0) > 0, "the pod's bow does not glow");
        var seconds = 0f;
        var watching = outside.Takes.First(t => (seconds += t.Seconds) > strike);
        Assert.Equal("fixed", watching.Kind);
        Assert.True(seconds - strike >= 4.5f, "the take of the strike is cut before the sand has come down");
        Assert.Contains(outside.Cues, c => c.Kind == "sound" && c.Args[0] == "pod_impact" && MathF.Abs(c.At - strike) < 0.1f);
        Assert.Equal("pod_drop", pod.Args[1]);
        var (from, to) = (CutscenePoint.Parse(legs[0].Args[2])[0], CutscenePoint.Parse(pod.Args[3])[0]);
        Assert.Equal(Machines.Sim.Story.Act1.Pod.X, to.X, 0.5f);
        Assert.Equal(Machines.Sim.Story.Act1.Pod.Y, to.Y, 0.5f);
        Assert.True(from.Up > 500, "the pod comes from high up");
        Assert.True(pod.Number("land", 0) > 0, "the pod lands hard");
        // At night, as the act is: no dusk of its own. It ends black, and the trio comes to out of the black.
        Assert.DoesNotContain(outside.Cues, c => c.Kind == "dusk");
        var end = outside.Cues.Last(c => c.Kind == "fade");
        Assert.Equal(1, end.Number(0));
        Assert.True(end.At + end.Number(1) <= outside.Length);
    }

    [Fact]
    public void Act_1_ends_on_the_crater_rim_with_the_Loescher_on_the_bow_looking_up_then_black()
    {
        var script = Script(Machines.Sim.Story.Act1.FinaleFilm);
        Assert.Null(script.Part(onDeck: true));
        var outside = Assert.IsType<CutscenePart>(script.Part(onDeck: false));
        Assert.All(outside.Takes, t => Assert.Equal("fixed", t.Kind));
        // It opens from the rim's place the trio reached, looking into the crater.
        var first = CutscenePoint.Parse(outside.Takes[0].Subject!)[0];
        var rim = Machines.Sim.Story.Act1.RimView;
        Assert.True(System.Numerics.Vector2.Distance(new(first.X, first.Y), rim) < 15, "the film does not open from the rim");
        // The Löscher steps onto the bow's top, walking, then turns to face the rim.
        var bow = Machines.Sim.Story.Act1.BowTop;
        var moves = outside.Cues.Where(c => c.Kind == "prop" && c.Args[0] == "loescher").ToList();
        Assert.True(moves.Count >= 2, "the Löscher steps up and turns");
        Assert.True(moves[0].Number("walk", 0) > 0, "he walks onto the bow");
        foreach (var move in moves)
        {
            var to = CutscenePoint.Parse(move.Args[3])[0];
            Assert.True(System.Numerics.Vector2.Distance(new(to.X, to.Y), bow) < 3, $"line {move.Line}: not on the bow's top");
            Assert.Equal(moves[0].Args[1], move.Args[1]);
        }
        // Turned to the rim at the last: a machine's front (+x) turned by -facing (ActorView), facing the way to the rim.
        var turn = moves[^1].Number("turn", float.NaN);
        var facing = MathF.Atan2(rim.Y - bow.Y, rim.X - bow.X) * 180 / MathF.PI;
        Assert.InRange(turn, -facing - 10, -facing + 10);
        // The HUD knows him (text only, the game's table), and the takes close in on him.
        Assert.Contains(outside.Cues, c => c.Kind == "line" && c.Args[0] == Machines.Sim.Story.Act1.Lines.Eraser);
        Assert.Contains(outside.Takes, t => t.Text("look") is { } look && look.StartsWith("loescher", StringComparison.Ordinal));
        // It ends black, within the seconds the act waits before it ends.
        var end = outside.Cues.Last(c => c.Kind == "fade");
        Assert.Equal(1, end.Number(0));
        Assert.True(end.At + end.Number(1) <= outside.Length);
        Assert.True(outside.Length <= Machines.Sim.Story.Act1.FinaleSeconds, $"the film runs {outside.Length} s, the act ends after {Machines.Sim.Story.Act1.FinaleSeconds}");
        Assert.DoesNotContain(outside.Cues, c => c.Kind == "dusk");
    }

    // The game's line table by id (game/assets/story/prologue.lines.json): lines shown as text, voiced or not.
    private static HashSet<string> TableLines()
    {
        using var json = JsonDocument.Parse(File.ReadAllText(Path.Combine(Repo, "game", "assets", "story", "prologue.lines.json")));
        return json.RootElement.GetProperty("lines").EnumerateArray().Select(l => l.GetProperty("id").GetString()!).ToHashSet();
    }

    // The voice lines by id, with their German voice's seconds (game/assets/story/voice/manifest.json).
    private static Dictionary<string, float> VoiceLines()
    {
        using var json = JsonDocument.Parse(File.ReadAllText(Path.Combine(Repo, "game", "assets", "story", "voice", "manifest.json")));
        return json.RootElement.GetProperty("lines").EnumerateObject()
            .ToDictionary(l => l.Name, l => l.Value.TryGetProperty("de", out var de) ? de.GetProperty("seconds").GetSingle() : 0);
    }
}
