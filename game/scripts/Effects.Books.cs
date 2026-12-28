using Godot;

namespace Machines.Game;

// How a particle's picture is drawn: sheets of frames that run into one another instead of jumping from picture to picture, and
// smoke torn up by noise as it thins out. The material Godot has for particles shows one frame after the other: sixteen of them
// over the four and a half seconds of a blast's smoke changed three or four times a second, and a dozen puffs doing so over one
// another flickered (user 2026-12-28: "dass sich die verschiedenen Planes überlagern").
public partial class Effects
{
    /// <summary>How a sheet is drawn, a shader for each: added or laid over, lit by the scene or by itself, with the planet's fog or without.</summary>
    private readonly record struct BookKind(bool Additive, bool Lit = false, bool Fog = true);

    private static readonly Dictionary<BookKind, Shader> BookShaders = [];

    // Unmoved: half red, half green.
    private static readonly Lazy<Texture2D> Still = new(() =>
    {
        var image = Image.CreateEmpty(1, 1, false, Image.Format.Rgb8);
        image.Fill(new Color(0.5f, 0.5f, 0.5f));
        return ImageTexture.CreateFromImage(image);
    });

    /// <summary>
    /// A particle's quad showing a sheet of <paramref name="across"/> by <paramref name="down"/> frames, or one still picture:
    /// each frame fades into the next, both pushed along the way the picture moves where the sheet has that written down
    /// (<c>&lt;name&gt;_flow</c>, tools/flipbook_flow.py). <paramref name="fade"/>: over how many metres it goes out before what
    /// stands behind it (0: not). <paramref name="tear"/>: how far noise eats into it as it ages, 0 to 1.
    /// </summary>
    private static QuadMesh Paged(string name, Texture2D texture, int across, int down, bool additive, bool loop = false, float fade = 0, float tear = 0)
    {
        var material = new ShaderMaterial { Shader = BookShader(new BookKind(additive)) };
        material.SetShaderParameter("sheet", texture);
        var flow = $"res://assets/particles/{name}_flow.png";
        material.SetShaderParameter("flow", ResourceLoader.Exists(flow) || Godot.FileAccess.FileExists(flow) ? Particle($"{name}_flow") : Still.Value);
        material.SetShaderParameter("noise", TerrainMaterials.NoiseTexture);
        material.SetShaderParameter("pages", new Vector2(across, down));
        material.SetShaderParameter("again", loop);
        material.SetShaderParameter("fade", fade);
        material.SetShaderParameter("tear", tear);
        return new QuadMesh { Material = material };
    }

    /// <summary>One still picture of smoke, torn up by noise as it ages (see <see cref="Paged"/>).</summary>
    internal static QuadMesh TornSmoke(string name, float tear) => Paged(name, Particle(name), 1, 1, additive: false, fade: 1, tear: tear);

    /// <summary>
    /// Puts a burst in its place among those about the same point, <paramref name="ahead"/> metres nearer to the eye than it is.
    /// Fire and smoke set off in one place were sorted by distances that hardly differ, and changed places as the view moved.
    /// </summary>
    private static GpuParticles3D Layered(GpuParticles3D particles, float ahead)
    {
        (particles.SortingUseAabbCenter, particles.SortingOffset) = (false, ahead);
        return particles;
    }

