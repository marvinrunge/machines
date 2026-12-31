using System.Security.Cryptography;
using Machines.Game;

// The lists the game updates itself by (GameUpdate).
//   list <release folder> <standard|experimental> <windows|linux> <version> <commit> <NOTES.md>
//       writes game-files.json into the folder: last, once every other file is there
//   newkey <file>                 makes the signing key once and prints its public half for GameUpdate.PublicKey
//   sign <key> <list> <signed>    signs a list and checks it with the public key in the game
//   compare <old list> <new list> what an update from one to the other downloads
//   prepare <game folder> <server or folder>   looks for an update and stages it, as the game does
switch (args)
{
    case ["list", var folder, var variant, var system, var version, var commit, var notes]:
    {
        HashSet<string> programs = ["Machines.x86_64", "Machines.Relay", "Machines.Updater", "createdump"];
        List<GameUpdate.GameFile> files = [];
        foreach (var path in Directory.EnumerateFiles(folder, "*", SearchOption.AllDirectories).Order(StringComparer.Ordinal))
        {
            var name = Path.GetRelativePath(folder, path).Replace('\\', '/');
            if (name == GameUpdate.ListName)
                continue;
            using var stream = File.OpenRead(path);
            var (chunks, sha, size) = GameUpdate.Chunks(stream);
            files.Add(new GameUpdate.GameFile(name, size, sha, programs.Contains(Path.GetFileName(name)) || name.EndsWith(".sh"), chunks));
        }
        // What is new: the notes' paragraph "New in <version>", without Markdown's signs.
        var lines = File.ReadAllLines(notes);
        var first = Array.FindIndex(lines, line => line.StartsWith($"**New in {version}:"));
        var news = first < 0 ? "" : string.Join('\n', lines.Skip(first).TakeWhile(line => line.Trim().Length > 0)).Replace("**", "");
        var start = system == "windows" ? "Machines.exe" : "Machines.x86_64";
        if (files.All(file => file.Path != start) || files.All(file => !file.Path.StartsWith("Machines.Updater")))
            return Fail($"{folder} has no {start} or no Machines.Updater");
        var release = new GameUpdate.Release(GameUpdate.Format, variant, system, version, commit, news, start, files);
        var body = GameUpdate.Serialize(release);
        if (GameUpdate.Parse(body) is null)
            return Fail("the list does not read back");
        File.WriteAllBytes(Path.Combine(folder, GameUpdate.ListName), body);
        Console.WriteLine($"{GameUpdate.ListName}: {files.Count} files, {files.Sum(file => file.Size) / 1e6:F0} MB, {files.Sum(file => file.Chunks.Count)} chunks, news {news.Length} letters");
        return 0;
    }
    case ["newkey", var file]:
    {
        if (File.Exists(file))
            return Fail($"{file} is there already");
        using var key = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        File.WriteAllText(file, key.ExportPkcs8PrivateKeyPem() + "\n");
        if (!OperatingSystem.IsWindows())
            File.SetUnixFileMode(file, UnixFileMode.UserRead | UnixFileMode.UserWrite);
        Console.WriteLine(Convert.ToBase64String(key.ExportSubjectPublicKeyInfo()));
        return 0;
    }
    case ["sign", var file, var list, var signed]:
    {
        using var key = ECDsa.Create();
        key.ImportFromPem(File.ReadAllText(file));
        var body = File.ReadAllBytes(list);
        if (GameUpdate.Parse(body) is not { } release)
            return Fail($"{list} is no list of a game");
        var result = GameUpdate.Sign(body, key);
        if (GameUpdate.Verified(result, GameUpdate.PublicKey) is null)
            return Fail("the key is not the one this game knows (GameUpdate.PublicKey)");
        File.WriteAllBytes(signed, result);
        Console.WriteLine($"signed: {release.Variant} {release.System} {release.Version} ({release.Commit}), {release.Files.Count} files");
        return 0;
    }
    case ["compare", var from, var to]:
    {
        var (a, b) = (GameUpdate.Parse(File.ReadAllBytes(from))!, GameUpdate.Parse(File.ReadAllBytes(to))!);
        var there = a.Files.SelectMany(file => file.Chunks).Select(chunk => chunk.Sha256).ToHashSet();
        var all = b.Files.SelectMany(file => file.Chunks).DistinctBy(chunk => chunk.Sha256).ToList();
        var fresh = all.Where(chunk => !there.Contains(chunk.Sha256)).ToList();
        Console.WriteLine($"{a.Version} to {b.Version}: {fresh.Count} of {all.Count} chunks, {fresh.Sum(chunk => (long)chunk.Packed) / 1e6:F1} of {all.Sum(chunk => (long)chunk.Packed) / 1e6:F1} MB");
        foreach (var file in b.Files.Select(file => (file.Path, New: file.Chunks.Where(chunk => !there.Contains(chunk.Sha256)).Sum(chunk => (long)chunk.Packed))).OrderByDescending(file => file.New).Take(12).Where(file => file.New > 0))
            Console.WriteLine($"  {file.New / 1e6,8:F1} MB  {file.Path}");
        return 0;
    }
    case ["prepare", var root, var address]:
    {
        var source = AssetDownload.Source(address);
        if (await GameUpdate.Look(root, source) is not { } offer)
            return Fail("no update");
        Console.WriteLine($"{offer.Installed.Version} to {offer.Release.Version}, about {offer.Bytes / 1e6:F1} MB");
        var clock = System.Diagnostics.Stopwatch.StartNew();
        await GameUpdate.Prepare(root, offer, source, _ => { });
        Console.WriteLine($"staged in {clock.Elapsed.TotalSeconds:F0} s");
        return 0;
    }
    default:
        return Fail("see Program.cs");
}

static int Fail(string why)
{
    Console.Error.WriteLine(why);
    return 1;
}
