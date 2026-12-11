namespace Machines.Import.Pictures;

/// <summary>The block formats the graphics card reads, 4 x 4 pixels at a time.</summary>
public enum BlockFormat
{
    /// <summary>BC1 (DXT1): colour without alpha, 8 bytes a block.</summary>
    Colour,
    /// <summary>BC3 (DXT5): colour with alpha, 16 bytes a block.</summary>
    ColourAndAlpha,
    /// <summary>BC5: red and green alone, each as fine as BC3's alpha, 16 bytes a block; normal maps.</summary>
    TwoChannels,
}

/// <summary>
/// Compresses pictures for the graphics card. Godot's own compressor is in the editor only: an exported game's
/// <c>Image.Compress</c> prints an error and leaves the picture as it is, four to eight times the size on the card. Each
/// block's colours lie along the line they spread out on most (the main axis of their covariance), its ends fitted once
/// more to the pixels they were given.
/// </summary>
public static class BlockCompressor
{
    /// <summary>The bytes a block takes.</summary>
    public static int BlockBytes(BlockFormat format) => format == BlockFormat.Colour ? 8 : 16;

    /// <summary>
    /// Compresses one picture of 8-bit RGBA pixels into <paramref name="into"/> from <paramref name="at"/> on. Edges that fill
    /// no whole block repeat their last pixel.
    /// </summary>
    /// <returns>How many bytes were written.</returns>
    public static int Compress(byte[] rgba, int from, int width, int height, BlockFormat format, byte[] into, int at)
    {
        var (across, down, size) = ((width + 3) / 4, (height + 3) / 4, BlockBytes(format));
        if (from < 0 || at < 0 || rgba.Length < from + width * height * 4 || into.Length < at + across * down * size)
            throw new ArgumentException($"{width} x {height} pixels do not fit the buffers");
        void Row(int by)
        {
            Span<byte> block = stackalloc byte[64];
            for (var bx = 0; bx < across; bx++)
            {
                for (var y = 0; y < 4; y++)
                    for (var x = 0; x < 4; x++)
                    {
                        var pixel = from + (Math.Min(by * 4 + y, height - 1) * width + Math.Min(bx * 4 + x, width - 1)) * 4;
                        rgba.AsSpan(pixel, 4).CopyTo(block[((y * 4 + x) * 4)..]);
                    }
                var target = into.AsSpan(at + (by * across + bx) * size, size);
                switch (format)
                {
                    case BlockFormat.Colour:
                        Colours(block, target);
                        break;
                    case BlockFormat.ColourAndAlpha:
                        Channel(block, 3, target);
                        Colours(block, target[8..]);
                        break;
                    default:
                        Channel(block, 0, target);
                        Channel(block, 1, target[8..]);
                        break;
                }
            }
        }
        if (across * down < 256)
            for (var row = 0; row < down; row++)
                Row(row);
        else
            Parallel.For(0, down, Row);
        return across * down * size;
    }

    // Two colours of 5, 6 and 5 bits, and for each pixel which of them or of the two between them it takes.
    private static void Colours(ReadOnlySpan<byte> block, Span<byte> into)
    {
        float mr = 0, mg = 0, mb = 0;
        for (var i = 0; i < 64; i += 4)
            (mr, mg, mb) = (mr + block[i], mg + block[i + 1], mb + block[i + 2]);
        (mr, mg, mb) = (mr / 16, mg / 16, mb / 16);
        float rr = 0, rg = 0, rb = 0, gg = 0, gb = 0, bb = 0;
        for (var i = 0; i < 64; i += 4)
        {
            var (r, g, b) = (block[i] - mr, block[i + 1] - mg, block[i + 2] - mb);
            (rr, rg, rb, gg, gb, bb) = (rr + r * r, rg + r * g, rb + r * b, gg + g * g, gb + g * b, bb + b * b);
        }
        // The axis by a few steps of power iteration, from the channel that spreads most.
        var (ax, ay, az) = rr >= gg && rr >= bb ? (rr, rg, rb) : gg >= bb ? (rg, gg, gb) : (rb, gb, bb);
        for (var step = 0; step < 4; step++)
        {
            var (x, y, z) = (rr * ax + rg * ay + rb * az, rg * ax + gg * ay + gb * az, rb * ax + gb * ay + bb * az);
            var most = MathF.Max(MathF.Abs(x), MathF.Max(MathF.Abs(y), MathF.Abs(z)));
            if (most < 1e-6f)
                break;
            (ax, ay, az) = (x / most, y / most, z / most);
        }
        var length = MathF.Sqrt(ax * ax + ay * ay + az * az);
        (ax, ay, az) = length < 1e-6f ? (0, 0, 0) : (ax / length, ay / length, az / length);
        float low = float.MaxValue, high = float.MinValue;
        for (var i = 0; i < 64; i += 4)
        {
            var along = (block[i] - mr) * ax + (block[i + 1] - mg) * ay + (block[i + 2] - mb) * az;
            (low, high) = (MathF.Min(low, along), MathF.Max(high, along));
        }
        var first = Pack(mr + ax * high, mg + ay * high, mb + az * high);
        var second = Pack(mr + ax * low, mg + ay * low, mb + az * low);
        var (indices, error) = Choose(block, first, second);
        if (error > 0 && Refit(block, indices) is var (finerFirst, finerSecond))
        {
            var (finer, finerError) = Choose(block, finerFirst, finerSecond);
            if (finerError < error)
                (first, second, indices) = (finerFirst, finerSecond, finer);
        }
        // The larger colour first means four colours; the other way round the fourth would be black. Equal ones need no index.
        if (first < second)
        {
            (first, second) = (second, first);
            indices ^= 0x55555555;
        }
        else if (first == second)
            indices = 0;
        BitConverter.TryWriteBytes(into, first);
        BitConverter.TryWriteBytes(into[2..], second);
        BitConverter.TryWriteBytes(into[4..], indices);
    }

