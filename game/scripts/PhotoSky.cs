using System.Runtime.InteropServices;
using Godot;

namespace Machines.Game;

/// <summary>
/// The remake's sky over the planets whose original sky is a day sky: photographed skies from Poly Haven (CC0,
/// fetched by tools/terrain-textures/fetch.sh into textures/polyhaven/sky), one for each height of the sun, blended
/// as it climbs and sinks, and tinted to the colours the original's own sky dome had at that hour (its picture times
/// its colour bands). The photographed sun is taken out of each picture, since the planet's sun stands elsewhere; a
/// soft glow is drawn round the real one. The clouds drift slowly. At night the planet's stars come out. The sky also
/// lights the scene a little (reflections and part of the ambient light). Alien skies (the moons, Gracko, the dark
/// forts, the ice planets) keep their painted pictures.
/// </summary>
public sealed class PhotoSky
{
    /// <summary>A picture, the sun's height (degrees) it was taken at, and its file name under textures/polyhaven/sky.</summary>
    private static readonly (float Elevation, string Id)[] PartlyCloudy =
    [
        (-6, "qwantani_night_puresky"), (2, "qwantani_sunset_puresky"), (15, "qwantani_late_afternoon_puresky"),
        (38, "kloofendal_38d_partly_cloudy_puresky"), (48, "kloofendal_48d_partly_cloudy_puresky"),
    ];

    private static readonly (float Elevation, string Id)[] Overcast =
    [
        (-6, "qwantani_night_puresky"), (2, "qwantani_sunset_puresky"), (14, "kloofendal_overcast_puresky"),
    ];

    /// <summary>Which planets take a photographed sky, and which: those whose original sky is blue with clouds, or grey.</summary>
    private static readonly Dictionary<string, (float Elevation, string Id)[]> Planets = new(StringComparer.OrdinalIgnoreCase)
    {
        ["m_desert"] = PartlyCloudy, ["desspy"] = PartlyCloudy, ["daynight"] = PartlyCloudy, ["desert"] = PartlyCloudy, ["wrackoede"] = PartlyCloudy, ["arena_desert"] = PartlyCloudy,
        ["hilly"] = PartlyCloudy, ["talonth8"] = PartlyCloudy, ["arena"] = PartlyCloudy, ["finger"] = PartlyCloudy, ["5o1"] = PartlyCloudy,
        ["fortmdn"] = PartlyCloudy, ["fortsdn"] = PartlyCloudy, ["home"] = PartlyCloudy, ["joust"] = PartlyCloudy, ["roller"] = PartlyCloudy,
        ["m_green"] = Overcast, ["mgreendn"] = Overcast, ["m_dales"] = Overcast, ["mdalesdn"] = Overcast,
    };

    /// <summary>How fast the clouds drift round the sky, radians a second of game time (about 2° a minute).</summary>
    private const float Drift = 0.0006f;

    /// <summary>How far round the photographed sun is taken out (degrees), and the glow drawn round the real one.</summary>
    private const float SunReach = 18;

    /// <summary>How much of the scene's ambient light comes from the sky (the rest is the original's colour tables).</summary>
    public const float AmbientShare = 0.35f;

    /// <summary>A picture ready to show, and its average colours (linear) along the horizon and overhead.</summary>
    private sealed record Picture(Texture2D Texture, Vector3 Horizon, Vector3 Top);

    private static readonly Dictionary<string, Picture?> Pictures = [];

    private static string Folder => Path.Combine(Paths.Root, "textures", "polyhaven", "sky");

    private readonly (float Elevation, Picture Picture)[] _set;
    private readonly Vector3 _domeHorizon, _domeTop;
    private int _shownA = -1, _shownB = -1;

    public ShaderMaterial Material { get; } = new() { Shader = SkyShader.Value };

    /// <summary>What stands in this sky besides the pictures, on a planet that is plainly not Earth; null on every other.</summary>
    public AlienSky? Alien { get; }

