using Godot;

namespace Machines.Game;

/// <summary>
/// The look part by part (<see cref="GraphicsParts"/>), opened from the options: a whole look at the top and the
/// graphics quality (<see cref="GraphicsQuality"/>), then the ground, the machines and buildings, the lighting and sky, the effects, the weather and the trees and rocks, each
/// with a line on what its choice shows. Changing a part makes the look custom, unless the parts then make one of
/// the others; choosing a look sets every part. It is the same before a match and over one, where the new look shows
/// from the next match.
/// </summary>
public partial class GraphicsPage(Action back, bool inGame) : MenuPage(back)
{
    /// <summary>A part's row: its choice, the line under it, which choice the parts hold and what each shows.</summary>
    private sealed record Part(ChipChoice Choice, Label Note, Func<GraphicsParts, int> Of, string[] Notes);

    private readonly List<Part> _parts = [];
    private ChipChoice _look = null!;

    private static Look[] Looks => GraphicsSettings.Looks;
    private Label _lookNote = null!;
    private ChipChoice _bloom = null!;
    private Label _bloomNote = null!;
    private string[] _bloomNotes = [];
    private ChipChoice _dirt = null!;

    /// <summary>What each graphics quality does, in its order.</summary>
    private static readonly string[] QualityNotes =
    [
        "As many frames as can be, also on old computers: painted shadows instead of the sun's, no grass, no ambient occlusion, reflections or haze, drawn smaller.",
        "For older graphics cards: drawn smaller and sharpened up, simple shadows, no ambient occlusion, bounced light, reflections or haze, half the grass and weather.",
        "Drawn a little smaller and sharpened up, with ambient occlusion, reflections and haze, but no bounced light; less grass and weather.",
        "The remake as it was made: everything at full size, with ambient occlusion, bounced light, reflections, haze and soft shadows.",
        "For strong graphics cards: finer ambient occlusion and bounced light, larger and softer shadows, finer haze, grass further out and more detail far off.",
    ];

    /// <summary>What each way of bringing the picture up to size does, in its order.</summary>
    private static readonly string[] FsrNotes =
    [
        "Drawn at full size.",
        "Drawn smaller and sharpened up: faster, without ghosts.",
        "Built from several frames: smoother edges, but moving things leave a ghost.",
    ];

