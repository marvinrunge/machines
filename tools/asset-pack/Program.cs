using System.Text.Json;
using Machines.Game;

// The asset pack (game/scripts/AssetPack.cs) from the command line, and the release check. A pack has two parts, each
// a folder with its manifest (build/asset-pack/<variant>/classic: the remake's assets, opened into classic/; build/asset-pack/original: the original's
// files the game reads, opened into game-copy/), which the packaged game downloads from R2 (AssetDownload).
//   pack <classic folder> <game copy> <part folder> [<part>,...]  seals classic/ (or only those top folders; -name leaves one out) with the copy's key
//        [<more folder>]                                             a fourth folder's files go in too (the HD set, tools/release/hd-set.py)
//   pack-original <game copy> <part folder>                       seals the original's files the game reads (AssetPack.OriginalNeeded)
//   unpack <part folder> <game copy or CD 1> <target folder>      opens a part, as the game does with the CD
//   scan <folder> <list.json>                                      lists a folder's asset files with length, SHA-256 and time
//   compare <wanted> <installed> [<part>,...]                     folders, packs or lists: what the installation lacks or has otherwise
//   remote <variant> <pack root> <list.json>                       the variant's list for R2 (AssetDownload.Remote) from
//                                                                  <pack root>/<variant>/classic and <pack root>/original
//   download <variant> <game folder> <CD 1> [<url or folder>]      downloads and opens the assets as the packaged game does
//                                                                  (AssetDownload; default the public R2 bucket)
// compare exits with 1 where anything is missing or different, so a release build can stop on it. The key is made from
// models.bin, pdata/m_green.psb and pdata/roller.psb (GameDisc.Known), read from an installed copy or unpacked from CD 1.
return args switch
{
    ["pack", var classic, var copy, var pack, .. var rest] => Pack(classic, copy, pack, rest.FirstOrDefault(), rest.Skip(1).FirstOrDefault()),
    ["pack-original", var copy, var pack] => PackOriginal(copy, pack),
    ["unpack", var pack, var copy, var target] => Unpack(pack, copy, target),
    ["scan", var folder, var list] => Scan(folder, list),
    ["compare", var wanted, var installed, .. var only] => Compare(wanted, installed, only.FirstOrDefault()),
    ["remote", var variant, var packs, var list] => Remote(variant, packs, list),
    ["download", var variant, var game, var cd, .. var from] => Download(variant, game, cd, from.FirstOrDefault()),
    _ => Usage(),
};

static int Usage()
{
    Console.Error.WriteLine("asset-pack pack <classic> <game copy> <part> [parts] | pack-original <game copy> <part> | unpack <part> <game copy or CD 1> <target> | scan <folder> <list.json> | compare <wanted> <installed> [parts] | remote <variant> <pack root> <list.json> | download <variant> <game folder> <CD 1> [<url or folder>]");
    return 2;
}

static int Remote(string variant, string packs, string list)
{
    var parts = new Dictionary<string, AssetPack.Manifest>();
    foreach (var (part, folder) in new[] { (AssetPack.ClassicPart, Path.Combine(packs, variant, "classic")), (AssetPack.OriginalPart, Path.Combine(packs, "original")) })
    {
        if (AssetPack.Read(folder) is not { } manifest)
        {
            Console.Error.WriteLine($"{folder} has no manifest: seal it first (tools/release/seal-pack.sh)");
            return 1;
        }
        parts[part] = manifest;
    }
    var remote = AssetDownload.Make(variant, DateTime.UtcNow, parts);
    File.WriteAllBytes(list, AssetDownload.Serialize(remote));
    Console.WriteLine($"{variant} {remote.Id}: {remote.Files.Count} files, {remote.Files.Sum(file => file.Size) / 1048576} MiB opened, {remote.SealedSize / 1048576} MiB to download");
    return 0;
}

static int Download(string variant, string game, string cd, string? from)
{
    if (KeyOf(cd) is not { } key)
        return 1;
    Directory.CreateDirectory(game);
    var started = DateTime.UtcNow;
    try
    {
        var plan = AssetDownload.UpdateWith(game, variant, key, AssetDownload.Source(from ?? AssetDownload.Address), Console.WriteLine);
        Console.WriteLine($"done in {(DateTime.UtcNow - started).TotalSeconds:F0} s: {plan.Fetch.Count} files downloaded ({plan.Bytes / 1048576.0:F1} MiB)");
        return 0;
    }
    catch (AssetDownload.DownloadException exception)
    {
        Console.Error.WriteLine($"{exception.Kind}: {exception.Message}");
        return 1;
    }
}

