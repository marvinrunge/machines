using Machines.Import.Pictures;

namespace Machines.Tests.Import;

/// <summary>The pictures compressed for the graphics card without Godot's editor (<see cref="BlockCompressor"/>), read back as the card reads them.</summary>
public class BlockCompressorTests
{
    /// <summary>The colours of a BC1 block, 16 times red, green, blue.</summary>
    private static int[] Colours(ReadOnlySpan<byte> block, bool fourAlways)
    {
        static int[] Wide(int c) => [(c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31];
        var (a, b) = (block[0] | block[1] << 8, block[2] | block[3] << 8);
        // With the first end not above the second, BC1 reads its last colour as a hole; BC3 always has four.
        Assert.True(fourAlways || a >= b, "a block of the format without holes has one");
        var (low, high) = (Wide(a), Wide(b));
        var bits = BitConverter.ToUInt32(block[4..8]);
        var result = new int[48];
        for (var i = 0; i < 16; i++)
        {
            var index = (int)(bits >> i * 2 & 3);
            Assert.True(fourAlways || a > b || index != 3);
            for (var c = 0; c < 3; c++)
                result[i * 3 + c] = index switch { 0 => low[c], 1 => high[c], 2 => (low[c] * 2 + high[c]) / 3, _ => (low[c] + high[c] * 2) / 3 };
        }
        return result;
    }

    /// <summary>The 16 values of a BC4 block, as BC3's alpha and each of BC5's channels are kept.</summary>
    private static int[] Channel(ReadOnlySpan<byte> block)
    {
        int a = block[0], b = block[1];
        ulong bits = 0;
        for (var i = 0; i < 6; i++)
            bits |= (ulong)block[2 + i] << i * 8;
        return [.. Enumerable.Range(0, 16).Select(i => (int)(bits >> i * 3 & 7)).Select(index => index switch
        {
            0 => a,
            1 => b,
            _ when a > b => (a * (8 - index) + b * (index - 1)) / 7,
            6 => 0,
            7 => 255,
            _ => (a * (6 - index) + b * (index - 1)) / 5,
        })];
    }

    /// <summary>A picture whose colours and alpha run smoothly across it.</summary>
    private static byte[] Ramp(int width, int height)
    {
        var pixels = new byte[width * height * 4];
        for (var y = 0; y < height; y++)
            for (var x = 0; x < width; x++)
                (pixels[(y * width + x) * 4], pixels[(y * width + x) * 4 + 1], pixels[(y * width + x) * 4 + 2], pixels[(y * width + x) * 4 + 3]) =
                    ((byte)(40 + x * 6), (byte)(30 + x * 5), (byte)(20 + x * 3), (byte)(255 - y * 7));
        return pixels;
    }

    [Theory]
    [InlineData(BlockFormat.Colour)]
    [InlineData(BlockFormat.ColourAndAlpha)]
    [InlineData(BlockFormat.TwoChannels)]
    public void A_picture_reads_back_nearly_as_it_was(BlockFormat format)
    {
        const int Size = 32;
        var pixels = Ramp(Size, Size);
        var bytes = BlockCompressor.BlockBytes(format);
        var packed = new byte[Size / 4 * (Size / 4) * bytes];

        Assert.Equal(packed.Length, BlockCompressor.Compress(pixels, 0, Size, Size, format, packed, 0));

        for (var block = 0; block < packed.Length / bytes; block++)
        {
            var read = packed.AsSpan(block * bytes, bytes);
            var colours = format == BlockFormat.TwoChannels ? null : Colours(format == BlockFormat.Colour ? read : read[8..], format != BlockFormat.Colour);
            var first = format == BlockFormat.Colour ? null : Channel(read);
            var second = format == BlockFormat.TwoChannels ? Channel(read[8..]) : null;
            for (var i = 0; i < 16; i++)
            {
                var at = ((block / (Size / 4) * 4 + i / 4) * Size + block % (Size / 4) * 4 + i % 4) * 4;
                for (var c = 0; c < 3 && colours is not null; c++)
                    Assert.InRange(colours[i * 3 + c] - pixels[at + c], -8, 8);
                if (first is not null)
                    Assert.InRange(first[i] - pixels[at + (format == BlockFormat.TwoChannels ? 0 : 3)], -3, 3);
                if (second is not null)
                    Assert.InRange(second[i] - pixels[at + 1], -3, 3);
            }
        }
    }

    [Theory]
    [InlineData(BlockFormat.Colour)]
    [InlineData(BlockFormat.ColourAndAlpha)]
    [InlineData(BlockFormat.TwoChannels)]
    public void A_picture_of_one_colour_and_one_smaller_than_a_block_compress_too(BlockFormat format)
    {
        // The smallest steps of a texture's smaller copies are 2 x 2 and 1 x 1.
        foreach (var size in new[] { 1, 2, 3, 5 })
        {
            var pixels = Enumerable.Repeat(new byte[] { 90, 120, 200, 255 }, size * size).SelectMany(p => p).ToArray();
            var blocks = (size + 3) / 4 * ((size + 3) / 4);
            var packed = new byte[4 + blocks * BlockCompressor.BlockBytes(format)];

            Assert.Equal(packed.Length - 4, BlockCompressor.Compress(pixels, 0, size, size, format, packed, 4));
            Assert.Equal(new byte[4], packed[..4]);
            if (format == BlockFormat.Colour)
                Assert.InRange(Colours(packed.AsSpan(4, 8), false)[2] - 200, -8, 8);
        }
    }

    [Fact]
    public void Buffers_too_small_are_refused() =>
        Assert.Throws<ArgumentException>(() => BlockCompressor.Compress(new byte[64], 0, 4, 4, BlockFormat.ColourAndAlpha, new byte[8], 0));
}
