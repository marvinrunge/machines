using Godot;
using Machines.Import.Model;
using Machines.Sim.Combat;

namespace Machines.Game;

/// <summary>
/// Takes the units' icons (<see cref="UnitIcons"/>) from their HD models: run res://scenes/UnitIconStudio.tscn with
/// MACHINES_ICONS=all, or only some by a part of their model ids (MACHINES_ICONS=5_BALLISTA,4_BALLISTA). They go to
/// classic/built/icons, each under the name of the original's bitmap (agg1bolt); MACHINES_ICONS_SHEET=&lt;png&gt; also draws a
/// sheet of them beside the original's.
/// </summary>
public partial class UnitIconStudio : Node
{
    /// <summary>
    /// From where a unit is looked at (degrees: 0 straight from the front, above it its nose points right), how much larger
    /// than whole it stands, and how many pixels a row of the picture needs to count: what is thinner may be cut (antennas).
    /// </summary>
    private readonly record struct Look(float Azimuth, float Elevation, float Near = 1.12f, int Least = 9);

    // Each as the original's icon shows it, as well as that can be told from its 38 pixels (user 2026-12-23: "nah dran aber
    // ein paar random blickwinkel, am besten ähnlich dem original"); the remake's own machines in the same manner.
    private static readonly Dictionary<string, Look> Looks = new()
    {
        ["adb1lstg"] = new(-14, 2, 0.98f, 3), ["adb1mstg"] = new(20, 2, 0.98f, 3), ["adb2bbmb"] = new(24, 34), ["adb3"] = new(-26, 12),
        ["adc4mult"] = new(5, 3), ["adc4schg"] = new(-9, 3), ["adc4trch"] = new(12, 3), ["adc5puls"] = new(14, 4, 1.12f, 16), ["adc5schg"] = new(-14, 4, 1.12f, 16), ["adc6"] = new(-18, 3),
        ["ado2puls"] = new(20, 4), ["ado2schg"] = new(-22, 4), ["ado3puls"] = new(17, 3), ["ado3schg"] = new(-16, 3),
        ["aga2auto"] = new(10, 4), ["aga2plsm"] = new(18, 4), ["aga3auto"] = new(5, 5), ["aga3plsm"] = new(-10, 5),
        ["aga4auto"] = new(16, 5), ["aga4plsm"] = new(-18, 5), ["aga5"] = new(14, 6), ["aga6"] = new(-32, 14),
        ["agb3mult"] = new(38, 10), ["agb3vort"] = new(44, 10), ["agb4mult"] = new(40, 10, 1.02f), ["agb5"] = new(34, 9),
        ["agg1bolt"] = new(-28, 5), ["agg1elec"] = new(-20, 5), ["agg2bolt"] = new(48, 6), ["agg2elec"] = new(54, 6), ["agg2flm1"] = new(62, 5),
        ["agg3hvy1"] = new(-24, 7), ["agg4"] = new(38, 7), ["agg5"] = new(-34, 8),
        ["agk3hvy2"] = new(-14, 3), ["agk3plsm"] = new(12, 3), ["agk4mult"] = new(22, 3), ["agk4plsm"] = new(26, 4), ["agk5mult"] = new(6, 4), ["agk5plsm"] = new(16, 4),
        ["agn5"] = new(12, 2), ["cob3"] = new(30, 5, 1.02f), ["cod1"] = new(48, 7), ["como4"] = new(-52, 6), ["como5"] = new(-56, 7), ["como6"] = new(-40, 9),
        ["log1"] = new(5, 5), ["log2"] = new(-24, 6), ["log3"] = new(36, 6, 1.45f, 3), ["los3"] = new(-5, 3, 1.12f, 16), ["los5"] = new(12, 3),
        ["teb5"] = new(6, 3), ["tel2"] = new(-28, 4), ["tet3"] = new(54, 4),
        ["trp2"] = new(44, 13), ["trp4"] = new(34, 36), ["trp5"] = new(-24, 36), ["trr1"] = new(-50, 6), ["trr2"] = new(46, 7), ["trr3"] = new(16, 5), ["trr4"] = new(56, 8), ["trr5"] = new(38, 7),
        ["mel4"] = new(58, 5), ["mes3"] = new(-24, 4), ["mes4"] = new(-30, 4), ["met1"] = new(74, 4), ["met2"] = new(7, 4), ["met3"] = new(26, 4),
        // The buildings from above their gate, as a player sees them (user 2026-12-23: "Ja, alle einbauen").
        ["bk1"] = new(30, 12, 1.12f, 3), ["bk3"] = new(30, 12, 1.12f, 3), ["pd1"] = new(35, 24), ["mei5"] = new(62, 16),
        ["fac1"] = new(35, 24), ["fac3"] = new(35, 24), ["fac5"] = new(35, 24), ["fam1"] = new(35, 24), ["fam3"] = new(35, 24), ["fam4"] = new(35, 24), ["fam5"] = new(35, 24),
        ["cl1"] = new(35, 22), ["cl3"] = new(35, 22), ["ml1"] = new(35, 22), ["ml3"] = new(35, 22), ["ga1"] = new(35, 22),
        ["mn1"] = new(35, 24), ["mn3"] = new(35, 24), ["mn5"] = new(35, 24), ["sm1"] = new(35, 24), ["sm3"] = new(35, 24),
    };

