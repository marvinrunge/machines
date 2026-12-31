namespace Machines.Game;

/// <summary>
/// Whether this build offers the test modes, the two proving grounds (user 2026-12-31: "dass im Standard-Build die Testmodi
/// nicht erreichbar sind"). The standard download (variant.txt, <see cref="AssetDownload.Variant"/>) leaves them out of the
/// menus and starts neither, whoever asks; the experimental one and a checkout, which has no variant, keep them.
/// MACHINES_TESTMODES=1 opens them in a released build, MACHINES_TESTMODES=0 closes them anywhere (for checks).
/// </summary>
public static class TestGate
{
    public static bool Open { get; } = System.Environment.GetEnvironmentVariable("MACHINES_TESTMODES") switch
    {
        "1" => true,
        "0" => false,
        _ => AssetDownload.Variant(Paths.Root) != "standard",
    };
}