    private static Shader BookShader(BookKind kind) =>
        BookShaders.TryGetValue(kind, out var known) ? known : BookShaders[kind] = new Shader
        {
            Code = $$"""
                shader_type spatial;
                render_mode {{(kind.Additive ? "blend_add" : "blend_mix")}}, depth_draw_never, cull_back, shadows_disabled{{(kind.Lit ? ", specular_disabled" : ", unshaded")}}{{(kind.Fog ? "" : ", fog_disabled")}};

                uniform sampler2D sheet : source_color, filter_linear_mipmap, repeat_disable;
                uniform sampler2D flow : filter_linear, repeat_disable;
                uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
                uniform sampler2D depth_texture : hint_depth_texture, filter_nearest, repeat_disable;
                uniform vec2 pages = vec2(1.0);
                uniform bool again = false;
                uniform float fade = 0.0;
                uniform float tear = 0.0;

                varying flat vec2 now;
                varying flat vec2 next;
                varying flat float share;
                varying flat vec2 seed;
                varying flat float age;

                void vertex() {
                    // Turned to the camera about its middle, each by its own angle, as large as it is.
                    mat4 facing = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
                    float c = cos(INSTANCE_CUSTOM.x);
                    float s = sin(INSTANCE_CUSTOM.x);
                    facing = facing * mat4(vec4(c, -s, 0.0, 0.0), vec4(s, c, 0.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
                    MODELVIEW_MATRIX = VIEW_MATRIX * facing * mat4(vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
                        vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0), vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0), vec4(0.0, 0.0, 0.0, 1.0));
                    MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);

                    float count = pages.x * pages.y;
                    float at = INSTANCE_CUSTOM.z * (again ? count : count - 1.0);
                    at = again ? mod(at, count) : clamp(at, 0.0, count - 1.0);
                    float page = floor(at);
                    share = at - page;
                    float after = again ? mod(page + 1.0, count) : min(page + 1.0, count - 1.0);
                    now = vec2(mod(page, pages.x), floor((page + 0.5) / pages.x));
                    next = vec2(mod(after, pages.x), floor((after + 0.5) / pages.x));
                    // Its angle is its own for good, unlike its place in the drawing order.
                    seed = fract(vec2(INSTANCE_CUSTOM.x * 3.7, INSTANCE_CUSTOM.x * 7.3));
                    age = INSTANCE_CUSTOM.y;
                }

                vec4 page_at(vec2 page, vec2 uv, vec2 dx, vec2 dy) {
                    vec2 edge = 0.5 * pages / vec2(textureSize(sheet, 0));
                    vec4 seen = textureGrad(sheet, (page + clamp(uv, edge, 1.0 - edge)) / pages, dx, dy);
                    return vec4(seen.rgb * seen.a, seen.a);
                }

                void fragment() {
                    vec2 dx = dFdx(UV) / pages;
                    vec2 dy = dFdy(UV) / pages;
                    vec4 seen;
                    if (pages.x * pages.y > 1.5) {
                        // Within its own frame, or the next one's motion would be read at the rim.
                        vec2 way = (textureLod(flow, (now + clamp(UV, 0.01, 0.99)) / pages, 0.0).rg - 0.5) * 0.25;
                        way *= step(vec2(0.0015), abs(way));
                        seen = mix(page_at(now, UV - way * share, dx, dy), page_at(next, UV + way * (1.0 - share), dx, dy), share);
                    } else {
                        seen = page_at(vec2(0.0), UV, dx, dy);
                    }
                    ALBEDO = seen.rgb / max(seen.a, 0.001) * COLOR.rgb;
                    float cover = seen.a * COLOR.a;
                    if (tear > 0.0) {
                        // Two sizes of noise drifting through each other; the older the puff, the more of it is eaten away.
                        float n = texture(noise, UV * 0.55 + seed + vec2(0.0, age * 0.12)).r * 0.65 + texture(noise, UV * 1.4 - seed.yx - vec2(age * 0.17, 0.0)).r * 0.35;
                        float edge = mix(0.12, 0.62, age);
                        cover *= mix(1.0, smoothstep(edge - 0.22, edge + 0.22, n), tear);
                    }
                    if (fade > 0.0) {
                        float depth = textureLod(depth_texture, SCREEN_UV, 0.0).r;
                        #if CURRENT_RENDERER == RENDERER_COMPATIBILITY
                        vec4 behind = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, depth) * 2.0 - 1.0, 1.0);
                        #else
                        vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
                        #endif
                        cover *= clamp(smoothstep(0.0, fade, VERTEX.z - behind.z / behind.w), 0.0, 1.0);
                    }
                    ALPHA = clamp(cover, 0.0, 1.0);{{(kind.Lit ? "\n    ROUGHNESS = 1.0;" : "")}}
                }
                """,
        };
}