    /// <summary>The way a unit is looked at: its own, or that of its kind and level.</summary>
    private static Look LookAt(string name)
    {
        var kind = name[..(name.IndexOfAny([.. "123456789"]) + 1)];
        return Looks.TryGetValue(name, out var own) || Looks.TryGetValue(kind, out own) ? own
            : Looks.Where(l => l.Key.StartsWith(kind, StringComparison.Ordinal)).Select(l => (Look?)l.Value).FirstOrDefault() ?? new Look(30, 6);
    }

    private const float Fov = 16;

    // The weapons, dark metal seen small on dark plates, stand in more light from all round (user 2026-12-24):
    // the sky itself is brighter, which metal shows more than the light it gives.
    private const float UnitAmbient = 0.42f, WeaponAmbient = 0.8f, WeaponSky = 3.2f;
    private float _ambient = UnitAmbient;
    private const int Shrink = 2, Pixels = UnitIcons.Size * Shrink;

    // The grey a colour's share is measured with, near the paints' own brightness: the shader mixes in screen values, not in light.
    private const float Grey = 0.5f;

    private SubViewport _viewport = null!;
    private Camera3D _camera = null!;
    private Godot.Environment _stage = null!;
    private readonly List<DirectionalLight3D> _lamps = [];
    private ClassicAssets _assets = null!;

    public override async void _Ready()
    {
        var failed = false;
        try
        {
            await Take();
        }
        catch (Exception e)
        {
            GD.PrintErr($"ERROR icons: {e}");
            failed = true;
        }
        GetTree().Quit(failed ? 1 : 0);
    }