    private static ushort Pack(float r, float g, float b)
    {
        static int Bits(float value, int most) => Math.Clamp((int)MathF.Round(value * most / 255), 0, most);
        return (ushort)(Bits(r, 31) << 11 | Bits(g, 63) << 5 | Bits(b, 31));
    }

    private static (int R, int G, int B) Unpack(ushort colour)
    {
        var (r, g, b) = (colour >> 11, colour >> 5 & 63, colour & 31);
        return (r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2);
    }

    // For each pixel the nearest of the four colours, and how far off all are together.
    private static (uint Indices, int Error) Choose(ReadOnlySpan<byte> block, ushort first, ushort second)
    {
        var (a, b) = (Unpack(first), Unpack(second));
        Span<int> palette = [a.R, a.G, a.B, b.R, b.G, b.B,
            (2 * a.R + b.R) / 3, (2 * a.G + b.G) / 3, (2 * a.B + b.B) / 3, (a.R + 2 * b.R) / 3, (a.G + 2 * b.G) / 3, (a.B + 2 * b.B) / 3];
        var (indices, error) = (0u, 0);
        for (var i = 0; i < 16; i++)
        {
            var (best, bestBy) = (0, int.MaxValue);
            for (var c = 0; c < 4; c++)
            {
                var (r, g, bl) = (block[i * 4] - palette[c * 3], block[i * 4 + 1] - palette[c * 3 + 1], block[i * 4 + 2] - palette[c * 3 + 2]);
                var by = r * r + g * g + bl * bl;
                if (by < bestBy)
                    (best, bestBy) = (c, by);
            }
            indices |= (uint)best << i * 2;
            error += bestBy;
        }
        return (indices, error);
    }

    // The two ends that fit the pixels best as they are shared out now (least squares), or null where all took one colour.
    private static (ushort First, ushort Second)? Refit(ReadOnlySpan<byte> block, uint indices)
    {
        float aa = 0, ab = 0, bb = 0, ar = 0, ag = 0, abl = 0, br = 0, bg = 0, bbl = 0;
        for (var i = 0; i < 16; i++)
        {
            var a = (indices >> i * 2 & 3) switch { 0 => 1f, 1 => 0f, 2 => 2 / 3f, _ => 1 / 3f };
            var b = 1 - a;
            var (r, g, blue) = (block[i * 4], block[i * 4 + 1], block[i * 4 + 2]);
            (aa, ab, bb) = (aa + a * a, ab + a * b, bb + b * b);
            (ar, ag, abl) = (ar + a * r, ag + a * g, abl + a * blue);
            (br, bg, bbl) = (br + b * r, bg + b * g, bbl + b * blue);
        }
        var det = aa * bb - ab * ab;
        if (MathF.Abs(det) < 1e-4f)
            return null;
        return (Pack((ar * bb - br * ab) / det, (ag * bb - bg * ab) / det, (abl * bb - bbl * ab) / det),
            Pack((br * aa - ar * ab) / det, (bg * aa - ag * ab) / det, (bbl * aa - abl * ab) / det));
    }

    // One channel: its highest and lowest value, and for each pixel which of the eight steps between them it takes.
    private static void Channel(ReadOnlySpan<byte> block, int channel, Span<byte> into)
    {
        int low = 255, high = 0;
        for (var i = channel; i < 64; i += 4)
            (low, high) = (Math.Min(low, block[i]), Math.Max(high, block[i]));
        (into[0], into[1]) = ((byte)high, (byte)low);
        var bits = 0ul;
        if (high > low)
            for (var i = 0; i < 16; i++)
            {
                // Sevenths down from the highest: code 0 is the highest, 1 the lowest, 2 to 7 the steps between.
                var step = ((high - block[i * 4 + channel]) * 14 + (high - low)) / (2 * (high - low));
                bits |= (ulong)(step switch { 0 => 0, 7 => 1, _ => step + 1 }) << i * 3;
            }
        for (var i = 0; i < 6; i++)
            into[2 + i] = (byte)(bits >> i * 8);
    }
}
