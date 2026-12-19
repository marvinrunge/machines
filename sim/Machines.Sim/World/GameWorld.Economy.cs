using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Navigation;

namespace Machines.Sim.World;

public sealed partial class GameWorld
{
    private void UpdateEconomy()
    {
        foreach (var building in Constructions.Where(c => c.Complete).ToList())
        {
            switch (building.Spec.Type)
            {
                case "POD":
                    // The pod mines a trickle on its own: EXTRACTION_RATE per minute straight into the bank.
                    // Not in Wired, where wrecks are all there is to earn.
                    if (Wired is null)
                        AddBmu(building.Race, (building.Stats.ExtractionRate ?? 0) / 60f * Dt * OreWorth(building.Race));
                    break;

                case "MINE":
                    UpdateMine(building);
                    break;

                case "FACTORY":
                    UpdateFactory(building);
                    break;

                case "HARDWARE_LAB":
                    UpdateLab(building);
                    break;
            }
        }

        RegrowArmour();
    }

    /// <summary>
    /// Whether a building is at work, so its working animation plays, as the original switched it on
    /// (MachLog*::update): factories while they produce, labs while they research, mines while a site fills
    /// them, smelters for ten seconds after ore arrives; beacons, garrisons, pods and missile emplacements once
    /// they stand.
    /// </summary>
    public bool IsWorking(Construction building) => building.Complete && building.Spec.Type switch
    {
        "FACTORY" => building.ProductionQueue.Count > 0,
        "HARDWARE_LAB" or "SOFTWARE_LAB" => building.ResearchQueue.Count > 0,
        "MINE" => building.MineralSite is not null && building.Ore < (building.Stats.Capacity ?? 0),
        "SMELTER" => building.OreDroppedTick is { } dropped && Tick - dropped < 10 * TicksPerSecond,
        _ => true,
    };

    private void UpdateMine(Construction mine)
    {
        // A mine whose site ran dry moves on to another in reach, and one without a site takes one found later
        // (MachLogMine::mineralSiteIsExhausted, newMineralSiteAvailable); it looks once a second.
        if (mine.MineralSite is not { } siteId || Sites[siteId].Ore <= 0)
        {
            if (Tick % TicksPerSecond != mine.Id % TicksPerSecond)
                return;
            var dry = mine.MineralSite;
            var moved = AssignMineralSite(mine);
            if (dry is { } exhausted)
                ReportDryMine(mine, exhausted, moved);
            else if (moved)
                SendVoiceMail(mine.Race, "VID_POD_MINE_SWITCHED_SOURCE");
            if (!moved)
                return;
            siteId = mine.MineralSite!.Value;
        }
        var site = Sites[siteId];
        var room = (mine.Stats.Capacity ?? 0) - mine.Ore;
        var extracted = MathF.Min(MathF.Min((mine.Stats.ExtractionRate ?? 0) / 60f * Dt, room), site.Ore);
        if (extracted <= 0)
            return;
        mine.Ore += extracted;
        site.Ore -= extracted;
    }

