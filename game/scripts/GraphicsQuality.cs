using Godot;

namespace Machines.Game;

/// <summary>
/// How much the remake's look may cost, chosen in the graphics options (<see cref="GraphicsSettings.Quality"/>). High is
/// the look as it was made; the others trade parts of it for speed, or add more where the graphics card can afford it.
/// </summary>
public enum GraphicsQuality
{
    /// <summary>For speed above all, also on old computers: no sun shadows (the original's painted ones instead) and no grass, the picture drawn smaller.</summary>
    Fastest,
    /// <summary>For older graphics cards: drawn smaller and sharpened up, without the screen's light effects, simpler shadows, half the grass.</summary>
    Low,
    /// <summary>Drawn a little smaller, with ambient occlusion and haze but no bounced light, a little less grass.</summary>
    Medium,
    /// <summary>Everything at the window's size, as the look was made.</summary>
    High,
    /// <summary>For strong graphics cards: finer occlusion and bounced light, larger and softer shadow maps, grass further out.</summary>
    Ultra,
}

/// <summary>What each <see cref="GraphicsQuality"/> sets, for the parts of the look that read it.</summary>
public static class QualityTiers
{
    private static GraphicsQuality Q => GraphicsSettings.Quality;

    /// <summary>The share of the window's size the 3D picture is drawn at (FSR 2 brings it up to size, FSR 1 the fastest).</summary>
    public static float RenderScale => Q switch { GraphicsQuality.Fastest => 0.75f, GraphicsQuality.Low => 0.67f, GraphicsQuality.Medium => 0.8f, _ => 1 };

    /// <summary>
    /// Whether the sun casts shadows, and grass and stones grow: the two that cost the most frames of all that can be left
    /// out (measured 2026-12-25 in the arena: 145 frames a second with both, 160 without the shadows, 191 without either).
    /// </summary>
    public static bool SunShadows => Q > GraphicsQuality.Fastest;
    public static bool Grass => Q > GraphicsQuality.Fastest;

    /// <summary>Edges smoothed over time (FSR 2), which takes a millisecond of the graphics card; else over the finished picture.</summary>
    public static bool Temporal => Q > GraphicsQuality.Fastest;

    /// <summary>Ambient occlusion from the screen (SSAO).</summary>
    public static bool Occlusion => Q >= GraphicsQuality.Medium;

    /// <summary>Light bounced between nearby surfaces (SSIL).</summary>
    public static bool BouncedLight => Q >= GraphicsQuality.High;

    /// <summary>Reflections of what is on screen in smooth surfaces (the water), and how many steps they search.</summary>
    public static bool Reflections => Q >= GraphicsQuality.Medium;
    public static int ReflectionSteps => Q switch { GraphicsQuality.Medium => 32, GraphicsQuality.High => 48, _ => 64 };

    /// <summary>Air the light shines through (volumetric fog).</summary>
    public static bool Haze => Q >= GraphicsQuality.Medium;

    /// <summary>How far the sun's shadows reach, as a share of what the view asks for.</summary>
    public static float ShadowReach => Q switch { <= GraphicsQuality.Low => 0.6f, GraphicsQuality.Medium => 0.8f, _ => 1 };

    /// <summary>How far the grass grows round the camera, as a share of the usual 200 to 250 metres.</summary>
    public static float GrassReach => Q switch { <= GraphicsQuality.Low => 0.5f, GraphicsQuality.Medium => 0.75f, GraphicsQuality.High => 1, _ => 1.3f };

    /// <summary>How much of the weather's falling and drifting particles there are.</summary>
    public static float WeatherShare => Q switch { GraphicsQuality.Fastest => 0.3f, GraphicsQuality.Low => 0.5f, GraphicsQuality.Medium => 0.75f, _ => 1 };

    /// <summary>The passes that cost most for what they add: the blasts' bent air.</summary>
    public static bool Extras => Q >= GraphicsQuality.Medium;

    /// <summary>
    /// The rendering server's settings for the whole picture: the shadow maps and their softness, the quality of the
    /// screen's occlusion, bounced light and haze, and how soon far meshes take their simpler forms. A
    /// film sets its own (Cinematic.Quality).
    /// </summary>
    public static void Apply(Viewport viewport)
    {
        var q = Q;
        RenderingServer.DirectionalShadowAtlasSetSize(q switch { <= GraphicsQuality.Low => 2048, GraphicsQuality.Ultra => 8192, _ => 4096 }, true);
        var soft = q switch
        {
            <= GraphicsQuality.Low => RenderingServer.ShadowQuality.Hard,
            GraphicsQuality.Medium => RenderingServer.ShadowQuality.SoftVeryLow,
            GraphicsQuality.High => RenderingServer.ShadowQuality.SoftLow,
            _ => RenderingServer.ShadowQuality.SoftHigh,
        };
        RenderingServer.DirectionalSoftShadowFilterSetQuality(soft);
        RenderingServer.PositionalSoftShadowFilterSetQuality(soft);
        // Godot's defaults are High's: medium quality at half size, two passes of blur for the occlusion, four for the light.
        var (ssao, ssil, half) = q switch
        {
            <= GraphicsQuality.Medium => (RenderingServer.EnvironmentSsaoQuality.Low, RenderingServer.EnvironmentSsilQuality.Low, true),
            GraphicsQuality.High => (RenderingServer.EnvironmentSsaoQuality.Medium, RenderingServer.EnvironmentSsilQuality.Medium, true),
            _ => (RenderingServer.EnvironmentSsaoQuality.High, RenderingServer.EnvironmentSsilQuality.High, false),
        };
        RenderingServer.EnvironmentSetSsaoQuality(ssao, half, 0.5f, 2, 50, 300);
        RenderingServer.EnvironmentSetSsilQuality(ssil, half, 0.5f, 4, 50, 300);
        RenderingServer.EnvironmentSetVolumetricFogVolumeSize(q == GraphicsQuality.Ultra ? 96 : q == GraphicsQuality.Medium ? 48 : 64, q == GraphicsQuality.Ultra ? 96 : q == GraphicsQuality.Medium ? 48 : 64);
        viewport.MeshLodThreshold = q switch { GraphicsQuality.Fastest => 3, GraphicsQuality.Low => 2, GraphicsQuality.Medium => 1.5f, GraphicsQuality.High => 1, _ => 0.5f };
    }
}