    private PhotoSky((float, Picture)[] set, Vector3 domeHorizon, Vector3 domeTop, AlienSky? alien)
    {
        (_set, _domeHorizon, _domeTop, Alien) = (set, domeHorizon, domeTop, alien);
        if (alien is null)
            return;
        // What never changes of the alien sky; the rest follows the hour (UpdateAlien).
        Material.SetShaderParameter("alien", 1f);
        Material.SetShaderParameter("zenith_tint", Godot(alien.ZenithTint));
        Material.SetShaderParameter("day_stars", alien.DayStars);
        Material.SetShaderParameter("haze_span", new Vector2(alien.Haze.Horizon, alien.Haze.Overhead));
        var giant = Godot(alien.Giant).Normalized();
        Material.SetShaderParameter("giant", new Vector4(giant.X, giant.Y, giant.Z, Mathf.DegToRad(alien.GiantRadius)));
        Material.SetShaderParameter("giant_axis", Godot(alien.GiantAxis).Normalized());
        Material.SetShaderParameter("giant_ring", new Vector2(alien.Ring.Inner, alien.Ring.Outer));
        Material.SetShaderParameter("giant_light", Godot(alien.GiantLight));
        Material.SetShaderParameter("giant_dark", Godot(alien.GiantDark));
        Material.SetShaderParameter("giant_poles", Godot(alien.GiantPoles));
        Material.SetShaderParameter("ring_colour", Godot(alien.RingColour));
        Material.SetShaderParameter("moon_colours", alien.Moons.Take(AlienSky.MostMoons).Select(m => Godot(m.Colour)).ToArray());
        Material.SetShaderParameter("companion_colour", Godot(alien.CompanionColour));
        if (alien.Debris is { } track)
        {
            var (down, top) = (Godot(track.Down).Normalized(), Godot(track.Top).Normalized());
            Material.SetShaderParameter("debris_down", down);
            Material.SetShaderParameter("debris_axis", down.Cross(top).Normalized());
            Material.SetShaderParameter("debris", 1f);
        }
    }

    private static Vector3 Godot(System.Numerics.Vector3 v) => new(v.X, v.Y, v.Z);

    /// <summary>How fast the giant turns under its bands, radians a second: once round in some forty minutes.</summary>
    private const float GiantSpin = 0.0026f;

    /// <summary>
    /// The alien sky's moving parts at a time of the world's own clock (the sky's hour may stand still, as in the
    /// story's first act; the moons and the wreckage go on): the moons, the second sun beside the sun, the giant's
    /// turning, the wreckage's drift and the piece that burns up just now.
    /// </summary>
    private void UpdateAlien(AlienSky alien, Vector3 towardsSun, float worldTime)
    {
        var moons = new Vector4[AlienSky.MostMoons];
        for (var i = 0; i < moons.Length && i < alien.Moons.Count; i++)
        {
            var at = AlienSky.MoonAt(alien.Moons[i], worldTime);
            moons[i] = new Vector4(at.X, at.Y, at.Z, Mathf.DegToRad(alien.Moons[i].Radius));
        }
        Material.SetShaderParameter("moons", moons);
        var second = alien.CompanionAway > 0 ? Godot(alien.CompanionAt(new System.Numerics.Vector3(towardsSun.X, towardsSun.Y, towardsSun.Z))) : Vector3.Up;
        // It sets with the sun: gone a little below the horizon.
        var shines = alien.CompanionAway > 0 ? Mathf.Clamp((second.Y + 0.06f) / 0.06f, 0, 1) : 0;
        Material.SetShaderParameter("companion", new Vector4(second.X, second.Y, second.Z, shines));
        Material.SetShaderParameter("giant_spin", worldTime * GiantSpin);
        Material.SetShaderParameter("debris_turn", Mathf.DegToRad(alien.DebrisDrift) * worldTime);
        Material.SetShaderParameter("flicker", worldTime % 600);
        var piece = alien.MeteorAt(worldTime);
        Material.SetShaderParameter("meteor", piece?.Glow ?? 0f);
        if (piece is { } burning)
        {
            Material.SetShaderParameter("meteor_head", Godot(burning.Head));
            Material.SetShaderParameter("meteor_tail", Godot(burning.Tail));
        }
    }