    private void UpdateFactory(Construction factory)
    {
        if (factory.ProductionQueue.Count == 0)
            return;

        var key = factory.ProductionQueue[0];
        // A computer saving for a mine builds only what brings money in, and nothing while a mine is being built (MatchOptions.TunedAi);
        // an original AI's factory goes on without drawing on the bank, at the free rate alone (MatchOptions.OriginalAi).
        var helped = OriginalAiPlays(factory.Race);
        var saving = AiHolds(factory.Race) && !Ai.AiController.BuildsWhileSaving(Races[factory.Race], key);
        if (saving && !helped)
            return;
        var item = Data.ResearchTree.Find(key);
        if (item is null)
        {
            Dequeue(factory, 0);
            return;
        }

        // BUILD_RATES BMUs per minute, paid as the machine is built; the price is the research tree's factory price. An
        // original AI's factory that the bank gives less than the free rate makes up the rest for nothing (MachLogFactory::update).
        var price = ResearchTree.FactoryPrice(item, Data.Parm);
        var wanted = MathF.Min((factory.Stats.BuildRate ?? 75) / 60f * Dt, price - factory.ProductionSpent);
        var paid = saving ? 0 : SpendBmu(factory.Race, wanted);
        if (helped)
            paid = MathF.Max(paid, MathF.Min(wanted, MatchOptions.FreeBuildRate * Dt));
        factory.ProductionSpent += paid;
        if (factory.ProductionSpent < price || MaxUnitsExist(factory.Race) || PadBlocked(factory))
            return;

        // The machine is whoever's ordered it (in a race of one player, the race's).
        var owner = factory.ProductionOwner(0);
        Dequeue(factory, 0);
        factory.ProductionSpent = 0;
        // The new machine appears on the pad before the door (MachLogFactory::createNewMachine), unless something
        // stands there, and then walks off it so the next one has room (moveToDeployPoint).
        var pad = factory.EntranceOutside is { } outside && PadClear(outside) ? outside : (Vector2?)null;
        var spawn = pad ?? FreePointNear(factory);
        var machine = AddMachine(factory.Race, spawn, key.Type, key.SubType, key.HardwareLevel, key.WeaponCombo, owner);
        // A disguised factory's machines wear the same disguise (MachLogFactory::createNewMachine).
        machine.DisplayAs = factory.DisplayAs;
        // It comes into the world pumped and alert (MachLogMachine::teleportIntoWorld).
        machine.Alert.Raise(FullAlert);
        // To the assembly point if one is set, else a little way out from the door.
        // With the original's motion: a free place from 5 m round the assembly point, else from 25 m out from the
        // door, 20 m further each time none is found (MachLogFactory::moveToDeployPoint).
        if (Options.OriginalMotion && (factory.AssemblyPoint ?? pad) is { } point)
        {
            var spot = point;
            for (var radius = factory.AssemblyPoint is null ? 25f : 5f; radius < 1000; radius += 20)
            {
                if (FreeSpace(point, point - factory.Position, radius, machine.Radius, out var free, asker: machine))
                {
                    spot = free;
                    break;
                }
            }
            Send(machine, new MoveOrder(spot), spot);
        }
        else if (factory.AssemblyPoint is { } assembly)
        {
            var spot = FreeSpotNear(assembly, MathF.Max(1, machine.Stats.LowClearance));
            Send(machine, new MoveOrder(spot), spot);
        }
        else if (pad is { } at)
        {
            var away = at - factory.Position;
            var deploy = at + (away.LengthSquared() > 0.01f ? Vector2.Normalize(away) : Vector2.UnitX) * 25;
            Send(machine, new MoveOrder(deploy), deploy);
        }
        var score = Races[machine.Race].Score;
        score.MachinesBuilt++;
        if (machine.Spec.Type is "AGGRESSOR" or "ADMINISTRATOR")
            score.MilitaryMachinesBuilt++;
        Raise(new GameEvent(GameEventKind.MachineBuilt, machine.Id, spawn, factory.Id, key.ToString()));
    }

    /// <summary>
    /// A machine on the pad holds the finished one inside; every five seconds, one of the race's standing idle there is
    /// sent aside, to a free place from 15 m round the pad (MachLogFactory::update, moveToDeployPoint with BLOCKING_MACHINE).
    /// </summary>
    private bool PadBlocked(Construction factory)
    {
        if (factory.EntranceOutside is not { } pad)
            return false;
        var blocker = Machines.FirstOrDefault(m => m.Inside is null && !m.IsDead && Vector2.DistanceSquared(m.Position, pad) < 5 * 5);
        if (blocker is null)
            return false;
        if (Tick % (5 * TicksPerSecond) == factory.Id % (5 * TicksPerSecond) && blocker.Race == factory.Race
            && blocker.Order is IdleOrder && !blocker.DrivenByPlayer)
        {
            var spot = pad;
            for (var radius = 15f; radius < 1000; radius += 20)
            {
                if (FreeSpace(pad, pad - factory.Position, radius, blocker.Stats.HighClearance, out var free, asker: blocker))
                {
                    spot = free;
                    break;
                }
            }
            var orderedAt = blocker.OrderedAt;
            Send(blocker, new MoveOrder(spot), spot);
            blocker.OrderedAt = orderedAt;
        }
        return true;
    }