static byte[]? KeyOf(string copy)
{
    if (GameDisc.Check(copy) != GameDisc.Proof.Owned)
    {
        Console.Error.WriteLine($"{copy} is no copy of the game nor its CD 1 (models.bin and the planets checked by GameDisc.Known)");
        return null;
    }
    // CD 1 (a drive, a folder of what is on it or a disc image) unpacks the key's files from its cabinet; a copy has them.
    using var disc = GameDisc.Open(copy);
    return disc is not null ? AssetPack.Key(disc) : AssetPack.Key(copy);
}

// Which top folders of classic/ go into the pack: all; only those named; or, where every name starts with -, all but
// those (the standard download: -meshy,-built leaves the HD models out).
static Func<string, bool>? Parts(string? parts)
{
    var names = parts?.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries) ?? [];
    if (names.Length == 0)
        return null;
    if (names.All(name => name.StartsWith('-')))
    {
        var left = names.Select(name => name[1..]).ToHashSet(StringComparer.OrdinalIgnoreCase);
        return path => !left.Contains(path.Split('/')[0]);
    }
    var only = names.ToHashSet(StringComparer.OrdinalIgnoreCase);
    return path => only.Contains(path.Split('/')[0]);
}

static int Pack(string classic, string copy, string pack, string? parts, string? more)
{
    if (more is not null && !Directory.Exists(more))
    {
        Console.Error.WriteLine($"{more} is not there");
        return 1;
    }
    if (KeyOf(copy) is not { } key)
        return 1;
    var manifest = AssetPack.Build(classic, pack, key, (done, total) => Console.Write($"\rsealing {done}/{total}   "), Parts(parts), more);
    Console.WriteLine($"\rpack {manifest.Id}: {manifest.Files.Count} files, {manifest.Files.Sum(entry => entry.Size) / 1048576} MiB");
    return 0;
}

static int PackOriginal(string copy, string pack)
{
    if (GameDisc.Open(copy) is { } disc)
    {
        disc.Dispose();
        Console.Error.WriteLine($"{copy} is a CD: seal the original's files from a copy installed from it (with CD 2's films in flics)");
        return 1;
    }
    if (KeyOf(copy) is not { } key)
        return 1;
    if (!GameDisc.HasFilms(copy))
        Console.Error.WriteLine($"warning: {copy} has no CD 2 films (flics/podland.smk): the campaign's films will be missing");
    var manifest = AssetPack.Build(copy, pack, key, (done, total) => Console.Write($"\rsealing {done}/{total}   "), AssetPack.OriginalNeeded);
    Console.WriteLine($"\roriginal {manifest.Id}: {manifest.Files.Count} files, {manifest.Files.Sum(entry => entry.Size) / 1048576} MiB");
    return 0;
}

static int Unpack(string pack, string copy, string target)
{
    if (KeyOf(copy) is not { } key)
        return 1;
    Directory.CreateDirectory(target);
    AssetPack.Install(pack, target, key, (done, total) => Console.Write($"\ropening {done}/{total}   "));
    Console.WriteLine($"\ropened into {target}");
    return 0;
}

static IReadOnlyList<AssetPack.Entry> Load(string place) =>
    File.Exists(place)
        ? JsonSerializer.Deserialize<List<AssetPack.Entry>>(File.ReadAllText(place)) ?? []
        : AssetPack.Read(place)?.Files is { } packed ? packed
        : AssetPack.Scan(place);

static int Scan(string folder, string list)
{
    var entries = AssetPack.Scan(folder);
    File.WriteAllText(list, JsonSerializer.Serialize(entries));
    Console.WriteLine($"{entries.Count} files, {entries.Sum(entry => entry.Size) / 1048576} MiB");
    return 0;
}

static int Compare(string wanted, string installed, string? parts)
{
    var only = Parts(parts);
    bool In(AssetPack.Entry entry) => only is null || only(entry.Path);
    var want = Load(wanted).Where(In).ToList();
    var have = Load(installed).Where(In).ToList();
    var differences = AssetPack.Compare(want, have);
    void Show(string what, IReadOnlyList<string> paths, int most)
    {
        if (paths.Count == 0)
            return;
        Console.WriteLine($"{what}: {paths.Count}");
        foreach (var path in paths.Take(most))
            Console.WriteLine($"  {path}");
        if (paths.Count > most)
            Console.WriteLine($"  ... and {paths.Count - most} more");
    }
    // Per top folder first: where the difference is.
    foreach (var group in differences.Missing.Concat(differences.Differing).GroupBy(path => path.Split('/')[0]).OrderBy(group => group.Key))
        Console.WriteLine($"{group.Key}: {group.Count()} missing or different");
    Show("missing", differences.Missing, 40);
    Show("different", differences.Differing, 40);
    Show("more (caches the game made, or left over)", differences.Extra, 10);
    Console.WriteLine(differences.Same ? $"same: all {want.Count} files are there, byte for byte" : "NOT the same");
    return differences.Same ? 0 : 1;
}
