// The bench of the team mode Arena. "maps" surveys the original planets for ground that offers two separate ways between two
// opposite places; "stats" lists what the machines, weapons and buildings bring that the arena uses.
//   dotnet run -c Release --project tools/arena-bench -- maps [picture folder] [scenario]
// "check" says whether an arena's places suit its ground, "play" has bots play whole matches over many seeds, "log" tells one:
//   ... -- check <scenario> [picture] | play <scenario> [seeds] [bots] | log <scenario> <seed> [bots]
using Machines.ArenaBench;
using Machines.Sim;

var repo = AppContext.BaseDirectory;
while (!File.Exists(Path.Combine(repo, "Machines.sln")))
    repo = Path.GetDirectoryName(repo) ?? throw new InvalidOperationException("run inside the repository");
var data = GameData.Load(Path.Combine(repo, "data", "original"));
if (args is ["maps", ..])
    MapSurvey.Run(data, args.Length > 1 ? args[1] : null, args.Length > 2 ? args[2] : null);
else if (args is ["stats", ..])
{
    foreach (var c in Machines.Sim.Survival.WiredCatalogue.Chassis)
    {
        var l = data.Parm.Machine(c.TypeName).Level(c.Level);
        Console.WriteLine($"{c.Id,-11} hp {l.HitPoints,4} arm {l.Armour,4} rep {l.RepairRate,5} speed {l.Speed,5} rot {l.RotationSpeed,5} body {l.BodyTurnRate,5} acc {l.Accuracy,3} scan {l.ScannerRange,4} r {l.LowClearance:0.0} {l.Locomotion}");
    }
    foreach (var w in Machines.Sim.Survival.WiredCatalogue.Weapons)
    {
        var s = data.Parm.Weapon(w.Id);
        Console.WriteLine($"{w.Id,-16} {w.Size,-6} dmg {s.Damage}x{s.BurstRounds} reload {s.ReloadTime} range {s.Range} dps {s.Damage * Math.Max(1, s.BurstRounds) / s.ReloadTime:0.0} load {w.Load} power {w.Power} price {w.Price}");
    }
    foreach (var (type, level) in new[] { ("POD", 1), ("FACTORY MILITARY", 1), ("FACTORY MILITARY", 3), ("GARRISON", 1), ("MISSILE_EMPLACEMENT TURRET", 2), ("MISSILE_EMPLACEMENT TURRET", 3), ("BEACON", 1) })
    {
        try
        {
            var l = data.Parm.Construction(type).Level(level);
            Console.WriteLine($"{type} {level}: hp {l.HitPoints} arm {l.Armour} rep {l.RepairRate} cost {l.Cost} " + string.Join(" ", l.Geometry.Where(g => g.Keyword is "BOUNDARY" or "ENTRANCE").Select(g => g.Keyword + "(" + string.Join(",", g.Args) + ")")));
        }
        catch (Exception e) { Console.WriteLine(type + ": " + e.Message); }
    }
}
else if (args is ["check", var scenario, ..])
    return MapCheck.Run(data, scenario, Machines.Sim.Survival.ArenaCatalogue.Ground(scenario)?.Planet ?? scenario, args.Length > 2 ? args[2] : null);
else if (args is ["play", var ground, ..])
    Matches.Run(repo, ground, args.Length > 2 ? int.Parse(args[2]) : 20, args.Length > 3 ? Enum.Parse<Machines.Sim.Survival.ArenaBots>(args[3], true) : Machines.Sim.Survival.ArenaBots.Normal);
else if (args is ["log", var field, var seed, ..])
    Matches.Tell(data, repo, field, int.Parse(seed), args.Length > 3 ? Enum.Parse<Machines.Sim.Survival.ArenaBots>(args[3], true) : Machines.Sim.Survival.ArenaBots.Normal);
return 0;
