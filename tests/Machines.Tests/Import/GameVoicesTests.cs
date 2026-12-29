using System.Text;
using Machines.Game;

namespace Machines.Tests.Import;

public class GameVoicesTests : IDisposable
{
    private readonly string _root = Path.Combine(Path.GetTempPath(), $"voices-{Guid.NewGuid():N}");

    public void Dispose()
    {
        if (Directory.Exists(_root))
            Directory.Delete(_root, recursive: true);
    }

    /// <summary>A copy as the original's setup leaves it, its string table with <paramref name="word"/> in it.</summary>
    private string Copy(string word)
    {
        var copy = Path.Combine(_root, "copy");
        void Write(string file, byte[] bytes)
        {
            var path = Path.Combine(copy, file.Replace('\\', Path.DirectorySeparatorChar));
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            File.WriteAllBytes(path, bytes);
        }
        Write("models.bin", [1]);
        Write(@"pdata\x.psb", [1]);
        Write("machstrg.dll", [7, .. Encoding.Unicode.GetBytes($"{word} auswählen"), 7]);
        Write(@"Sounds\VEMail\Grunt\Gt_ATT_1.wav", [2]);
        Write(@"Sounds\Menus\tut01ob1.wav", [3]);
        Write(@"Sounds\Bolter.wav", [4]);
        return copy;
    }

    [Fact]
    public void The_spoken_words_of_a_german_copy_are_taken_and_its_effects_are_not()
    {
        var game = Path.Combine(_root, "game");
        Assert.False(GameVoices.Has(game));
        Assert.Null(GameVoices.Of(game, "Sounds/menus/tut01ob1.wav"));
        Assert.Equal(2, GameVoices.Take(Copy("Schmelzwerk"), game));
        Assert.True(GameVoices.Has(game));
        Assert.Equal([2], File.ReadAllBytes(GameVoices.Of(game, @"Sounds\vemail\Grunt\GT_att_1.WAV")!));
        Assert.Equal([3], File.ReadAllBytes(GameVoices.Of(game, "Sounds/menus/tut01ob1.wav")!));
        Assert.Null(GameVoices.Of(game, @"Sounds\Bolter.wav"));
        Assert.Null(GameVoices.Of(game, @"Sounds\vemail\Grunt\Gt_ATT_9.wav"));
        Assert.False(Directory.Exists(GameVoices.Folder(game) + ".part"));
    }

    [Fact]
    public void Nothing_is_taken_from_a_copy_in_another_language_or_from_no_copy()
    {
        var game = Path.Combine(_root, "game");
        Assert.Equal(0, GameVoices.Take(Copy("Smelter"), game));
        Assert.Equal(0, GameVoices.Take(Path.Combine(_root, "nowhere"), game));
        Assert.False(GameVoices.Has(game));
    }

    /// <summary>The real CD, opt-in: MACHINES_DISC_GERMAN=&lt;the German CD 1: a drive, an image or a folder&gt;.</summary>
    [Fact]
    public void The_german_cd_gives_its_reports_and_briefings()
    {
        if (Environment.GetEnvironmentVariable("MACHINES_DISC_GERMAN") is not { } disc)
            return;
        var game = Path.Combine(_root, "game");
        Assert.True(GameVoices.Take(disc, game) > 360);
        Assert.NotNull(GameVoices.Of(game, "Sounds/menus/tut01ob1.wav"));
    }
}