    /// <summary>
    /// The photographed sky for a planet whose sun climbs between the given heights, tinted to its original dome
    /// picture; null for planets that keep their own sky, or when the pictures have not been fetched.
    /// </summary>
    public static PhotoSky? For(string planet, float lowest, float highest, Texture2D? dome, AlienSky? alien = null)
    {
        if (!Planets.TryGetValue(planet, out var set) || dome?.GetImage() is not { } domeImage)
            return null;
        // Only the pictures the sun's heights reach, and the one on either side to blend with.
        var first = Math.Max(0, Array.FindLastIndex(set, s => s.Elevation <= lowest));
        var last = Array.FindIndex(set, s => s.Elevation >= highest) is var found and >= 0 ? found : set.Length - 1;
        var needed = set[first..(last + 1)];
        var pictures = new Picture?[needed.Length];
        Parallel.For(0, needed.Length, i => pictures[i] = Load(needed[i].Id));
        if (pictures.Any(p => p is null))
            return null;
        var (domeHorizon, domeTop) = DomeColours(domeImage);
        return new PhotoSky([.. needed.Select((s, i) => (s.Elevation, pictures[i]!))], domeHorizon, domeTop, alien);
    }

    /// <summary>
    /// Shows the sky for the sun's height: the two pictures either side of it, blended, each tinted so that its
    /// horizon and overhead take the colours the original's dome has now (its picture's colours times the bands').
    /// </summary>
    public void Update(float elevation, Color horizonBand, Color topBand, Vector3 towardsSun, Color sunColour, bool sunDisc,
        float stars, float time, float worldTime)
    {
        var b = Array.FindIndex(_set, s => s.Elevation > elevation);
        var (ia, ib) = b < 0 ? (_set.Length - 1, _set.Length - 1) : b == 0 ? (0, 0) : (b - 1, b);
        var blend = ia == ib ? 0 : Mathf.SmoothStep(0, 1, (elevation - _set[ia].Elevation) / (_set[ib].Elevation - _set[ia].Elevation));
        if (ia != _shownA || ib != _shownB)
        {
            (_shownA, _shownB) = (ia, ib);
            Material.SetShaderParameter("sky_a", _set[ia].Picture.Texture);
            Material.SetShaderParameter("sky_b", _set[ib].Picture.Texture);
        }
        // What the original's dome shows now, in linear light.
        var horizon = Linear(new Vector3(_domeHorizon.X * horizonBand.R, _domeHorizon.Y * horizonBand.G, _domeHorizon.Z * horizonBand.B));
        var top = Linear(new Vector3(_domeTop.X * topBand.R, _domeTop.Y * topBand.G, _domeTop.Z * topBand.B));
        Material.SetShaderParameter("blend", blend);
        Material.SetShaderParameter("horizon_gain_a", Gain(horizon, _set[ia].Picture.Horizon));
        Material.SetShaderParameter("top_gain_a", Gain(top, _set[ia].Picture.Top));
        Material.SetShaderParameter("horizon_gain_b", Gain(horizon, _set[ib].Picture.Horizon));
        Material.SetShaderParameter("top_gain_b", Gain(top, _set[ib].Picture.Top));
        Material.SetShaderParameter("turn", time * Drift);
        Material.SetShaderParameter("sun_direction", towardsSun);
        Material.SetShaderParameter("sun_colour", new Vector3(sunColour.R, sunColour.G, sunColour.B) * (elevation > -2 ? 1 : 0));
        Material.SetShaderParameter("sun_disc", sunDisc ? 1f : 0f);
        Material.SetShaderParameter("stars_alpha", stars);
        if (Alien is not null)
            UpdateAlien(Alien, towardsSun, worldTime);
    }

    public void SetStars(Texture2D stars) => Material.SetShaderParameter("stars", stars);

    /// <summary>
    /// How much of the ground's colour, the air's, lies over the whole of an earthly sky. The sky does this itself rather than the
    /// engine's fog, so that the fog on the far land can take the sky's colour as it is seen (Environment.FogAerialPerspective).
    /// </summary>
    public void SetAir(float share) => Material.SetShaderParameter("air", share);

    public void SetGround(Color ground) => Material.SetShaderParameter("ground", new Vector3(ground.R, ground.G, ground.B));

    private static Vector3 Gain(Vector3 target, Vector3 picture) =>
        new Vector3(target.X / Mathf.Max(picture.X, 1e-4f), target.Y / Mathf.Max(picture.Y, 1e-4f), target.Z / Mathf.Max(picture.Z, 1e-4f)).Clamp(Vector3.One * 0.005f, Vector3.One * 12);

