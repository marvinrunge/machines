using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Story;

namespace Machines.Sim.World;

/// <summary>
/// The Thresher's chase (play test 2026-12-12, P-10). The tester stepped aside into a gap of the clamp row, put his lamp out
/// and stood behind a gantry; the Thresher never came, swept back and forth at the gap's mouth and went back to his round.
/// The gaps and the Nordgang were shut to him by rule, though his body fits them: "maybe a few lanes are too narrow for him
/// by the program, but not at all to the eye". So what looks wide enough for him is, while he hunts one of the trio and in
/// the search after that hunt: he squeezes (<see cref="Machine.Squeeze"/>, <see cref="StorySight.HuntSize"/>), closes in to
/// his fire's reach instead of standing where he first had a shot, searches at the hunt's pace from the last place he saw
/// his quarry and then from one place to look from to the next, and a watchdog moves him on wherever he makes no way.
/// Calmed down he takes his own size again, once he stands where that fits and from where it leads back: his round keeps
/// out of the hiding places as before, and he is never left standing in a gap. Only section 2's stalker on a ship's deck
/// chases so, and not once gate H is open (<see cref="StoryMarks.OwnSize"/>): he never follows into the antechamber.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>Whether a seeker may chase now: section 2's stalker on a ship's deck, until gate H opens.</summary>
    private bool MayChase(StoryRun run, Machine seeker) =>
        Nav.Fine && Deck is not null && StoryStalks(seeker) && !run.Flags.Contains(StoryMarks.OwnSize);

    /// <summary>The chase a machine is on, or is on its way out of; null for any other.</summary>
    public StoryChase? StoryChaseOf(Machine machine) => Story?.Stealth.Chases.GetValueOrDefault(machine.Id);

    /// <summary>Whether a machine with a chase hunts one of the trio now, or searches after such a hunt.</summary>
    private bool Chasing(StoryRun run, Machine machine) => run.Stealth.Chases.ContainsKey(machine.Id) && machine.Order switch
    {
        AttackOrder attack => Find<Machine>(attack.Target) is { } hunted && IsTrioHero(run, hunted),
        SearchOrder search => search.Chase,
        _ => false,
    };

    /// <summary>
    /// A hunt of his is a chase, however it began (he spotted one of the trio, was hit by one, picked one out): from here on
    /// he squeezes. Where he stands now is where he can always go back to; a chase he had not yet come home from keeps its own.
    /// Null when he may not chase.
    /// </summary>
    private StoryChase? Chase(StoryRun run, Machine seeker, Vector2 quarry)
    {
        if (!MayChase(run, seeker))
            return null;
        if (!run.Stealth.Chases.TryGetValue(seeker.Id, out var chase))
        {
            var own = OwnMobilityOf(seeker);
            var home = Nav.IsFree(seeker.Position, own) ? seeker.Position : Nav.NearestFreePoint(seeker.Position, own) ?? seeker.Position;
            run.Stealth.Chases[seeker.Id] = chase = new StoryChase { Home = home, Aim = quarry, ProgressAt = seeker.Position, ProgressSince = Time };
        }
        if (StorySight.HuntSize < OwnMobilityOf(seeker).Size)
            seeker.Squeeze = StorySight.HuntSize;
        return chase;
    }

    /// <summary>
    /// The seam in <see cref="UpdateAttack"/>: chasing, he stands to fire only at a quarry he sees, with a clear shot, within
    /// <see cref="StorySight.ChaseStand"/> metres; otherwise he comes nearer by the way his squeeze finds, straight for it
    /// while he sees it and for where he saw or heard it last when he does not (he does not know where it went).
    /// Before, he stood wherever his guns reached with a clear shot (95 m), beyond the 40 m he fires from, and looked for a
    /// place to shoot from only among those his own size could stand on. True when this moved him.
    /// </summary>
    private bool StoryCloses(Machine machine, Actor target, float range)
    {
        if (Story is not { } run || machine.DrivenByPlayer || target is not Machine hunted || !Chasing(run, machine) || !MayChase(run, machine)
            || run.Sight.Seekers.GetValueOrDefault(machine.Id) is not { } eyes)
            return false;
        if (eyes.Sees.Contains(hunted.Id) && machine.DistanceTo(target) <= MathF.Min(range * FiringRangeShare, StorySight.ChaseStand)
            && ClearShot(machine, target) && machine.Weapons.Any(w => w.FiresAt(target) && WithinTilt(machine, w, target)))
        {
            machine.Path.Clear();
            machine.PathIndex = 0;
            if (!machine.CanTurnUpperBody)
                Face(machine, target.Position);
        }
        else
            Approach(machine, eyes.Sees.Contains(hunted.Id) ? target.Position : eyes.Spot);
        return true;
    }

    /// <summary>
    /// Sends a chaser to the next place to look from for where its quarry was last (<paramref name="aim"/>), until
    /// <paramref name="until"/>; the watchdog counts from now.
    /// </summary>
    private void LookFrom(Machine seeker, StoryChase chase, Vector2 aim, Interrupted? back, float until)
    {
        chase.Aim = aim;
        var place = Lookout(seeker, chase);
        chase.Looked.Add(place);
        (chase.ProgressAt, chase.ProgressSince) = (seeker.Position, Time);
        var orderedAt = seeker.OrderedAt;
        Send(seeker, new SearchOrder(place, until, back, Chase: true), place);
        seeker.OrderedAt = orderedAt;
    }

    /// <summary>
    /// The next place a chaser looks from. First the spot where its quarry was last, when it can stand there. Then, and when
    /// it cannot (a Grunt gone into a duct), the place nearest that spot it can get to with a clear line of its eye to it,
    /// not the nearest place whatever stands between, as the search had it; without any such place the nearest. Each lies
    /// <see cref="StorySight.LookApart"/> metres from those it has looked from already, within <see cref="StorySight.LookReach"/>
    /// of the spot; when it has looked from all of them it starts over.
    /// </summary>
    private Vector2 Lookout(Machine seeker, StoryChase chase)
    {
        var mobility = MobilityOf(seeker);
        var (sx, sy) = Nav.Cell(Nav.IsFree(seeker.Position, mobility) ? seeker.Position : Nav.NearestFreePoint(seeker.Position, mobility) ?? seeker.Position);
        var region = Nav.Region(sx, sy, mobility);
        if (region == 0 || !Nav.OnPlanet(chase.Aim))
            return seeker.Position;
        var (ax, ay) = Nav.Cell(chase.Aim);
        if (chase.Looked.Count == 0 && Nav.Region(ax, ay, mobility) == region)
            return chase.Aim;
        var reach = (int)MathF.Ceiling(StorySight.LookReach / Nav.CellSize);
        var apart = StorySight.LookApart * StorySight.LookApart;
        var places = new List<(float Distance, int X, int Y)>();
        for (var y = Math.Max(0, ay - reach); y <= Math.Min(Nav.Depth - 1, ay + reach); y++)
        {
            for (var x = Math.Max(0, ax - reach); x <= Math.Min(Nav.Width - 1, ax + reach); x++)
            {
                if (Nav.Region(x, y, mobility) != region)
                    continue;
                var centre = Nav.Centre(x, y);
                var distance = Vector2.DistanceSquared(centre, chase.Aim);
                if (distance <= StorySight.LookReach * StorySight.LookReach && chase.Looked.TrueForAll(looked => Vector2.DistanceSquared(looked, centre) >= apart))
                    places.Add((distance, x, y));
            }
        }
        if (places.Count == 0)
        {
            if (chase.Looked.Count == 0)
                return ReachableSpot(seeker, chase.Aim);
            chase.Looked.Clear();
            return Lookout(seeker, chase);
        }
        // Nearest first; of two as near the one further west, then south, so every peer picks the same.
        places.Sort();
        foreach (var (_, x, y) in places)
        {
            if (DeckEyeLine(Nav.Centre(x, y), chase.Aim))
                return Nav.Centre(x, y);
        }
        return Nav.Centre(places[0].X, places[0].Y);
    }

    /// <summary>
    /// The chases' part of the story's tick, after the seekers have looked: the watchdog of each hunt and search; a chase
    /// called off (gate H opens, the sneaking ends, he is blinded) is put down; and one that has calmed down takes its own
    /// size again where that fits and leads home, walking out first if it stands idle where only its squeeze reaches.
    /// </summary>
    private void UpdateChases(StoryRun run)
    {
        foreach (var (id, chase) in run.Stealth.Chases.ToList())
        {
            if (Find<Machine>(id) is not { IsDead: false } machine)
            {
                run.Stealth.Chases.Remove(id);
                continue;
            }
            if (Chasing(run, machine))
            {
                if (MayChase(run, machine))
                {
                    WatchChase(machine, chase);
                    continue;
                }
                CallOff(machine, chase);
            }
            if (machine.Squeeze is null || HomeAgain(machine, chase))
            {
                EndSqueeze(machine);
                run.Stealth.Chases.Remove(id);
            }
            else if (machine.Order is IdleOrder && !machine.DrivenByPlayer)
                Send(machine, new MoveOrder(chase.Home), chase.Home);
        }
    }

    /// <summary>
    /// His watchdog (<see cref="StorySight.ChaseStall"/>): a hunt or a search's walk that has made no way and had nothing in
    /// its sights for that long (the quarry behind something he cannot pass, or seen where he can neither get to nor fire)
    /// goes on from another place to look from. Looking about at a place, and firing, are what he came for.
    /// </summary>
    private void WatchChase(Machine machine, StoryChase chase)
    {
        var busy = machine.Order is SearchOrder { Since: not null } || Time - GunneryOf(machine).LastAimed < 2 * Dt;
        if (busy || Vector2.DistanceSquared(machine.Position, chase.ProgressAt) >= StorySight.ChaseStep * StorySight.ChaseStep)
        {
            (chase.ProgressAt, chase.ProgressSince) = (machine.Position, Time);
            return;
        }
        if (Time - chase.ProgressSince < StorySight.ChaseStall)
            return;
        // A search whose time is up gives up here.
        if (machine.Order is SearchOrder over && Time >= over.Until)
        {
            EndSearch(machine, over);
            return;
        }
        var (back, until) = machine.Order switch
        {
            SearchOrder search => (search.Back, search.Until),
            AttackOrder attack => (attack.Back, Time + StorySight.ChaseSearchFor),
            _ => (null, Time),
        };
        // Not from here again: where he stands counts as looked from.
        chase.Looked.Add(machine.Position);
        LookFrom(machine, chase, chase.Aim, back, until);
    }

    /// <summary>A chase that may not go on: he is calm at once and takes up what the hunt broke off, or goes back to where it began.</summary>
    private void CallOff(Machine machine, StoryChase chase)
    {
        var back = machine.Order switch { AttackOrder attack => attack.Back, SearchOrder search => search.Back, _ => null };
        if (StorySeekerOf(machine.Id) is { } eyes)
        {
            (eyes.Suspicion, eyes.Wary) = (0, false);
            Tell(StorySightKind.Calm, eyes);
        }
        if (back is not null)
            TakeUpAgain(machine, back);
        else
            Send(machine, new MoveOrder(chase.Home), chase.Home);
    }

    /// <summary>
    /// Whether a chaser stands where its own size fits and from where that leads back to where the chase began: the row's
    /// gaps and the Nordgang hold pockets wide enough for him to stand in, and no way out of them at his own size.
    /// </summary>
    private bool HomeAgain(Machine machine, StoryChase chase)
    {
        var own = OwnMobilityOf(machine);
        var (x, y) = Nav.Cell(machine.Position);
        var here = Nav.Region(x, y, own);
        if (here == 0)
            return false;
        var (hx, hy) = Nav.Cell(chase.Home);
        var home = Nav.Region(hx, hy, own);
        return home == 0 || here == home;
    }

    /// <summary>He takes his own size again; the rest of his way was found for the squeeze, so he finds it anew.</summary>
    private void EndSqueeze(Machine machine)
    {
        if (machine.Squeeze is null)
            return;
        machine.Squeeze = null;
        if (machine.PathIndex >= machine.Path.Count)
            return;
        var goal = machine.Path[^1];
        machine.Path.Clear();
        machine.PathIndex = 0;
        machine.Path.AddRange(Nav.FindPath(machine.Position, goal, MobilityOf(machine)));
    }

    /// <summary>
    /// Whether nothing of the deck his 9-m eye cannot look over, a wall or a high stack, lies between two points (the metre
    /// at either end aside). Without a deck everything is clear.
    /// </summary>
    private bool DeckEyeLine(Vector2 from, Vector2 to)
    {
        if (Deck is not { } deck)
            return true;
        var length = Vector2.Distance(from, to);
        if (length <= 2)
            return true;
        var samples = (int)MathF.Ceiling(length / 0.5f);
        for (var i = 1; i < samples; i++)
        {
            var at = Vector2.Lerp(from, to, i / (float)samples);
            if (Vector2.Distance(at, from) < 1 || Vector2.Distance(at, to) < 1)
                continue;
            if (deck.Cell((int)MathF.Floor(at.X), (int)MathF.Floor(at.Y)) is DeckCell.Wall or DeckCell.High)
                return false;
        }
        return true;
    }
}