    private async Task Take()
    {
        var asked = (System.Environment.GetEnvironmentVariable("MACHINES_ICONS") ?? "all").Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        Directory.CreateDirectory(UnitIcons.Folder);
        System.Environment.SetEnvironmentVariable("MACHINES_HD_MODELS", "1");
        _assets = new ClassicAssets(Paths.Root, ModelLook.Hd);
        ClassicGui.Use(_assets.GameFolder);
        BuildStage();

        var shots = new List<string>();
        // MACHINES_ICONS=weapons takes the weapons, straight from the side: a launcher's missile, any other alone off a machine that
        // carries it (user 2026-12-24).
        if (asked is ["weapons"])
        {
            _stage.AmbientLightEnergy = _ambient = WeaponAmbient;
            ((ProceduralSkyMaterial)_stage.Sky.SkyMaterial).EnergyMultiplier = WeaponSky;
            foreach (var weapon in HeroDonors.Weapons.Order(StringComparer.Ordinal))
            {
                var round = ProjectileViews.RoundOf(weapon) is { } model && _assets.EffectMesh(model) is { } mesh ? new MeshInstance3D { Mesh = mesh } : null;
                var donor = (HeroDonors.For(weapon, Mounting.Right) ?? HeroDonors.For(weapon, Mounting.Left) ?? HeroDonors.For(weapon, Mounting.Top))!;
                if (await Photograph(donor.Model, new Look(90, 0, 1, 1), mount: donor.Mount, round: round) is not { } taken)
                {
                    GD.PrintErr($"ERROR icons: no HD model for {weapon} ({donor.Model})");
                    continue;
                }
                taken.Save(UnitIcons.OfWeapon(weapon));
                shots.Add(UnitIcons.OfWeapon(weapon));
            }
        }
        else
        foreach (var file in Directory.EnumerateFiles(Path.Combine(Paths.Classic, "built", "models", "red"), "*.json").Order(StringComparer.Ordinal))
        {
            var id = Path.GetFileNameWithoutExtension(file);
            // Wired's own shapes of a machine go by the same name; the original's shape is the unit's icon.
            if (id.EndsWith("_WIRED", StringComparison.Ordinal) || asked is not ["all"] && !asked.Any(a => id.Contains(a, StringComparison.OrdinalIgnoreCase))
                || !File.ReadAllText(file).Contains("\"lack\":", StringComparison.Ordinal))
                continue;
            var name = NameOf(id);
            // MACHINES_ICONS_KEEP=1 only draws the sheet, of the pictures there are.
            if (System.Environment.GetEnvironmentVariable("MACHINES_ICONS_KEEP") == "1")
            {
                shots.Add(name);
                continue;
            }
            if (await Photograph(id, LookAt(name)) is not { } taken)
            {
                GD.PrintErr($"ERROR icons: no HD model {id}");
                continue;
            }
            taken.Save(name);
            // A building has walls of its race, a machine may carry its race's emblem.
            var building = BuildingColours.PartOf(File.ReadAllText(file)) is not null;
            if (building || Emblems.On(id))
                foreach (var race in new[] { Race.Blue, Race.Green, Race.Yellow })
                    if (await Photograph(id, LookAt(name), race, building) is { } own)
                        own.Save(UnitIcons.OfRace(name, race));
            shots.Add(name);
        }
        GD.Print($"icons: {shots.Count} taken");
        if (System.Environment.GetEnvironmentVariable("MACHINES_ICONS_SHEET") is { Length: > 0 } sheet)
            await Sheet(shots, sheet);
    }

    /// <summary>The name of the original's bitmap of a model: AGGRESSOR_1_GRUNT_R_BOLTER is type, level, subtype, weapons.</summary>
    private static string NameOf(string id)
    {
        var words = id.Split('_');
        var level = Array.FindIndex(words, w => w.Length == 1 && char.IsDigit(w[0]));
        var type = string.Join('_', words[..level]);
        var rest = words[(level + 1)..];
        // The subtypes of two words.
        var subLength = rest is ["LAB" or "TECH" or "BRAIN", ..] ? 2 : Math.Min(1, rest.Length);
        var sub = subLength == 0 ? null : string.Join('_', rest[..subLength]);
        var combo = rest.Length > subLength ? string.Join('_', rest[subLength..]) : null;
        var prefix = ClassicPanel.MachinePrefix(type, sub) is var machine and not "bad" ? machine : ClassicPanel.ConstructionPrefix(type, sub);
        return $"{prefix}{words[level]}{ClassicPanel.WeaponSuffix(combo)}";
    }

    private void BuildStage()
    {
        _viewport = new SubViewport
        {
            OwnWorld3D = true,
            TransparentBg = true,
            UseHdr2D = true,
            Msaa3D = Viewport.Msaa.Msaa4X,
            Size = new Vector2I(Pixels, Pixels),
            RenderTargetUpdateMode = SubViewport.UpdateMode.Always,
        };
        AddChild(_viewport);
        _camera = new Camera3D { Fov = Fov, Near = 0.05f, Far = 800, Current = true };
        _viewport.AddChild(_camera);
        // No tint in any light, no tone curve and nothing that spreads: only so do the shares add up.
        _viewport.AddChild(new WorldEnvironment
        {
            Environment = _stage = new Godot.Environment
            {
                BackgroundMode = Godot.Environment.BGMode.ClearColor,
                Sky = new Sky
                {
                    SkyMaterial = new ProceduralSkyMaterial
                    {
                        SkyTopColor = new Color(0.8f, 0.8f, 0.8f),
                        SkyHorizonColor = new Color(0.95f, 0.95f, 0.95f),
                        GroundHorizonColor = new Color(0.6f, 0.6f, 0.6f),
                        GroundBottomColor = new Color(0.25f, 0.25f, 0.25f),
                    },
                },
                AmbientLightSource = Godot.Environment.AmbientSource.Sky,
                AmbientLightEnergy = _ambient,
                ReflectedLightSource = Godot.Environment.ReflectionSource.Sky,
                TonemapMode = Godot.Environment.ToneMapper.Linear,
            },
        });
        // A key light from the front left and above with the shadows, a weak one from the right, and one from behind for a bright edge.
        foreach (var (azimuth, elevation, energy, shadow) in new[] { (65f, 48f, 1.15f, true), (-60f, 15f, 0.3f, false), (190f, 40f, 1.0f, false) })
        {
            var from = Towards(azimuth, elevation);
            var lamp = new DirectionalLight3D
            {
                Transform = new Transform3D(Basis.LookingAt(-from, Vector3.Up), from * 50),
                LightEnergy = energy,
                ShadowEnabled = shadow,
                ShadowBlur = 1.5f,
                DirectionalShadowMaxDistance = 300,
            };
            _viewport.AddChild(lamp);
            _lamps.Add(lamp);
        }
    }