    private static Vector3 Linear(Vector3 srgb)
    {
        static float L(float s) => s <= 0.04045f ? s / 12.92f : Mathf.Pow((s + 0.055f) / 1.055f, 2.4f);
        return new Vector3(L(Mathf.Clamp(srgb.X, 0, 1)), L(Mathf.Clamp(srgb.Y, 0, 1)), L(Mathf.Clamp(srgb.Z, 0, 1)));
    }

    /// <summary>The original dome picture's average colours (as stored, sRGB): its sky just above the horizon, and its top.</summary>
    private static (Vector3 Horizon, Vector3 Top) DomeColours(Image source)
    {
        var image = (Image)source.Duplicate();
        if (image.IsCompressed())
            image.Decompress();
        image.ClearMipmaps();
        image.Convert(Image.Format.Rgb8);
        image.Resize(32, 32, Image.Interpolation.Bilinear);
        Vector3 Average(int fromRow, int toRow)
        {
            var sum = Vector3.Zero;
            for (var y = fromRow; y < toRow; y++)
                for (var x = 0; x < 32; x++)
                {
                    var c = image.GetPixel(x, y);
                    sum += new Vector3(c.R, c.G, c.B);
                }
            return sum / ((toRow - fromRow) * 32);
        }
        // The pictures put the horizon about two thirds down (hills and ground below it): the sky just above it, and the top.
        return (Average(13, 18), Average(0, 9));
    }

    /// <summary>
    /// A picture from its HDR file, its photographed sun taken out (and the brightest of its glow held down), with its
    /// average colours along the horizon (0–10° up) and overhead (50° and higher). Loaded once.
    /// </summary>
    private static Picture? Load(string id)
    {
        lock (Pictures)
            if (Pictures.TryGetValue(id, out var cached))
                return cached;
        var path = Path.Combine(Folder, id + ".hdr");
        Picture? picture = null;
        if (File.Exists(path) && Image.LoadFromFile(path) is { } image && !image.IsEmpty())
        {
            image.Convert(Image.Format.Rgbf);
            var (width, height) = (image.GetWidth(), image.GetHeight());
            var bytes = image.GetData();
            var pixels = MemoryMarshal.Cast<byte, float>(bytes.AsSpan()).ToArray();
            TakeOutSun(pixels, width, height);
            var horizon = Average(pixels, width, height, 0, 10);
            var top = Average(pixels, width, height, 50, 90);
            MemoryMarshal.Cast<float, byte>(pixels.AsSpan()).CopyTo(bytes);
            var shown = Image.CreateFromData(width, height, false, Image.Format.Rgbf, bytes);
            shown.Convert(Image.Format.Rgbe9995);
            picture = new Picture(ImageTexture.CreateFromImage(shown), horizon, top);
        }
        lock (Pictures)
            Pictures[id] = picture;
        return picture;
    }

    /// <summary>The direction a pixel of an equirectangular picture looks (y up), as the sky shader reads them.</summary>
    private static Vector3 Direction(float x, float y, int width, int height)
    {
        var azimuth = (x / width - 0.5f) * Mathf.Tau;
        var polar = y / height * Mathf.Pi;
        return new Vector3(Mathf.Sin(polar) * Mathf.Sin(azimuth), Mathf.Cos(polar), -Mathf.Sin(polar) * Mathf.Cos(azimuth));
    }

    private static float Luminance(float[] p, int i) => 0.2126f * p[i] + 0.7152f * p[i + 1] + 0.0722f * p[i + 2];

