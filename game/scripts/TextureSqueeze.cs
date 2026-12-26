using Godot;
using Machines.Import.Pictures;

namespace Machines.Game;

/// <summary>
/// Compresses a picture for the graphics card, in an exported game too: Godot's compressor comes with the editor only, and
/// asked for elsewhere each picture put an error in the log ("_image_compress_bc_func is null") and stayed four times its
/// size on the card. The editor keeps Godot's, the game uses <see cref="BlockCompressor"/>.
/// </summary>
public static class TextureSqueeze
{
    /// <summary>Compresses <paramref name="image"/> in place, its mipmaps with it; one whose sides are no multiple of four stays as it is.</summary>
    public static void Compress(Image image, Image.CompressSource source)
    {
        // A phone's graphics card reads none of these formats: compressed here, Godot would only unpack it again.
        if (AndroidStart.Here && !RenderingServer.HasOsFeature("s3tc"))
            return;
        if (image.IsCompressed() || image.GetWidth() % 4 != 0 || image.GetHeight() % 4 != 0)
            return;
        // MACHINES_OWN_COMPRESSOR=1 has the editor take the game's, to compare the two.
        if (OS.HasFeature("editor") && System.Environment.GetEnvironmentVariable("MACHINES_OWN_COMPRESSOR") != "1")
        {
            image.Compress(Image.CompressMode.S3Tc, source);
            return;
        }
        if (image.GetFormat() != Image.Format.Rgba8)
            image.Convert(Image.Format.Rgba8);
        var (format, blocks) = source == Image.CompressSource.Normal ? (Image.Format.RgtcRg, BlockFormat.TwoChannels)
            : image.DetectAlpha() != Image.AlphaMode.None ? (Image.Format.Dxt5, BlockFormat.ColourAndAlpha)
            : (Image.Format.Dxt1, BlockFormat.Colour);
        var (width, height, mipmaps) = (image.GetWidth(), image.GetHeight(), image.HasMipmaps());
        // An empty picture of the format says where each mipmap goes; the smallest ones share a whole block.
        var layout = Image.CreateEmpty(width, height, mipmaps, format);
        var pixels = image.GetData();
        var packed = new byte[layout.GetDataSize()];
        var levels = Math.Min(layout.GetMipmapCount(), image.GetMipmapCount());
        for (var level = 0; level <= levels; level++)
            BlockCompressor.Compress(pixels, (int)(level == 0 ? 0 : image.GetMipmapOffset(level)), Math.Max(1, width >> level), Math.Max(1, height >> level),
                blocks, packed, (int)(level == 0 ? 0 : layout.GetMipmapOffset(level)));
        image.SetData(width, height, mipmaps, format, packed);
    }
}