    protected override void Build()
    {
        var page = Column(Gap);
        AddChild(page);
        page.AddChild(Heading("Graphics"));

        var chip = new ChipPanel { Padding = 28, SizeFlagsVertical = SizeFlags.ShrinkBegin };
        var rows = Column(14);
        chip.AddChild(rows);
        page.AddChild(chip);

        _look = new ChipChoice(Looks.Select(GraphicsSettings.Name), Array.IndexOf(Looks, GraphicsSettings.Look));
        _look.ItemSelected += i =>
        {
            GraphicsSettings.Look = Looks[i];
            Refresh();
        };
        _lookNote = Note();
        rows.AddChild(Row("Look", _look, _lookNote));
        // How much the remake's look may cost, apart from the look itself.
        var quality = new ChipChoice(["Fastest", "Low", "Medium", "High", "Ultra"], (int)GraphicsSettings.Quality);
        var qualityNote = Note();
        qualityNote.Text = (GraphicsSettings.QualityMeasured ? Lang.T("Chosen to suit this computer.") + " " : "") + Lang.T(QualityNotes[(int)GraphicsSettings.Quality]);
        // The size the 3D picture is drawn at and how it is brought up to the window's, taken at once, over a match too.
        var fsr = new ChipChoice(["Off", "FSR 1", "FSR 2"], (int)GraphicsSettings.Upscaling);
        var resolution = new HSlider
        {
            MinValue = GraphicsSettings.LowestResolution, MaxValue = GraphicsSettings.HighestResolution, Step = 0.01, Value = GraphicsSettings.Resolution,
            CustomMinimumSize = new Vector2(220, 40), SizeFlagsVertical = SizeFlags.ShrinkCenter,
        };
        var share = MenuTheme.Label("", 22, MenuTheme.Text, HorizontalAlignment.Right);
        share.CustomMinimumSize = new Vector2(76, 0);
        share.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        var fsrNote = Note();
        void ShowFsr()
        {
            fsr.Selected = (int)GraphicsSettings.Upscaling;
            resolution.Editable = GraphicsSettings.Upscaling != Upscaling.Off;
            resolution.Modulate = resolution.Editable ? Colors.White : new Color(1, 1, 1, 0.35f);
            resolution.SetValueNoSignal(GraphicsSettings.Resolution);
            share.Text = $"{GraphicsSettings.Resolution * 100:0} %";
            fsrNote.Text = FsrNotes[fsr.Selected];
        }
        fsr.ItemSelected += i =>
        {
            GraphicsSettings.Upscaling = (Upscaling)i;
            ShowFsr();
        };
        resolution.ValueChanged += value =>
        {
            GraphicsSettings.Resolution = (float)value;
            ShowFsr();
        };
        quality.ItemSelected += i =>
        {
            GraphicsSettings.Quality = (GraphicsQuality)i;
            qualityNote.Text = QualityNotes[i];
            ShowFsr();
        };
        rows.AddChild(Row("Quality", quality, qualityNote));
        // Not held to the screen the picture follows the mouse sooner, and shows what the computer can do.
        var pace = new ChipChoice(["Screen", "Unlimited"], FrameRate.Unlimited ? 1 : 0);
        pace.ItemSelected += i => FrameRate.Unlimited = i == 1;
        var shown = new ChipChoice(["Off", "On"], FrameRate.Shown ? 1 : 0);
        shown.ItemSelected += i => FrameRate.Shown = i == 1;
        var counter = Setting("Show frames per second", shown, 0);
        rows.AddChild(Setting("Frame rate", Line(24, pace, counter), 260));
        pace.SizeFlagsHorizontal = counter.SizeFlagsHorizontal = SizeFlags.ExpandFill;
        fsr.CustomMinimumSize = new Vector2(320, 0);
        fsr.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        rows.AddChild(Setting("FSR and 3D resolution", Line(24, fsr, resolution, share, fsrNote), 260));
        ShowFsr();
        rows.AddChild(new HSeparator());

        var sharp = HdTextures.Made ? "" : " Import the original again in the options to make them.";
        rows.AddChild(Choice("Ground", ["Original", "Sharpened", "Painted"], p => (int)p.Terrain, (p, i) => p with { Terrain = (TerrainLook)i },
        [
            "The original's ground and its pictures.",
            "The original's ground, its pictures upscaled with relief and roughness." + sharp,
            "A finer shape that casts shadows; the natural planets painted with photographed ground.",
        ]));
        // The HD models, while unfinished, only where this build offers them; they are the last of the three.
        string[] models = ["Original", "Overhauled", "HD"];
        string[] modelNotes =
        [
            "The original's models and textures.",
            "The original's models with rounded edges, baked shading, sharper textures and a little sheen.",
            "The remade models in the original's rigs; those not remade yet show overhauled.",
        ];
        var offered = GraphicsSettings.ModelLooks;
        rows.AddChild(Choice("Machines & buildings", [.. offered.Select(m => models[(int)m])], p => Math.Max(0, Array.IndexOf(offered, p.Models)), (p, i) => p with { Models = offered[i] },
            [.. offered.Select(m => modelNotes[(int)m])]));
        rows.AddChild(Choice("Lighting & sky", ["Original", "Remake"], p => p.Lighting ? 1 : 0, (p, i) => p with { Lighting = i == 1 },
        [
            "The original's light.",
            "Tone mapping, a colour grade for each planet, eyes that adapt to the light, glow, ambient occlusion, soft shadows, smooth edges, photographed skies, deeper shade in canyons and hollows, darker halls indoors and headlights and lamps at night and indoors.",
        ]));
        rows.AddChild(Choice("Effects", ["Original", "Remake"], p => p.Effects ? 1 : 0, (p, i) => p with { Effects = i == 1 },
        [
            "The original's explosions and shots.",
            "Explosions that bend the air, machines flying apart, sparks and debris bouncing off the ground, hulls rocking on their springs, grass pressed down, smoke, tracks, scorch marks and the light of fire.",
        ]));
        rows.AddChild(Choice("Weather", ["Off", "On"], p => p.Weather ? 1 : 0, (p, i) => p with { Weather = i == 1 },
        [
            "No weather, as in the original.",
            "Sand, snow, rain or ash as the planet has them, clouds whose shadows drift over the land, and storms now and then.",
        ]));
        rows.AddChild(Choice("Trees & rocks", ["Original", "Remake"], p => p.Scenery ? 1 : 0, (p, i) => p with { Scenery = i == 1 },
        [
            "The original's trees and rocks.",
            "The remade trees and rocks; on the painted ground grass and stones grow too.",
        ]));

        // Not parts of the look: they change none of the looks, and show from the next match as the parts do. One row
        // for both and no line above, or the page would grow past the screen.
        _bloomNotes =
        [
            "No glow round bright light.",
            "A soft glow round fire, explosions, glowing eyes and lamps.",
            "A wide, strong glow round every bright light.",
        ];
        _bloom = new ChipChoice(GraphicsSettings.BloomLevels, GraphicsSettings.Bloom);
        _bloom.ItemSelected += i =>
        {
            GraphicsSettings.Bloom = i;
            Refresh();
        };
        _dirt = new ChipChoice(["Off", "On"], GraphicsSettings.LensDirt ? 1 : 0)
        {
            CustomMinimumSize = new Vector2(180, 0),
            SizeFlagsVertical = SizeFlags.ShrinkCenter,
        };
        _dirt.ItemSelected += i =>
        {
            GraphicsSettings.LensDirt = i == 1;
            Refresh();
        };
        var dirtName = MenuTheme.Paragraph("Lens dirt", 22, MenuTheme.Text);
        dirtName.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        dirtName.AutowrapMode = TextServer.AutowrapMode.Off;
        dirtName.SizeFlagsHorizontal = SizeFlags.ShrinkBegin;
        _bloomNote = Note();
        _bloom.CustomMinimumSize = new Vector2(320, 0);
        _bloom.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        rows.AddChild(Setting("Bloom", Line(24, _bloom, dirtName, _dirt, _bloomNote), 260));

        if (inGame)
            page.AddChild(MenuTheme.Paragraph("The new look shows from the next match.", 22, MenuTheme.Text));
        var backButton = Button("Back", Back);
        backButton.CustomMinimumSize = new Vector2(400, 76);
        page.AddChild(Line(Gap, [backButton, .. Downloads()]));
        Refresh();
        SwitchOn();
        Focus(_look);
    }

