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

/// <summary>How the 3D picture, drawn smaller, is brought up to the window's size (<see cref="GraphicsSettings.Upscaling"/>).</summary>
public enum Upscaling
{
    /// <summary>Drawn at the window's size.</summary>
    Off,
    /// <summary>AMD FSR 1: each frame sharpened up by itself.</summary>
    Fsr1,
    /// <summary>AMD FSR 2: put together from several frames, the sharpest still picture; what moves or goes away leaves a ghost for a moment.</summary>
    Fsr2,
}

/// <summary>What each <see cref="GraphicsQuality"/> sets, for the parts of the look that read it.</summary>
public static class QualityTiers
{
    private static GraphicsQuality Q => GraphicsSettings.Quality;

    /// <summary>The share of the window's size the 3D picture is drawn at where the player chose none (<see cref="GraphicsSettings.Resolution"/>).</summary>
    public static float RenderScale => Q switch { GraphicsQuality.Fastest => 0.75f, GraphicsQuality.Low => 0.67f, GraphicsQuality.Medium => 0.8f, _ => 1 };

    /// <summary>
    /// Whether the sun casts shadows, and grass and stones grow: the two that cost the most frames of all that can be left
    /// out (measured 2026-12-25 in the arena: 145 frames a second with both, 160 without the shadows, 191 without either).
    /// </summary>
    public static bool SunShadows => Q > GraphicsQuality.Fastest;
    public static bool Grass => Q > GraphicsQuality.Fastest;

    /// <summary>
    /// The longest side of the HD models' paint and joints, 0 as they were made (2048), and of the maps that only say what
    /// lies where. As made they fill more than 3 GB of the graphics card, which an older one does not have.
    /// </summary>
    public static int ModelMaps => Q >= GraphicsQuality.High ? 0 : 1024;
    public static int ModelFields => Q == GraphicsQuality.Fastest ? 512 : 1024;

    /// <summary>How many samples each pixel's edges are drawn with (PlanetLook.Smooth).</summary>
    public static Viewport.Msaa Multisampling => Q >= GraphicsQuality.High ? Viewport.Msaa.Msaa4X : Viewport.Msaa.Msaa2X;

    /// <summary>Ambient occlusion from the screen (SSAO).</summary>
    public static bool Occlusion => Q >= GraphicsQuality.Medium;

    /// <summary>The sun's contact shadows traced on the screen, for what is too small for its shadow map (grass, stones).</summary>
    public static bool ContactShadows => Q >= GraphicsQuality.Medium;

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
        // The soft edges are sampled with a pattern that turns from pixel to pixel; with few samples, and nothing smoothing
        // over the frames (FSR 2 is the player's choice), it showed as grain along every shadow's edge. One step more
        // samples than the look was made with: Medium costs 0.4 ms on High's meadow (RTX 2070 Super, 1080p), SoftHigh
        // 1 ms, SoftUltra 4 ms.
        var soft = q switch
        {
            <= GraphicsQuality.Low => RenderingServer.ShadowQuality.Hard,
            GraphicsQuality.Medium => RenderingServer.ShadowQuality.SoftLow,
            GraphicsQuality.High => RenderingServer.ShadowQuality.SoftMedium,
            _ => RenderingServer.ShadowQuality.SoftUltra,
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