    private static Vector3 Towards(float azimuth, float elevation)
    {
        var (a, e) = (Mathf.DegToRad(azimuth), Mathf.DegToRad(elevation));
        return new Vector3(Mathf.Cos(a) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Sin(a) * Mathf.Cos(e));
    }

    private async Task Frames(int count)
    {
        for (var i = 0; i < count; i++)
            await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
    }

    private async Task<UnitIcons.Taken?> Photograph(string id, Look look, Race race = Race.Red, bool building = false, Mounting? mount = null, Node3D? round = null)
    {
        if (round is not null)
            _viewport.AddChild(round);
        if ((round ?? Stand(id, race, mount)) is not { } view)
            return null;
        if (round is null && !LackShader.Paints(view))
            GD.PrintErr($"ERROR icons: {id} has no paint that can be mixed");
        await Frames(2);
        var box = Showroom.Bounds(view);
        var towards = Towards(look.Azimuth, look.Elevation);
        var tan = Mathf.Tan(Mathf.DegToRad(Fov / 2));
        var (middle, away) = (box.GetCenter(), box.Size.Length() / 2 / tan * 1.1f);
        void Aim()
        {
            _camera.Position = middle + towards * away;
            _camera.LookAt(middle, Vector3.Up);
        }
        // A round's box can be smaller than its model: it is looked at from further off first.
        var steps = round is null ? 1 : 2;
        if (round is not null)
            away *= 4;
        Aim();
        // What it really fills of the picture says how near the camera may go.
        for (var step = 0; step < steps; step++)
        {
            await Frames(3);
            var (left, right, top, bottom) = Filled(UnitIcons.Light(_viewport, Shrink), look.Least);
            var metres = 2 * away * tan / UnitIcons.Size;
            var extent = Math.Max(right - left, bottom - top) / (UnitIcons.Size * 0.93f) / look.Near;
            // Nearer than whole, the head and the weapons stay in the picture and the feet go.
            var over = Math.Max(0, bottom - top - extent * UnitIcons.Size * 0.93f);
            var x = (left + right) / 2 - UnitIcons.Size / 2f;
            var y = (top + bottom - over) / 2 - UnitIcons.Size / 2f;
            middle += _camera.Basis.X * (x * metres) - _camera.Basis.Y * (y * metres);
            away *= extent;
            Aim();
        }

        async Task<float[]> With(Color? main, Color second, Color metal, Color? energy)
        {
            LackShader.Paint(view, main, second, metal, 1, energy);
            await Frames(3);
            return UnitIcons.Light(_viewport, Shrink);
        }

        var (none, grey) = (Colors.Black, new Color(Grey, Grey, Grey));
        // The walls of a race's own building are no colour of its machines: they stay in what never changes.
        var picked = race == Race.Red || !building;
        Color? wall = picked ? none : null;
        var still = await With(wall, none, none, none);
        var parts = new[]
        {
            (Light: await With(picked ? grey : wall, none, none, none), Of: grey), (Light: await With(wall, grey, none, none), Of: grey),
            (Light: await With(wall, none, grey, none), Of: grey), (Light: await With(wall, none, none, Colors.White), Of: Colors.White),
        };
        var shares = new float[still.Length];
        for (var i = 0; i < still.Length; i += 4)
            for (var p = 0; p < 4; p++)
                shares[i + p] = Math.Max(0, (parts[p].Light[i] + parts[p].Light[i + 1] + parts[p].Light[i + 2] - still[i] - still[i + 1] - still[i + 2]) / 3 / parts[p].Of.SrgbToLinear().R);

        // With every light out, only what shines by itself is left.
        foreach (var lamp in _lamps)
            lamp.Visible = false;
        (_stage.AmbientLightEnergy, _stage.ReflectedLightSource) = (0, Godot.Environment.ReflectionSource.Disabled);
        var shining = await With(none, none, none, none);
        var charged = await With(none, none, none, Colors.White);
        for (var i = 0; i < shining.Length; i += 4)
            shining[i + 3] = Math.Max(0, (charged[i] + charged[i + 1] + charged[i + 2] - shining[i] - shining[i + 1] - shining[i + 2]) / 3);
        foreach (var lamp in _lamps)
            lamp.Visible = true;
        (_stage.AmbientLightEnergy, _stage.ReflectedLightSource) = (_ambient, Godot.Environment.ReflectionSource.Sky);

        // A glow drawn as a square of light counts only as far as it shines, or its dark corners stand round it.
        if (mount is not null && Glows(view) is { Count: > 0 } glows)
        {
            var nothing = new StandardMaterial3D { Transparency = BaseMaterial3D.TransparencyEnum.AlphaScissor, AlphaScissorThreshold = 1, AlbedoColor = Colors.Transparent };
            foreach (var (mesh, surface) in glows)
                mesh.SetSurfaceOverrideMaterial(surface, nothing);
            await Frames(3);
            var solid = UnitIcons.Light(_viewport, Shrink);
            for (var i = 0; i < still.Length; i += 4)
                still[i + 3] = Math.Max(solid[i + 3], Mathf.Clamp(1.2f * Math.Max(still[i], Math.Max(still[i + 1], still[i + 2])) - 0.04f, 0, 1));
        }

        view.QueueFree();

        await Frames(1);
        return new UnitIcons.Taken(shares, still, UnitIcons.Halo(shining));
    }

