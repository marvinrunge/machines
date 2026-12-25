using System.Numerics;
using Machines.Sim.Survival;

namespace Machines.Sim.Story;

/// <summary>
/// The map's fog of war on the crash planet (play test 2026-12-12, A1-01: "Der Locator deckt die Karte auf"): a coarse grid
/// of cells over the map, each seen or not. The Locator uncovers what lies within <see cref="Sight"/> of it as it goes,
/// and its scanner's pulse what lies within the pulse's reach and <see cref="PulseBeyond"/> more. It lives in the run, so
/// that every peer of a match has the same and it is in the checksum, and it starts with what the host's story had seen
/// (<see cref="StoryOptions.Seen"/>, <see cref="Text"/>), so the map stays uncovered over checkpoints and chapters. Nothing
/// of the sim reads it: it is the HUD's map (StoryHud.Map). A deck has none (<see cref="Any"/> false).
/// </summary>
public sealed class StoryFog
{
    /// <summary>A cell's side, metres.</summary>
    public const float Cell = 48;

    /// <summary>How far round the Locator the map is uncovered as it goes, metres.</summary>
    public const float Sight = 90;

    /// <summary>How much farther than its reach a scanner pulse uncovers the map, metres.</summary>
    public const float PulseBeyond = 120;

    private ulong[] _bits = [];

    /// <summary>The grid's size in cells; 0 where there is no fog (a deck).</summary>
    public int Columns { get; private set; }

    public int Rows { get; private set; }

    /// <summary>How many cells are seen.</summary>
    public int Count { get; private set; }

    /// <summary>The tick of the last scanner pulse that uncovered the map (the Locator's), so each pulse counts once.</summary>
    public int Pulse { get; private set; } = int.MinValue;

    public bool Any => Columns > 0;

    /// <summary>
    /// The grid laid over a map so wide and deep (metres), with what was seen before (<see cref="Text"/> of a grid of the
    /// same size; anything else, a save of another map or a broken one, is nothing seen).
    /// </summary>
    public void Open(float width, float depth, string seen = "")
    {
        Columns = Math.Max(1, (int)MathF.Ceiling(width / Cell));
        Rows = Math.Max(1, (int)MathF.Ceiling(depth / Cell));
        _bits = new ulong[(Columns * Rows + 63) / 64];
        Count = 0;
        var head = $"{Columns}x{Rows}:";
        if (!seen.StartsWith(head, StringComparison.Ordinal))
            return;
        Span<byte> bytes = stackalloc byte[_bits.Length * 8];
        if (!Convert.TryFromBase64String(seen[head.Length..], bytes, out var read) || read != (Columns * Rows + 7) / 8)
            return;
        for (var i = 0; i < Columns * Rows; i++)
            if ((bytes[i / 8] >> (i % 8) & 1) != 0)
            {
                _bits[i / 64] |= 1UL << (i % 64);
                Count++;
            }
    }

    /// <summary>Whether a cell is seen; outside the grid nothing is.</summary>
    public bool Seen(int column, int row) =>
        column >= 0 && row >= 0 && column < Columns && row < Rows && (_bits[(row * Columns + column) / 64] >> ((row * Columns + column) % 64) & 1) != 0;

    /// <summary>Whether the cell a place lies in is seen.</summary>
    public bool SeenAt(Vector2 at) => Any && Seen((int)MathF.Floor(at.X / Cell), (int)MathF.Floor(at.Y / Cell));

    /// <summary>Uncovers every cell whose middle lies within <paramref name="radius"/> of a place, and the place's own; whether any was new.</summary>
    public bool Uncover(Vector2 at, float radius)
    {
        if (!Any)
            return false;
        var before = Count;
        var (fromX, toX) = ((int)MathF.Floor((at.X - radius) / Cell), (int)MathF.Floor((at.X + radius) / Cell));
        var (fromY, toY) = ((int)MathF.Floor((at.Y - radius) / Cell), (int)MathF.Floor((at.Y + radius) / Cell));
        var (ownX, ownY) = ((int)MathF.Floor(at.X / Cell), (int)MathF.Floor(at.Y / Cell));
        for (var row = Math.Max(0, fromY); row <= Math.Min(Rows - 1, toY); row++)
            for (var column = Math.Max(0, fromX); column <= Math.Min(Columns - 1, toX); column++)
            {
                var middle = new Vector2((column + 0.5f) * Cell, (row + 0.5f) * Cell);
                if ((column, row) != (ownX, ownY) && Vector2.DistanceSquared(middle, at) > radius * radius)
                    continue;
                var i = row * Columns + column;
                if ((_bits[i / 64] >> (i % 64) & 1) != 0)
                    continue;
                _bits[i / 64] |= 1UL << (i % 64);
                Count++;
            }
        return Count != before;
    }

    /// <summary>
    /// A tick of it: the Locator, alive, uncovers what it sees round it, and a pulse of its scanner not counted yet what the
    /// pulse reaches and more (the pulse went out where the Locator stands: this runs every tick).
    /// </summary>
    internal void Update(World.GameWorld world, StoryRun run)
    {
        if (!Any || world.HeroOf(run.Locator) is not { IsDead: false } locator)
            return;
        Uncover(locator.Position, Sight);
        if (world.Wired?.Heroes.GetValueOrDefault(run.Locator) is not { } state || float.IsNegativeInfinity(state.LocateReadyAt))
            return;
        var pulse = (int)MathF.Round((state.LocateReadyAt - WiredBalance.LocateCooldown) * World.GameWorld.TicksPerSecond);
        if (pulse <= Pulse)
            return;
        Pulse = pulse;
        Uncover(locator.Position, world.ScannerReach(locator) + PulseBeyond);
    }

    /// <summary>What is seen, for the host's save and the next match's options: the grid's size and its cells' bits (base64); empty with nothing seen.</summary>
    public string Text
    {
        get
        {
            if (!Any || Count == 0)
                return "";
            var bytes = new byte[(Columns * Rows + 7) / 8];
            for (var i = 0; i < Columns * Rows; i++)
                if ((_bits[i / 64] >> (i % 64) & 1) != 0)
                    bytes[i / 8] |= (byte)(1 << (i % 8));
            return $"{Columns}x{Rows}:{Convert.ToBase64String(bytes)}";
        }
    }

    public long Fingerprint()
    {
        var hash = new WiredHash();
        hash.Mix(Columns);
        hash.Mix(Rows);
        hash.Mix(Pulse);
        foreach (var word in _bits)
            hash.Mix(unchecked((long)word));
        return hash.Value;
    }
}
