using Godot;

namespace Machines.Game;

/// <summary>
/// The shade the grass casts on the ground it stands on: a map over the planet, seen from above, dark under every tuft of
/// <see cref="GroundScatter"/> and darker where they stand close. The ground's shaders darken by it (<see cref="Apply"/>),
/// so the tufts stand in the ground instead of on it, whatever the sun's height and at no cost per tuft; far off the map's
/// smaller pictures blend it into an even tone (user 2026-12-29: the grass looked flat and its shadow did not help).
/// </summary>
public sealed class GrassShade
{
    // Metres to a texel, unless the planet is too big for the largest picture.
    private const float Texel = 0.4f;
    private const int Largest = 4096;

    // How dark a tuft's own shade is on its own and in a meadow, and the squares its neighbours are counted in, in metres.
    private const float Alone = 0.25f, Meadow = 0.85f, Cell = 4;

    private static ImageTexture? _none;

    private readonly byte[] _shade;
    private readonly int _columns, _rows;
    private readonly float _texel;
    private readonly ImageTexture _texture;
    private Task<Image>? _drawing;
    private bool _changed;

    /// <summary>What the ground's shaders read; needs <see cref="EnsureGlobals"/> before the shader is made.</summary>
    public const string Uniforms = """
        global uniform sampler2D grass_shade : filter_linear_mipmap, repeat_disable;
        global uniform vec2 grass_shade_size;
        """;

    /// <summary>
    /// The line that darkens the ground by its place and its normal in the world (world_pos, world_normal); the steep sides
    /// below a meadow keep their light.
    /// </summary>
    public const string Apply = """
        vec2 grass_at = world_pos.xz / grass_shade_size;
        // None beyond the planet's edge (Borderland): the map ends there and would be drawn out in streaks.
        float grass_there = grass_at == clamp(grass_at, vec2(0.0), vec2(1.0)) ? 1.0 : 0.0;
        ALBEDO *= mix(vec3(1.0), vec3(0.66, 0.70, 0.63), grass_there * texture(grass_shade, grass_at).r * smoothstep(0.7, 0.88, abs(world_normal.y)));
        """;

    /// <summary>Adds the map to the shaders' globals, once, with nothing in it.</summary>
    public static void EnsureGlobals()
    {
        if (_none is not null)
            return;
        _none = ImageTexture.CreateFromImage(Image.CreateEmpty(1, 1, false, Image.Format.L8));
        RenderingServer.GlobalShaderParameterAdd("grass_shade", RenderingServer.GlobalShaderParameterType.Sampler2D, _none);
        RenderingServer.GlobalShaderParameterAdd("grass_shade_size", RenderingServer.GlobalShaderParameterType.Vec2, Vector2.One);
    }

    /// <summary>No grass, no shade: for a new planet, before its grass grows.</summary>
    public static void Reset()
    {
        EnsureGlobals();
        RenderingServer.GlobalShaderParameterSet("grass_shade", _none!);
    }

    /// <summary>The shade of these tufts on a ground this wide and deep, for the shaders from now on.</summary>
    public GrassShade(IEnumerable<Transform3D> tufts, float width, float depth)
    {
        EnsureGlobals();
        _texel = Mathf.Max(Texel, Mathf.Max(width, depth) / Largest);
        (_columns, _rows) = (Math.Clamp(Mathf.CeilToInt(width / _texel), 1, Largest), Math.Clamp(Mathf.CeilToInt(depth / _texel), 1, Largest));
        _shade = new byte[_columns * _rows];
        // A meadow is dark at its foot; a tuft on its own lets the light in from all sides, and a full shade round it
        // looked like a stain (m_dales): each darkens by how many stand about it.
        var all = tufts.ToList();
        var stand = new Dictionary<(int, int), int>();
        static (int X, int Y) CellOf(Vector3 at) => (Mathf.FloorToInt(at.X / Cell), Mathf.FloorToInt(at.Z / Cell));
        foreach (var tuft in all)
            stand[CellOf(tuft.Origin)] = stand.GetValueOrDefault(CellOf(tuft.Origin)) + 1;
        foreach (var tuft in all)
        {
            var (cx, cy) = CellOf(tuft.Origin);
            var near = 0;
            for (var y = cy - 1; y <= cy + 1; y++)
                for (var x = cx - 1; x <= cx + 1; x++)
                    near += stand.GetValueOrDefault((x, y));
            Stamp(tuft.Origin, tuft.Basis.Y.Length(), Mathf.Lerp(Alone, Meadow, Mathf.SmoothStep(0.08f, 0.35f, near / (9 * Cell * Cell))));
        }
        _texture = ImageTexture.CreateFromImage(Draw());
        RenderingServer.GlobalShaderParameterSet("grass_shade", _texture);
        RenderingServer.GlobalShaderParameterSet("grass_shade_size", new Vector2(_columns * _texel, _rows * _texel));
    }

    /// <summary>One tuft's shade: deepest at its roots, gone a little beyond its blades; where two meet, both darken.</summary>
    private void Stamp(Vector3 at, float size, float depth)
    {
        var reach = 1.25f * size;
        for (var y = Math.Max(0, Mathf.FloorToInt((at.Z - reach) / _texel)); y <= Math.Min(_rows - 1, Mathf.FloorToInt((at.Z + reach) / _texel)); y++)
        {
            for (var x = Math.Max(0, Mathf.FloorToInt((at.X - reach) / _texel)); x <= Math.Min(_columns - 1, Mathf.FloorToInt((at.X + reach) / _texel)); x++)
            {
                var (dx, dz) = ((x + 0.5f) * _texel - at.X, (y + 0.5f) * _texel - at.Z);
                var own = depth * (1 - Mathf.SmoothStep(0.25f, 1, Mathf.Sqrt(dx * dx + dz * dz) / reach));
                ref var here = ref _shade[y * _columns + x];
                here = (byte)(255 - (255 - here) * (1 - own));
            }
        }
    }

    private Image Draw()
    {
        Image image;
        lock (_shade)
            image = Image.CreateFromData(_columns, _rows, false, Image.Format.L8, _shade);
        image.GenerateMipmaps();
        return image;
    }

    /// <summary>Takes the shade away within a rectangle on the ground, where the grass is cleared; shown by <see cref="Refresh"/>.</summary>
    public void Clear(Vector2 min, Vector2 max)
    {
        var (left, right) = (Math.Max(0, Mathf.FloorToInt(min.X / _texel)), Math.Min(_columns, Mathf.CeilToInt(max.X / _texel)));
        if (right <= left)
            return;
        lock (_shade)
            for (var y = Math.Max(0, Mathf.FloorToInt(min.Y / _texel)); y < Math.Min(_rows, Mathf.CeilToInt(max.Y / _texel)); y++)
                Array.Clear(_shade, y * _columns + left, right - left);
        _changed = true;
    }

    /// <summary>Each frame: a changed map is drawn anew aside, all changes at once, and shown when it is ready.</summary>
    public void Refresh()
    {
        if (_drawing is { IsCompleted: true } done)
        {
            _drawing = null;
            _texture.Update(done.Result);
        }
        if (!_changed || _drawing is not null)
            return;
        _changed = false;
        _drawing = Task.Run(Draw);
    }
}