    /// <summary>Stands a model on the stage, or only the weapon on one of its mountings; null when there is none.</summary>
    private Node3D? Stand(string id, Race race, Mounting? mount)
    {
        if (_assets.RigFor(id, race) is not { } rig)
            return null;
        var view = RigView.Create(rig);
        _viewport.AddChild(view);
        // It must stand quite still, or the shares do not lie on each other.
        view.ProcessMode = ProcessModeEnum.Disabled;
        // A silo stands open with its missile up, as on the original's icon.
        view.Dome(true);
        view.Animate(0.016f, 0, 0, 0, 0);
        // The pads before a building's gates only make it small in its picture.
        for (var i = 0; i < rig.Nodes.Length; i++)
            if (PadPrint.IsPad(rig.Nodes[i].Name) && view.FindChild($"Part{i}", true, false) is Node3D pad)
                pad.Visible = false;
        if (mount is { } side && !Alone(view, rig, side))
        {
            view.QueueFree();
            return null;
        }
        return view;
    }

    /// <summary>The surfaces that only add light to what is behind them.</summary>
    private static List<(MeshInstance3D Mesh, int Surface)> Glows(Node view) =>
        [.. from mesh in view.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>()
            where mesh.IsVisibleInTree() && mesh.Mesh is not null
            from surface in Enumerable.Range(0, mesh.Mesh.GetSurfaceCount())
            where mesh.GetActiveMaterial(surface) is ShaderMaterial { Shader.Code: { } code } && code.Contains("blend_add", StringComparison.Ordinal)
            select (mesh, surface)];

    /// <summary>Leaves only the weapon on a mounting to be seen; false when there is none.</summary>
    private static bool Alone(RigView view, Rig rig, Mounting side)
    {
        var mount = RigGraft.MountOf(rig.Nodes.Select(n => new RigPart(n.Parent, n.Name)).ToArray(), side);
        if (mount < 0)
            return false;
        for (var i = 0; i < rig.Nodes.Length; i++)
        {
            var under = false;
            for (var at = i; at >= 0 && !under; at = rig.Nodes[at].Parent)
                under = at == mount;
            // A part's own mesh and lights go, not the parts that hang on it.
            if (!under && view.FindChild($"Part{i}", true, false) is { } part)
                foreach (var child in part.GetChildren().OfType<Node3D>())
                    if (!child.Name.ToString().StartsWith("Part", StringComparison.Ordinal))
                        child.Visible = false;
        }
        return true;
    }