    /// <summary>
    /// The looks a download left out, to be fetched at the next start, and those that could go: a button each with its size,
    /// and what has been asked for (<see cref="AssetDownload.Choose"/>). Nothing in a checkout.
    /// </summary>
    private Control[] Downloads()
    {
        if (AssetDownload.Variant(Paths.Root) is not { } variant || inGame)
            return [];
        var there = GraphicsSettings.Downloaded;
        var used = GraphicsSettings.DownloadOf(GraphicsSettings.Look == Look.Custom ? GraphicsSettings.Parts.Models switch
        {
            ModelLook.Hd => Look.Hd,
            ModelLook.Overhauled => Look.Overhauled,
            _ => Look.Classic,
        } : GraphicsSettings.Look);
        var note = Note();
        note.SizeFlagsHorizontal = SizeFlags.ExpandFill;
        note.Text = AssetDownload.State.Load(Paths.Root).Wanted is not null ? Lang.T("Changes to the download come at the next start, with the CD in.") : "";
        var buttons = new List<Control>();
        void Offer(string text, int looks, long bytes)
        {
            if (bytes <= 0)
                return;
            var button = Button($"{Lang.T(text)} ({DiscGatePage.Bytes(bytes)})", () =>
            {
                AssetDownload.Choose(Paths.Root, looks);
                note.Text = Lang.T("Changes to the download come at the next start, with the CD in.");
            });
            button.CustomMinimumSize = new Vector2(400, 76);
            buttons.Add(button);
        }
        foreach (var (look, text) in new[] { (Look.Overhauled, "Download Overhauled"), (Look.Hd, "Download HD") })
            if ((there & GraphicsSettings.DownloadOf(look)) == 0 && AssetDownload.Change(Paths.Root, variant, there | GraphicsSettings.DownloadOf(look)) is { } more)
                Offer(text, there | GraphicsSettings.DownloadOf(look), more.Download);
        if (there != used && AssetDownload.Change(Paths.Root, variant, used) is { } less)
            Offer("Remove the other looks", used, less.Freed);
        return [.. buttons, note];
    }

    /// <summary>A part's row; changing it changes that part alone.</summary>
    private HBoxContainer Choice(string name, string[] items, Func<GraphicsParts, int> of, Func<GraphicsParts, int, GraphicsParts> with, string[] notes)
    {
        var choice = new ChipChoice(items, of(GraphicsSettings.Parts));
        choice.ItemSelected += i =>
        {
            GraphicsSettings.Parts = with(GraphicsSettings.Parts, i);
            Refresh();
        };
        var note = Note();
        _parts.Add(new Part(choice, note, of, notes));
        return Row(name, choice, note);
    }

    private static HBoxContainer Row(string name, ChipChoice choice, Label note)
    {
        choice.CustomMinimumSize = new Vector2(320, 0);
        choice.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        return Setting(name, Line(24, choice, note), 260);
    }

    private static Label Note()
    {
        var note = MenuTheme.Paragraph("", 20, MenuTheme.Dim);
        note.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        return note;
    }

    /// <summary>Shows every choice as the parts now are.</summary>
    private void Refresh()
    {
        var parts = GraphicsSettings.Parts;
        _look.Selected = Array.IndexOf(Looks, parts.Look);
        _lookNote.Text = parts.Look switch
        {
            Look.Classic => "Everything as the original had it.",
            Look.Overhauled => "The original's models sharpened on the painted ground, with the remake's lighting, effects, weather, trees and rocks.",
            Look.Hd => "The remade models on the painted ground, with the rest of the remake.",
            _ => "Each part as chosen below.",
        };
        foreach (var part in _parts)
        {
            part.Choice.Selected = part.Of(parts);
            part.Note.Text = part.Notes[part.Choice.Selected];
        }
        // Bloom not chosen yet follows the look's light (see GraphicsSettings.Bloom).
        _bloom.Selected = GraphicsSettings.Bloom;
        _dirt.Selected = GraphicsSettings.LensDirt ? 1 : 0;
        _bloomNote.Text = _bloomNotes[_bloom.Selected];
    }
}