    /// <summary>
    /// A lab's research units a minute (RESEARCH_RATE), summed over the technicians inside: in full for those at a
    /// station, a fifth for any beyond them, and a lab adds 5% for each level above the first (MachLogHardwareLab::totalResearchRate).
    /// </summary>
    public float TotalResearchRate(Construction lab)
    {
        var rates = lab.Technicians.Select(Find<Machine>).OfType<Machine>().OrderBy(t => t.Id).Select(t => t.Stats.ResearchRate ?? 0).ToList();
        var stations = ResearchStations(lab);
        return (rates.Take(stations).Sum() + rates.Skip(stations).Sum() / 5f) * (1 + (lab.Stats.HardwareLevel - 1) * 0.05f);
    }

    private void UpdateLab(Construction lab)
    {
        // Technicians who died inside are gone.
        lab.Technicians.RemoveAll(id => Find<Machine>(id) is null or { IsDead: true });
        // What another lab finished, or a spy stole, leaves the queue wherever it stands in it (MachLogHardwareLab::update);
        // before labs shared research (MatchOptions.SharedResearch) only once it came to the front.
        if (Options.SharedResearch)
            lab.ResearchQueue.RemoveAll(Races[lab.Race].Researched.Contains);
        while (lab.ResearchQueue.Count > 0 && Races[lab.Race].Researched.Contains(lab.ResearchQueue[0]))
            lab.ResearchQueue.RemoveAt(0);
        if (lab.ResearchQueue.Count == 0 || lab.Technicians.Count == 0)
            return;

        var state = Races[lab.Race];
        var key = lab.ResearchQueue[0];
        var item = Data.ResearchTree.Get(key);
        var cost = ResearchCost(lab.Race, item);

        // A hard computer researches half as fast again (MatchOptions.TunedAi), as it earns half as much again.
        var units = TotalResearchRate(lab) / 60f * Dt * (Options.TunedAi && AiPlays(lab.Race) ? MatchOptions.AiResearch(Options.AiLevel) : 1);
        state.ResearchProgress.TryGetValue(key, out var progress);
        units = MathF.Min(units, MathF.Max(0, cost - progress));

        // BUILDING_COST is drawn in step with progress. The original let research run on an empty bank
        // (a stray semicolon in hwlab.cpp); the remake pauses it instead, but for a computer in a skirmish
        // (MatchOptions.TunedAi), which pays what there is and goes on, unless it is saving for a mine.
        var bmu = cost == 0 ? 0 : item.BuildingCost * units / cost;
        if (Options.TunedAi && state.HoldResearch && AiPlays(lab.Race) || bmu > state.Bmu && !(Options.TunedAi && AiPlays(lab.Race)))
            return;
        SpendBmu(lab.Race, bmu);
        state.Score.ResearchUnits += units;
        progress += units;
        state.ResearchProgress[key] = progress;

        if (progress >= cost)
        {
            state.Researched.Add(key);
            state.Score.ItemsResearched++;
            lab.ResearchQueue.RemoveAt(0);
            Raise(new GameEvent(GameEventKind.ResearchComplete, lab.Id, lab.Position, Detail: key.ToString()));
            if (lab.ResearchQueue.Count > 0)
                SendVoiceMail(lab.Race, "VID_TECHNICIAN_RESEARCHING_NEXT");
        }
    }

    /// <summary>Whether a computer of its own plays the race now, not a stand-in for a player who left (Ai.AiController.StandsIn).</summary>
    private bool AiPlays(Race race) => AiControllers.Any(ai => ai.Race == race && !ai.StandsIn);

    /// <summary>Whether the race's computer holds its factories and labs to save for a mine (<see cref="RaceState.Hold"/>).</summary>
    private bool AiHolds(Race race) => Options.TunedAi && Races[race].Hold && AiPlays(race);