    /// <summary>
    /// Finds the photographed sun (the brightest point, if far brighter than the sky) and holds everything within
    /// <see cref="SunReach"/> of it to the brightness of the sky around, a little more towards the edge.
    /// </summary>
    private static void TakeOutSun(float[] pixels, int width, int height)
    {
        var (brightest, at, sum) = (0f, 0, 0.0);
        for (var y = 0; y < height / 2; y++)
            for (var x = 0; x < width; x++)
            {
                var i = (y * width + x) * 3;
                var l = Luminance(pixels, i);
                sum += l;
                if (l > brightest)
                    (brightest, at) = (l, y * width + x);
            }
        var average = (float)(sum / (width * height / 2));
        if (brightest < average * 25)
            return;
        var sun = Direction(at % width + 0.5f, at / width + 0.5f, width, height);
        var reach = Mathf.Cos(Mathf.DegToRad(SunReach));
        var ringFrom = Mathf.Cos(Mathf.DegToRad(SunReach + 4));
        // Only rows near the sun's height can lie within reach of it.
        var sunRow = at / width;
        var rows = (int)Mathf.Ceil((SunReach + 4) / 180f * height) + 1;
        var (top, bottom) = (Math.Max(0, sunRow - rows), Math.Min(height, sunRow + rows + 1));
        // The sky in a ring round the reach: how bright it is.
        var (ring, count) = (0.0, 0);
        for (var y = top; y < bottom; y++)
            for (var x = 0; x < width; x++)
            {
                var c = Direction(x + 0.5f, y + 0.5f, width, height).Dot(sun);
                if (c < reach && c >= ringFrom)
                {
                    ring += Luminance(pixels, (y * width + x) * 3);
                    count++;
                }
            }
        var ringLight = count > 0 ? (float)(ring / count) : average;
        Parallel.For(top, bottom, y =>
        {
            for (var x = 0; x < width; x++)
            {
                var c = Direction(x + 0.5f, y + 0.5f, width, height).Dot(sun);
                if (c < reach)
                    continue;
                var angle = Mathf.RadToDeg(Mathf.Acos(Mathf.Clamp(c, -1, 1)));
                var cap = ringLight * Mathf.Lerp(1.05f, 1.6f, angle / SunReach);
                var i = (y * width + x) * 3;
                var l = Luminance(pixels, i);
                if (l > cap)
                {
                    var scale = cap / l;
                    (pixels[i], pixels[i + 1], pixels[i + 2]) = (pixels[i] * scale, pixels[i + 1] * scale, pixels[i + 2] * scale);
                }
            }
        });
    }

    /// <summary>The average colour of the picture between two heights above the horizon (degrees).</summary>
    private static Vector3 Average(float[] pixels, int width, int height, float lowest, float highest)
    {
        var (from, to) = ((int)(height * (0.5f - highest / 180)), (int)(height * (0.5f - lowest / 180)));
        var sum = Vector3.Zero;
        var count = 0;
        for (var y = Math.Max(0, from); y < Math.Min(height, to); y++)
            for (var x = 0; x < width; x += 4)
            {
                var i = (y * width + x) * 3;
                sum += new Vector3(pixels[i], pixels[i + 1], pixels[i + 2]);
                count++;
            }
        return count > 0 ? sum / count : Vector3.One;
    }