    private static (float Left, float Right, float Top, float Bottom) Filled(float[] light, int least)
    {
        // A row or column counts with this many pixels in it, so that antennas alone do not make the machine small.
        var (rows, columns) = (new int[UnitIcons.Size], new int[UnitIcons.Size]);
        for (var y = 0; y < UnitIcons.Size; y++)
            for (var x = 0; x < UnitIcons.Size; x++)
                if (light[(y * UnitIcons.Size + x) * 4 + 3] > 0.3f)
                    (rows[y], columns[x]) = (rows[y] + 1, columns[x] + 1);
        var (left, right) = (Array.FindIndex(columns, n => n >= least), Array.FindLastIndex(columns, n => n >= least) + 1);
        var (top, bottom) = (Array.FindIndex(rows, n => n >= least), Array.FindLastIndex(rows, n => n >= least) + 1);
        return right > left ? (left, right, top, bottom) : (0, UnitIcons.Size, 0, UnitIcons.Size);
    }

    // ---- sheets -----------------------------------------------------------------------------------

    /// <summary>The picture of a page of controls.</summary>
    private async Task Save(Control page, Vector2I size, string file)
    {
        var paper = new SubViewport { Size = size, RenderTargetUpdateMode = SubViewport.UpdateMode.Always, Disable3D = true };
        AddChild(paper);
        paper.AddChild(new ColorRect { Color = new Color(0.12f, 0.125f, 0.135f), Size = size });
        paper.AddChild(page);
        await Frames(3);
        paper.GetTexture().GetImage().SavePng(file);
        paper.QueueFree();
    }

    private static void Text(Control page, string text, float x, float y, int size = 18, float width = 0)
    {
        var label = new Label { Text = text, Position = new Vector2(x, y), CustomMinimumSize = new Vector2(width, 0) };
        if (width > 0)
            label.AutowrapMode = TextServer.AutowrapMode.WordSmart;
        label.AddThemeFontSizeOverride("font_size", size);
        page.AddChild(label);
    }

    /// <summary>A picture as large as its smallest size says, whatever its texture measures.</summary>
    private static void Put(Control page, TextureRect picture)
    {
        page.AddChild(new Sprite2D
        {
            Texture = picture.Texture, Material = picture.Material, TextureFilter = picture.TextureFilter, Centered = false,
            Position = picture.Position, Scale = picture.CustomMinimumSize / picture.Texture.GetSize(),
        });
        picture.Free();
    }

    /// <summary>Each unit: the original's icon, then the new one in every race's colours.</summary>
    private async Task Sheet(List<string> shots, string file)
    {
        const float side = 114, cell = 118, tall = 142;
        const int across = 3;
        var page = new Control();
        for (var i = 0; i < shots.Count; i++)
        {
            var name = shots[i];
            var (x, y) = (10 + i % across * (cell * 5 + 20), 10 + i / across * tall);
            Text(page, name, x, y + side - 2, 15);
            if ((ClassicGui.Bitmap($"machines/red/{name}.bmp") ?? ClassicGui.Bitmap($"construc/red/{name}.bmp")) is { } old)
                Put(page, new TextureRect { Texture = old, Position = new Vector2(x, y), CustomMinimumSize = Vector2.One * side, TextureFilter = CanvasItem.TextureFilterEnum.Linear });
            for (var r = 0; r < 4; r++)
            {
                page.AddChild(new ColorRect { Color = new Color(0.24f, 0.26f, 0.29f), Position = new Vector2(x + (r + 1) * cell, y), Size = Vector2.One * side });
                Put(page, new TextureRect
                {
                    Texture = ImageTexture.CreateFromImage(UnitIcons.Mix((UnitIcons.Own(name, (Race)r), UnitIcons.SchemeOf(name, (Race)r)))!), Position = new Vector2(x + (r + 1) * cell, y),
                    CustomMinimumSize = Vector2.One * side, TextureFilter = CanvasItem.TextureFilterEnum.LinearWithMipmaps,
                });
            }
        }
        await Save(page, new Vector2I((int)(across * (cell * 5 + 20)), (int)(20 + (shots.Count + across - 1) / across * tall)), file);
    }
}
