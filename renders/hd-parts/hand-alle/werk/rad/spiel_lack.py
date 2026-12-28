"""One-off: the race presets as measured, and ClassicAssets shows parts with lack/maske/fest through LackShader."""
R = "C:/Projekte/machines/"
f = R + "game/scripts/LackShader.cs"; t = open(f, encoding="utf8").read()
i = t.index("        [Race.Blue] = new("); j = t.index("    };", i)
t = t[:i] + '''        [Race.Blue] = new(
            new(new(0.094f, 0.192f, 0.443f), new(0.150f, 0.300f, 0.665f), new(0.255f, 0.425f, 0.830f)),
            new(new(0.500f, 0.080f, 0.070f), new(0.800f, 0.160f, 0.145f), new(0.860f, 0.300f, 0.250f)),
            Black),
        [Race.Green] = new(
            new(new(0.035f, 0.145f, 0.027f), new(0.060f, 0.235f, 0.045f), new(0.110f, 0.310f, 0.090f)),
            new(new(0.460f, 0.075f, 0.065f), new(0.740f, 0.150f, 0.140f), new(0.810f, 0.290f, 0.240f)),
            Black),
        [Race.Yellow] = new(
            new(new(0.450f, 0.384f, 0.094f), new(0.678f, 0.592f, 0.169f), new(0.850f, 0.745f, 0.250f)),
            new(new(0.045f, 0.090f, 0.230f), new(0.075f, 0.149f, 0.376f), new(0.160f, 0.250f, 0.500f)),
            Black),
''' + t[j:]
a = '            new(new(0.165f, 0.158f, 0.162f), new(0.300f, 0.295f, 0.300f), new(0.425f, 0.430f, 0.445f))),\n'
assert t.count(a) == 1; t = t.replace(a, "            Black),\n")
a = "    /// <summary>The races' colours."; assert t.count(a) == 1
t = t.replace(a, "    // The dark metal, the same in every race, as the recolouring left it.\n    private static readonly Coat Black = new(new(0.165f, 0.158f, 0.162f), new(0.300f, 0.295f, 0.300f), new(0.425f, 0.430f, 0.445f));\n\n" + a)
open(f, "w", encoding="utf8", newline="\n").write(t)

f = R + "game/scripts/ClassicAssets.cs"; raw = open(f, "rb").read(); bom = raw[:3] == b"\xef\xbb\xbf"; crlf = b"\r\n" in raw; t = raw.decode("utf-8-sig").replace("\r\n", "\n")
def one(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
one('''        if ((Models == ModelLook.Hd || MeshySet || StoryBuilt) && File.Exists(built))
            return built;
''', '''        if (Models == ModelLook.Hd || MeshySet || StoryBuilt)
        {
            // For comparing (MACHINES_HD_TRIAL=<folder>): a model of the same file name in there comes first, for every race.
            if (HdTrial is not null && Path.Combine(HdTrial, Path.GetFileName(path)) is var trial && File.Exists(trial))
                return trial;
            if (File.Exists(built))
                return built;
            // Painted by LackShader a machine needs one file, the red one: the race's colours come from the shader.
            var red = Path.Combine(_modelFolder, "..", "built", "models", "red", Path.GetFileName(path));
            if (race != Race.Red && File.Exists(red) && Mixed(red))
                return red;
        }
''')
one("    /// <summary>The file a machine or building is built from in these assets' look", '''    private static readonly string? HdTrial = System.Environment.GetEnvironmentVariable("MACHINES_HD_TRIAL") is { Length: > 0 } folder ? folder : null;

    // Whether a built model names the maps LackShader mixes its paint from, by file; read once.
    private static readonly System.Collections.Concurrent.ConcurrentDictionary<string, bool> MixedModels = new();

    private static bool Mixed(string path) => MixedModels.GetOrAdd(path, p => File.ReadAllText(p).Contains("\\"lack\\":", StringComparison.Ordinal));

    /// <summary>The file a machine or building is built from in these assets' look''')
one('out var energy) ? energy.GetSingle() : 1, occluded)', 'out var energy) ? energy.GetSingle() : 1, occluded, race)')
one("private Material MeshyMaterial(JsonElement maps, float emissionEnergy = 1, bool occluded = false)", "private Material MeshyMaterial(JsonElement maps, float emissionEnergy = 1, bool occluded = false, Race? race = null)")
one('''            ? Path.Combine(_modelFolder, "..", p.GetString() ?? "")
            : null;
        var albedo = MapPath("albedo") ?? "";
''', '''            ? OfRace(Path.Combine(_modelFolder, "..", p.GetString() ?? ""))
            : null;
        // A red model shown for another race (see ModelPath) still has painted parts, carried over from other machines: their
        // colour and glow maps have the race's version beside them.
        string OfRace(string path) => race is null or Race.Red || Path.GetFileNameWithoutExtension(path) is not ("albedo" or "emission")
            ? path
            : new[] { ".jpg", ".png" }.Select(e => Path.Combine(Path.GetDirectoryName(path)!, $"{Path.GetFileNameWithoutExtension(path)}-{race.ToString()!.ToLowerInvariant()}{e}"))
                .FirstOrDefault(File.Exists) ?? path;
        var albedo = MapPath("albedo") ?? "";
        if (MapPath("lack") is { } lack && MapPath("maske") is { } mask && MapPath("fest") is { } rest)
            return Cached(_materials, $"lack|{race ?? Race.Red}|{lack}", () => MakeLack(lack, mask, rest, MapPath, race ?? Race.Red, emissionEnergy)
                ?? MakeMeshyMaterial(albedo, MapPath, emissionEnergy, occluded));
''')
one("    private Material MakeMeshyMaterial(", '''    // The paint mixed as it is drawn; null where a map is missing, and the painted picture has to do.
    private Material? MakeLack(string lack, string mask, string rest, Func<string, string?> mapPath, Race race, float emissionEnergy)
    {
        Texture2D? Map(string key, Image.CompressSource source) => mapPath(key) is { } path ? LoadPng(path, source) : null;
        return LoadPng(lack, Image.CompressSource.Generic) is { } l && LoadPng(mask, Image.CompressSource.Generic) is { } m && LoadPng(rest, Image.CompressSource.Generic) is { } r
            ? LackShader.Make(new(l, m, r, Map("normal", Image.CompressSource.Normal), Map("orm", Image.CompressSource.Generic), Map("emission", Image.CompressSource.Srgb)),
                race, MeshyRoughness, MeshySpecular, ModelNormalScale, emissionEnergy)
            : null;
    }

    private Material MakeMeshyMaterial(''')
one('''    private Material FrontOnly(Material material) => material is not BaseMaterial3D standard ? material
''', '''    private Material FrontOnly(Material material) => material is ShaderMaterial mixed && LackShader.Is(mixed)
        ? Cached(_frontOnly, material.GetInstanceId().ToString(), () => (Material)LackShader.FrontOnly(mixed))
        : material is not BaseMaterial3D standard ? material
''')
t = t.replace("\n", "\r\n") if crlf else t
open(f, "wb").write((b"\xef\xbb\xbf" if bom else b"") + t.encode("utf8"))

f = R + "game/project.godot"; raw = open(f, "rb").read(); nl = b"\r\n" if b"\r\n" in raw else b"\n"; a = b"[rendering]" + nl + nl; assert raw.count(a) == 1
open(f, "wb").write(raw.replace(a, a + b"limits/global_shader_variables/buffer_size=262144" + nl))