    /// <summary>
    /// The shader code of a ringed gas giant seen from far away, for a sky shader (this one, and the space stage's, where
    /// the story's films show the same giant from orbit): its uniforms, and <c>giant_seen</c>.
    /// </summary>
    internal const string GiantCode = """
        uniform vec4 giant = vec4(0.0, 1.0, 0.0, 0.0);
        uniform vec3 giant_axis = vec3(0.0, 1.0, 0.0);
        uniform vec2 giant_ring = vec2(1.3, 2.3);
        uniform vec3 giant_light = vec3(1.0);
        uniform vec3 giant_dark = vec3(0.5);
        uniform vec3 giant_poles = vec3(0.5);
        uniform vec3 ring_colour = vec3(1.0);
        uniform float giant_spin = 0.0;

        float hash(vec2 p) {
            return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
        }

        float noise(vec2 p) {
            vec2 i = floor(p);
            vec2 f = fract(p);
            f = f * f * (3.0 - 2.0 * f);
            return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
        }

        // A ball far away (its direction, and its radius in radians): the normal of its face towards the viewer,
        // and how much of the pixel it covers; nothing beside it.
        vec4 ball(vec3 d, vec4 body) {
            float c = dot(d, body.xyz);
            float s = sin(body.w);
            vec3 off = (d - body.xyz * c) / s;
            float r2 = dot(off, off);
            if (c <= 0.0 || r2 >= 1.0)
                return vec4(0.0);
            return vec4(off - body.xyz * sqrt(1.0 - r2), smoothstep(1.0, 1.0 - min(0.001 / s, 0.5), sqrt(r2)));
        }

        // How much the giant's ring holds back at a distance from its middle (in the giant's radii): lanes and a gap.
        float ring_at(float r) {
            float span = (r - giant_ring.x) / (giant_ring.y - giant_ring.x);
            float a = smoothstep(0.0, 0.05, span) * smoothstep(1.0, 0.96, span);
            a *= 0.55 + 0.3 * sin(span * 31.0) * sin(span * 7.0 + 1.0) + 0.15 * sin(span * 83.0);
            a *= 1.0 - 0.9 * smoothstep(0.035, 0.01, abs(span - 0.63));
            return clamp(a, 0.0, 1.0);
        }

        // The giant and its ring in a direction, lit from the sun's: bands round its axis, in the shadow of its ring, the
        // ring before it or beside it and dark in the giant's shadow. What it shows (rgb), and how much of what lies behind
        // it it hides (a).
        vec4 giant_seen(vec3 d, vec3 sun) {
            if (giant.w <= 0.0 || dot(d, giant.xyz) <= 0.5)
                return vec4(0.0);
            vec3 space = vec3(0.0);
            float hidden = 0.0;
            float c = dot(d, giant.xyz);
            vec3 p = (d - giant.xyz * c) / sin(giant.w);
            vec4 face = ball(d, giant);
            if (face.w > 0.0) {
                vec3 n = face.xyz;
                float lat = dot(n, giant_axis);
                vec3 e1 = normalize(cross(giant_axis, vec3(0.31, 0.17, 0.93)));
                vec3 e2 = cross(giant_axis, e1);
                vec2 round = vec2(dot(n, e1) * cos(giant_spin) - dot(n, e2) * sin(giant_spin), dot(n, e1) * sin(giant_spin) + dot(n, e2) * cos(giant_spin));
                float swirl = noise(vec2(round.x * 5.0 + lat * 2.0, lat * 18.0)) + 0.5 * noise(vec2(round.y * 11.0, lat * 41.0)) - 0.75;
                float v = lat * 8.0 + swirl * 0.7;
                vec3 face_colour = mix(giant_dark, giant_light, 0.5 + 0.5 * sin(v * PI));
                face_colour = mix(face_colour, giant_light, 0.25 * (0.5 + 0.5 * sin(v * 7.3 + 1.7)));
                face_colour = mix(face_colour, giant_poles, smoothstep(0.45, 0.95, abs(lat)));
                float lit = pow(max(dot(n, sun), 0.0), 0.7);
                float towards = dot(sun, giant_axis);
                if (abs(towards) > 0.001) {
                    float reach = -lat / towards;
                    if (reach > 0.0)
                        lit *= 1.0 - 0.75 * ring_at(length(n + sun * reach));
                }
                // Its own air: the rim is dimmer.
                lit *= 0.55 + 0.45 * max(-dot(n, giant.xyz), 0.0);
                space = face_colour * lit * face.w;
                hidden = face.w;
            }
            // The ring, in the plane across the axis: before the giant, or beside it; in the giant's shadow dark.
            float across = dot(giant.xyz, giant_axis);
            if (abs(across) > 0.02) {
                float depth = -dot(p, giant_axis) / across;
                vec3 q = p + giant.xyz * depth;
                float ring = ring_at(length(q));
                if (depth > 0.0)
                    ring *= 1.0 - face.w;
                float along = dot(q, sun);
                float shade = along < 0.0 ? smoothstep(1.03, 0.94, length(q - sun * along)) : 0.0;
                space = mix(space, ring_colour * (0.85 - 0.8 * shade), ring);
                hidden = max(hidden, ring * 0.8);
            }
            return vec4(space, hidden);
        }

        """;