    /// <summary>Whether the race's own computer plays it with the 1999 game's help (<see cref="MatchOptions.OriginalAi"/>).</summary>
    private bool OriginalAiPlays(Race race) => Options.OriginalAi && AiPlays(race);

    private void RegrowArmour()
    {
        // Armour grows back by REPAIR_RATE per second up to its maximum; hit points do not.
        foreach (var machine in Machines)
        {
            // None grows on a machine with the virus.
            if (machine.Armour >= machine.MaxArmour || IsInfected(machine))
                continue;
            var rate = machine.Stats.RepairRate;
            // In a Wired match a Marshal nearby has its squad mend faster.
            rate += Wired is not null ? machine.Stats.RepairRate * FieldRepair(machine) : 0;
            machine.ArmourRegen += rate * Dt;
            var whole = (int)machine.ArmourRegen;
            if (whole > 0)
            {
                machine.Armour = Math.Min(machine.MaxArmour, machine.Armour + whole);
                machine.ArmourRegen -= whole;
            }
        }
    }

    /// <summary>A free spot just outside a building for a newly built machine.</summary>
    /// <summary>
    /// The nearest place to <paramref name="point"/> that no machine stands on or is heading for
    /// (MachLogSpacialManipulation::getNearestFreeSpacePoint), searched ring by ring.
    /// </summary>
    internal Vector2 FreeSpotNear(Vector2 point, float clearance) => FreeSpotFor(point, clearance, Mobility.Land);

    /// <summary>
    /// The same for a way of moving that needs room (a big machine on a deck's fine grid): the spot has room for its size
    /// class, so the machine set down there can find its way off it. Other machines are passed over as their own spots. With
    /// <paramref name="sameRoom"/> only a spot in a straight free line from the point counts, never one past a wall.
    /// </summary>
    internal Vector2 FreeSpotFor(Vector2 point, float clearance, Mobility mobility, Machine? self = null, bool sameRoom = false)
    {
        var taken = Machines.Where(m => m.Inside is null && m != self)
            .SelectMany(m => m.Path.Count > 0 ? new[] { m.Position, m.Path[^1] } : [m.Position])
            .ToList();
        bool Free(Vector2 p) => Nav.IsFree(p, mobility) && taken.All(t => Vector2.DistanceSquared(t, p) >= 4 * clearance * clearance)
            && (!sameRoom || Nav.LineOfSight(point, p, Mobility.Land));
        if (Free(point))
            return point;
        for (var ring = 1; ring <= 10; ring++)
        {
            var distance = ring * 2.5f * clearance;
            var steps = 6 * ring;
            for (var step = 0; step < steps; step++)
            {
                var angle = step * MathF.Tau / steps;
                // Wired sends nearly every enemy through here, so a run takes the same bits everywhere; other matches
                // keep the ones their recordings were made with.
                var way = Wired is null ? new Vector2(MathF.Cos(angle), MathF.Sin(angle)) : new Vector2(DetMath.Cos(angle), DetMath.Sin(angle));
                var candidate = point + way * distance;
                if (Free(candidate))
                    return candidate;
            }
        }
        return point;
    }

    /// <summary>A factory pad nothing stands on (the original tested it with a short motion chunk, 5 m clear).</summary>
    private bool PadClear(Vector2 pad) =>
        Nav.IsFree(pad, crossesWater: false) && !Machines.Any(m => m.Inside is null && Vector2.DistanceSquared(m.Position, pad) < 5 * 5);

    private Vector2 FreePointNear(Construction building)
    {
        var (min, max) = building.Footprint;
        var centre = (min + max) / 2;
        for (var ring = 1; ring < 12; ring++)
        {
            var distance = (max - min).Length() / 2 + ring * 4;
            for (var step = 0; step < 16; step++)
            {
                var angle = MathF.PI / 2 + step * MathF.Tau / 16;
                var p = centre + new Vector2(DetMath.Cos(angle), DetMath.Sin(angle)) * distance;
                if (Nav.IsFree(p, crossesWater: false) && !Machines.Any(m => Vector2.DistanceSquared(m.Position, p) < 9))
                    return p;
            }
        }
        return centre;
    }
}