    /// <summary>
    /// The two pictures blended and tinted (towards the overhead tint as the view rises), turned by the drift; a glow
    /// round the sun, its disc when it has no picture of its own, stars at night, and the ground's colour below the
    /// horizon. The pictures' directions match <see cref="Direction"/>.
    /// </summary>
    private static readonly Lazy<Shader> SkyShader = new(() => new Shader
    {
        Code = """
            shader_type sky;
            uniform sampler2D sky_a : filter_linear, repeat_enable;
            uniform sampler2D sky_b : filter_linear, repeat_enable;
            uniform float blend = 0.0;
            uniform vec3 horizon_gain_a = vec3(1.0);
            uniform vec3 top_gain_a = vec3(1.0);
            uniform vec3 horizon_gain_b = vec3(1.0);
            uniform vec3 top_gain_b = vec3(1.0);
            uniform float turn = 0.0;
            uniform vec3 sun_direction = vec3(0.0, 1.0, 0.0);
            uniform vec3 sun_colour = vec3(1.0);
            uniform float sun_disc = 0.0;
            uniform sampler2D stars : source_color, filter_linear;
            uniform float stars_alpha = 0.0;
            uniform vec3 ground = vec3(0.3);
            // How much of the air's colour (the ground's, the fog's) lies over the whole sky.
            uniform float air = 0.0;
            // The alien sky (AlienSky): thin air, a ringed giant, moons, a second sun and wreckage in orbit.
            uniform float alien = 0.0;
            uniform vec3 zenith_tint = vec3(1.0);
            uniform float day_stars = 0.0;
            uniform vec2 haze_span = vec2(0.6, 0.6);
            uniform vec4 moons[3];
            uniform vec3 moon_colours[3];
            uniform vec4 companion = vec4(0.0, 1.0, 0.0, 0.0);
            uniform vec3 companion_colour = vec3(1.0);
            uniform vec3 debris_down = vec3(1.0, 0.0, 0.0);
            uniform vec3 debris_axis = vec3(0.0, 0.0, 1.0);
            uniform float debris = 0.0;
            uniform float debris_turn = 0.0;
            uniform float flicker = 0.0;
            uniform vec3 meteor_head = vec3(0.0, 1.0, 0.0);
            uniform vec3 meteor_tail = vec3(0.0, 1.0, 0.0);
            uniform float meteor = 0.0;

            """ + GiantCode + """
            void sky() {
                vec3 d = EYEDIR;
                float polar = acos(clamp(d.y, -1.0, 1.0)) / PI;
                float azimuth = atan(d.x, -d.z);
                // Below the horizon the sky just above it goes on, for the far land fades into what stands behind it there.
                vec2 uv = vec2(fract((azimuth + turn) / TAU + 0.5), alien > 0.0 ? polar : min(polar, 0.49));
                float up = smoothstep(0.08, 0.8, d.y);
                vec3 raw_a = texture(sky_a, uv).rgb;
                vec3 raw_b = texture(sky_b, uv).rgb;
                vec3 a = raw_a * mix(horizon_gain_a, top_gain_a, up);
                vec3 b = raw_b * mix(horizon_gain_b, top_gain_b, up);
                vec3 colour = mix(a, b, blend);
                vec3 sun = normalize(sun_direction);
                float star_light = stars_alpha;
                float brightest = 0.0;
                float hidden = 0.0;
                float clear = 1.0;
                if (alien > 0.0) {
                    // Where the picture is open sky and not cloud: clouds are grey, the open sky has a colour.
                    vec3 raw = mix(raw_a, raw_b, blend);
                    float most = max(raw.r, max(raw.g, raw.b));
                    float cloud = 1.0 - smoothstep(0.1, 0.32, (most - min(raw.r, min(raw.g, raw.b))) / max(most, 0.001));
                    float day = 1.0 - stars_alpha;
                    clear = 1.0 - cloud * day;
                    // Thin air: the open sky goes dark towards the zenith, and the brightest stars come through by day.
                    float high = smoothstep(0.04, 0.6, d.y);
                    colour *= mix(vec3(1.0), zenith_tint, high * clear * day);
                    brightest = day * day_stars * smoothstep(0.1, 0.55, d.y);

                    // The giant and its ring (giant_seen).
                    vec4 seen = giant_seen(d, sun);
                    vec3 space = seen.rgb;
                    hidden = seen.a;
                    // The moons: dusty balls with a few dark seas, lit by the sun.
                    for (int i = 0; i < 3; i++) {
                        if (moons[i].w <= 0.0)
                            continue;
                        vec4 face = ball(d, moons[i]);
                        if (face.w <= 0.0)
                            continue;
                        float seas = noise(face.xy * 3.0 + float(i) * 7.3) * 0.6 + noise(face.yz * 8.0 + float(i) * 3.1) * 0.4;
                        float lit = pow(max(dot(face.xyz, sun), 0.0), 0.8) + 0.015;
                        space = mix(space, moon_colours[i] * (0.62 + 0.5 * seas) * lit, face.w);
                        hidden = max(hidden, face.w);
                    }
                    // Seen through the air: by day behind its light, and behind the clouds.
                    colour += space * clear * mix(0.68, 0.64, day);
                    // The second sun, small and hard, with a glow of its own.
                    if (companion.w > 0.0) {
                        float cc = max(dot(d, companion.xyz), 0.0);
                        colour += companion_colour * companion.w * (smoothstep(0.999986, 0.999994, cc) * 40.0 + 0.14 * pow(cc, 5000.0) + 0.012 * pow(cc, 200.0)) * (1.0 - hidden) * mix(1.0, clear, 0.7);
                    }
                }
                // The real sun: a soft glow round it, and its disc where it has no picture of its own.
                float c = max(dot(d, sun), 0.0);
                colour += sun_colour * (0.5 * pow(c, 48.0) + 0.15 * pow(c, 6.0));
                colour += sun_colour * sun_disc * smoothstep(0.99955, 0.9998, c) * 24.0;
                // The stars of the night, and by day the brightest of them where the air is thin.
                vec3 star = texture(stars, vec2(fract(azimuth / TAU + 0.5), polar)).rgb;
                float by_day = brightest * smoothstep(0.35, 0.75, max(star.r, max(star.g, star.b)));
                colour += star * max(stars_alpha, by_day) * smoothstep(0.0, 0.12, d.y) * (1.0 - hidden) * clear;
                if (alien > 0.0) {
                    if (debris > 0.0) {
                        // The wreckage along its track: a thin veil of dust, and pieces that glint as they tumble.
                        vec3 top = cross(debris_axis, debris_down);
                        float off = asin(clamp(dot(d, debris_axis), -1.0, 1.0));
                        float along = atan(dot(d, top), dot(d, debris_down));
                        float width = 0.05;
                        if (abs(off) < width * 2.5) {
                            float lane = exp(-off * off / (width * width));
                            float thick = 0.35 + 0.65 * noise(vec2((along + debris_turn) * 3.0, 0.0));
                            vec2 at = vec2(along + debris_turn, off) / 0.011;
                            vec2 cell = floor(at);
                            float glints = 0.0;
                            for (int j = -1; j <= 1; j++) {
                                for (int k = -1; k <= 1; k++) {
                                    vec2 other = cell + vec2(float(j), float(k));
                                    float pick = hash(other);
                                    if (pick > 0.17 * thick * lane + 0.012)
                                        continue;
                                    vec2 place = other + vec2(hash(other + 3.7), hash(other + 9.1));
                                    float size = 0.035 + 0.05 * hash(other + 5.3);
                                    float tumble = 0.35 + 0.65 * pow(0.5 + 0.5 * sin(flicker * (1.5 + 5.0 * hash(other + 1.9)) + pick * 300.0), 3.0);
                                    glints += tumble * (0.25 + 1.5 * pow(hash(other + 7.7), 4.0)) * exp(-dot(at - place, at - place) / (size * size));
                                }
                            }
                            colour += debris * (vec3(1.0, 0.95, 0.85) * glints * 4.5 + vec3(0.5, 0.46, 0.4) * 0.014 * lane * lane * thick) * clear * smoothstep(0.0, 0.1, d.y);
                        }
                    }
                    if (meteor > 0.0) {
                        // A piece burning up: a bright head and the trail fading behind it.
                        vec3 from = d - meteor_tail;
                        vec3 line = meteor_head - meteor_tail;
                        float k = clamp(dot(from, line) / max(dot(line, line), 1e-8), 0.0, 1.0);
                        float away = length(from - line * k);
                        float head = length(d - meteor_head);
                        colour += meteor * (vec3(1.0, 0.75, 0.4) * k * k * exp(-away * away / 0.000005) * 7.0 + vec3(1.0, 0.95, 0.85) * (exp(-head * head / 0.000006) * 20.0 + exp(-head * head / 0.0005) * 0.6));
                    }
                    // The dust in the air: thick along the horizon, thin overhead (the fog leaves this sky alone).
                    colour = mix(colour, ground, mix(haze_span.y, haze_span.x, exp(-max(d.y, 0.0) * 5.5)));
                }
                COLOR = mix(colour, ground, alien > 0.0 ? smoothstep(0.02, -0.12, d.y) : air);
            }
            """,
    });
}
