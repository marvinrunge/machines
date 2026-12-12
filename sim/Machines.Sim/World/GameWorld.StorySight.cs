using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Story;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// The story's stealth (docs/STORY.md, Horror-Level; plan WP-D). The ship's machines do not see the trio as machines see
/// each other elsewhere (anything within the scanner's reach): a seeker sees a hero only with a clear line to it, and only
/// when the hero is lit (by a searchlight's beam, a lit room, its own lamp) or near enough to touch; a searchlight (the
/// Thresher) sees only inside its cone. What it does not see it may hear, by the hero's signature: how loud and visible it
/// is (still and dark all but nothing, more moving, with the lamp, after a shot, the scanner's pulse or a hack's alarm, the
/// Grunts' wheels twice as loud). What a seeker sees or hears makes it suspicious; at full suspicion it hunts what it sees,
/// or searches where it heard it, and a hunt that loses sight of its quarry searches where it was last seen
/// (<see cref="SearchOrder"/>), then takes up its round again. Being hit always gives the shooter away.
/// <para>
/// A fair hunt (docs/STORY.md, Technische Notizen of the prologue): a seeker that spots a hero calls the others near it by
/// data link (<see cref="Call"/>; while the trio still sneaks the ship stays alert for a while, <see cref="StoryMarks.Alert"/>);
/// it draws before it fires and holds its fire beyond <see cref="StorySight.FireReach"/> (<see cref="StoryHoldsFire"/>),
/// its hits on the trio weigh <see cref="StorySeeker.Harm"/>, and a caller (the Commander) never fires at all.
/// </para>
/// <para>
/// The seams, as the Phantom's shadow has them (GameWorld.WiredShadow): <see cref="NearestEnemy"/> passes over a hero its
/// seeker has not spotted, a patrol stops when wary and dwells at its points, a hit tells who fired. The lamps of the
/// machines and the deck's light groups are the sim's here, so the view follows them. Nothing here runs without
/// <see cref="Story"/>: no other match is touched.
/// </para>
/// </summary>
public sealed partial class GameWorld
{
    // ---- lights and lamps ----------------------------------------------------------------------------

    /// <summary>The deck's light groups with the zones they light, worked out once (the deck never changes).</summary>
    private List<(string Group, DeckZone Zone)>? _storyLightZones;

    /// <summary>How a light group of the deck is lit now: "on", "off" or "emergency" (as the deck starts it, until the story switches it); null for no such group.</summary>
    public string? StoryLightState(string group) =>
        Story?.Sight.Lights.TryGetValue(group, out var state) == true ? state : Deck?.Lights.FirstOrDefault(l => l.Name == group)?.State;

    /// <summary>
    /// Lights a group of the deck's lamps (LIGHTS) "on", "off" or "emergency", as the director does when the power fails or
    /// a room's lamps come up: the seekers see by it, and the view follows. False for an unknown group or state.
    /// </summary>
    public bool SetStoryLights(string group, string state)
    {
        if (Story is not { } run || Deck?.Lights.Any(l => l.Name == group) != true || state is not ("on" or "off" or "emergency"))
            return false;
        run.Sight.Lights[group] = state;
        return true;
    }

    /// <summary>How the deck is lit at a point: "on" if a lit group's zone holds it, else "emergency" if a red one does, else "off".</summary>
    public string StoryLightAt(Vector2 point)
    {
        if (Deck is not { } deck)
            return "off";
        _storyLightZones ??= [.. deck.Lights.Select(l => (l.Name, deck.Zone(l.Zone))).Where(l => l.Item2 is not null).Select(l => (l.Name, l.Item2!))];
        var best = "off";
        foreach (var (group, zone) in _storyLightZones)
        {
            if (!zone.Contains(point))
                continue;
            var state = StoryLightState(group);
            if (state == "on")
                return "on";
            if (state == "emergency")
                best = "emergency";
        }
        return best;
    }

    /// <summary>
    /// Whether a machine's lamp shines in the story: as the story switched it (the director, a hero's Lamp key), else the
    /// Locator's on, a machine hanging switched off in a clamp of the deck (the dark rows, Ike and Bob before they wake) off,
    /// and any other on. Outside a story every lamp may shine (the view lights them by the dark alone).
    /// </summary>
    public bool StoryLampOn(int id)
    {
        if (Story is not { } run)
            return true;
        if (run.Sight.Lamps.TryGetValue(id, out var on))
            return on;
        if (Find<Machine>(id) is not { } machine)
            return true;
        if (run.Seats.Count > 0 && HeroOf(run.Locator)?.Id == id)
            return true;
        if (Deck is not { } deck)
            return true;
        _storyClamps ??= [.. deck.Markers.Where(m => m.Tags.Contains("clamp")).Select(m => m.Position)];
        foreach (var clamp in _storyClamps)
        {
            if (Vector2.DistanceSquared(clamp, machine.Position) < ClampReach * ClampReach)
                return false;
        }
        // A Grunt of the trio that has not switched its own lamp keeps it as the Locator does: the Locator dims its lamp to
        // sneak, and the Grunts' on behind it gave the trio away all the same (docs/STORY.md, Schleichen: the group has to
        // keep together). One whose seat pressed its own Lamp key keeps its own (run.Sight.Lamps, above).
        if (run.Seats.Count > 0 && CompanionSeat(machine) is not null && HeroOf(run.Locator) is { } locator)
            return StoryLampOn(locator.Id);
        return true;
    }

    /// <summary>Where the deck's clamps hold their machines, worked out once.</summary>
    private Vector2[]? _storyClamps;

    /// <summary>How near a clamp's marker a machine hangs in it, metres.</summary>
    private const float ClampReach = 1.5f;

    /// <summary>Switches a machine's lamp for the story (the director: the scare machine's lamp comes on); null leaves it to <see cref="StoryLampOn"/>'s rule again.</summary>
    public void SetStoryLamp(int id, bool? on)
    {
        if (Story is not { } run)
            return;
        if (on is { } value)
            run.Sight.Lamps[id] = value;
        else
            run.Sight.Lamps.Remove(id);
    }

    internal string? SwitchStoryLamp(StoryLampCommand command)
    {
        var run = Story!;
        var player = command.Issuer ?? run.Locator;
        if (!run.Seats.Contains(player))
            return "only the trio has lamps";
        if (HeroOf(player) is not { } hero)
            return "the hero is down";
        run.Sight.Lamps[hero.Id] = command.On ?? !StoryLampOn(hero.Id);
        return null;
    }

    // ---- the heroes' signature -----------------------------------------------------------------------

    /// <summary>How loud and visible a hero of the story is this tick (0.05 still and dark, up to about 3 after a shot with the lamp on); 0 for any other.</summary>
    public float StorySignature(int hero) => Story?.Sight.Signatures.GetValueOrDefault(hero) ?? 0;

    /// <summary>The trio's heroes the ship can find: standing, out on the deck, neither asleep in a clamp nor lying down, in seat order.</summary>
    private List<(PlayerId Seat, WiredState State, Machine Hero)> StoryQuarries(StoryRun run)
    {
        var heroes = new List<(PlayerId, WiredState, Machine)>();
        foreach (var seat in run.Seats)
        {
            if (Wired?.Heroes.GetValueOrDefault(seat) is not { } state || HeroOf(state) is not { Inside: null } hero
                || run.Flags.Contains(StoryMarks.Dormant(seat)) || run.Flags.Contains(StoryMarks.Down(seat)))
                continue;
            heroes.Add((seat, state, hero));
        }
        return heroes;
    }

    private void UpdateSignatures(StoryRun run, List<(PlayerId Seat, WiredState State, Machine Hero)> heroes)
    {
        var sight = run.Sight;
        var standing = new HashSet<int>();
        foreach (var (seat, state, hero) in heroes)
        {
            standing.Add(hero.Id);
            var was = sight.Last.TryGetValue(hero.Id, out var last) ? last : hero.Position;
            // Moving counts against the walk of stage 6 (StorySight.MovingAt): walking at that pace is as loud as moving ever
            // was, the trio's walk now (StoryDrive.Walk, half of it) half as loud, and the sprint's whining drive is louder on
            // top, so in the dark decks walking stays the way to go.
            var drive = run.Drives.Of.GetValueOrDefault(hero.Id);
            // In section 2 the walk itself is the whole of moving (design-stealth §3.2): a walking Grunt is heard through a
            // gap of the row, a creeping one not.
            var stealth = run.Flags.Contains(StoryMarks.Stealth);
            var loud = drive is null ? 1 : stealth ? StoryDrive.Walk : StorySight.MovingAt;
            var top = hero.Stats.Speed * loud;
            var share = Math.Clamp(Vector2.Distance(was, hero.Position) / Dt / MathF.Max(loud, top), 0, 1);
            var wheels = hero.Stats.Locomotion == Locomotion.Wheels ? StorySight.Wheels : 1;
            var signature = StorySight.Still + StorySight.Moving * share * wheels * (drive is { Creeping: true } ? StoryDrive.Creep : 1);
            // Putting a Grunt back together rattles (design-stealth §3.4).
            if (stealth && run.Crew.Holding.TryGetValue(seat.Value, out var holding) && holding.StartsWith(SeatTarget, StringComparison.Ordinal))
                signature += StorySight.Reassembly;
            if (drive is { Sprinting: true } && share > 0)
                signature += StorySight.Sprint * share * wheels;
            if (StoryLampOn(hero.Id))
                signature += StorySight.Lamp;
            if (Time - state.LastShotAt < StorySight.ShotFor)
                signature += StorySight.Shot;
            if (Time - (state.LocateReadyAt - WiredBalance.LocateCooldown) < StorySight.PulseFor)
                signature += StorySight.Pulse;
            if (run.Hacks.LastAlarmBy == seat && run.Hacks.LastAlarmTick >= 0 && (Tick - run.Hacks.LastAlarmTick) * Dt < StorySight.TracedFor)
                signature += StorySight.Traced;
            // A honk (the companions' distraction) is heard as far as its loudness carries, and drawn to its maker.
            if (run.Crew.Noises.LastOrDefault(n => n.Source == hero.Id) is { } noise && (Tick - noise.Tick) * Dt < StorySight.NoiseFor)
                signature += StorySight.Noise * noise.Loudness;
            sight.Signatures[hero.Id] = signature;
            sight.Last[hero.Id] = hero.Position;
        }
        foreach (var gone in sight.Signatures.Keys.Where(id => !standing.Contains(id)).ToList())
        {
            sight.Signatures.Remove(gone);
            sight.Last.Remove(gone);
        }
    }

    // ---- the seekers -----------------------------------------------------------------------------------

    /// <summary>What the story keeps of a seeker's eyes and suspicion; null for a machine that is none (yet).</summary>
    public StorySeeker? StorySeekerOf(int id) => Story?.Sight.Seekers.GetValueOrDefault(id);

    /// <summary>
    /// Makes a machine a seeker of the story (every fighting machine of the ship's becomes one on its first tick by itself):
    /// the Thresher (Reaper 4) with a searchlight and, in the prologue, nothing can hurt it. The director may change both,
    /// and blind a machine switched off in a clamp row.
    /// </summary>
    public StorySeeker StoryWatch(Machine machine)
    {
        var run = Story ?? throw new InvalidOperationException("only a story has seekers");
        var sight = run.Sight;
        if (sight.Seekers.TryGetValue(machine.Id, out var known))
            return known;
        var thresher = machine.Spec.TypeName == "AGGRESSOR ASSASSIN" && machine.Stats.HardwareLevel == 4;
        var prologue = run.Options.Chapter == StoryOptions.Prologue;
        // Act 1's Schlepper stalks as the Thresher does, but blind (no lamp: Act1 puts it out) and by ear, and he cannot be
        // put down: his eye's rules are the stalker's (StalkerPerceives), his catch the director's (Act1, caught).
        var schlepper = Act1.IsSchlepper(run, machine.Id);
        // Act 1's guards of the stern field carry searchlights, and sneaking in the crater is the Thresher's game again.
        var guard = Act1.IsGuard(run, machine.Id);
        var seeker = new StorySeeker(machine.Id)
        {
            Searchlight = thresher || schlepper || guard,
            Unkillable = thresher && prologue || schlepper,
            // The horror of the decks draws fast and hits whole; the Commander leads his squad and leaves the killing to it.
            Draw = thresher ? StorySight.ThresherDraw : StorySight.Draw,
            Harm = thresher ? 1 : StorySight.HunterHarm,
            // ... and aims worse the further off the trio is, so that one caught close dies and one far off can run.
            Wild = thresher,
            Caller = prologue && machine.Spec.TypeName == "ADMINISTRATOR COMMANDER",
        };
        sight.Seekers[machine.Id] = seeker;
        return seeker;
    }

    /// <summary>Whether a machine of another race than the trio's watches for it by itself: it fights, is the trio's enemy, and nobody drives it.</summary>
    private bool WatchesByItself(StoryRun run, Machine machine) =>
        !machine.IsDead && (machine.CanFight || Act1.IsSchlepper(run, machine.Id)) && !machine.DrivenByPlayer && machine.Race != run.Options.Race
        && AreEnemies(machine.Race, run.Options.Race);

    /// <summary>How suspicious the most suspicious seeker is of a hero (0 to 1): the HUD's ticker and the music's threat.</summary>
    public float StorySuspicionOf(int hero) =>
        Story?.Sight.Seekers.Values.Where(s => s.Quarry == hero).Select(s => s.Suspicion).DefaultIfEmpty(0).Max() ?? 0;

    /// <summary>
    /// What <paramref name="seeker"/> makes of <paramref name="hero"/> now (<see cref="StoryGlimpse"/>). Within its reach (half
    /// its scanner's in the deck's dark, all of it with night eyes: its own, or a commander within 100 m) and with a clear line
    /// it sees the hero when lit: by its own searchlight's beam within 40 m, a lit room, the hero's lamp, or within 15 m a
    /// room's emergency light; a searchlight looks only inside its cone (25° either way of where its upper body points). Nearer
    /// than touch (6 m, widened by the signature) it sees it whatever the light or way it looks. Otherwise it hears it within
    /// 30 m a point of signature, half that through a wall. Changes nothing.
    /// </summary>
    public StoryGlimpse StoryPerceives(Machine seeker, Machine hero)
    {
        if (Story is not { } run || seeker.IsDead || hero.IsDead || hero.Inside is not null || seeker.Inside is not null)
            return StoryGlimpse.None;
        var eyes = run.Sight.Seekers.GetValueOrDefault(seeker.Id);
        if (eyes?.Blind == true)
            return StoryGlimpse.None;
        // Section 2's Thresher looks by its own rule (GameWorld.StoryStealth).
        if (eyes is { Searchlight: true } && run.Flags.Contains(StoryMarks.Stealth))
            return StalkerPerceives(run, seeker, hero);
        var signature = StorySignature(hero.Id);
        var distance = Vector2.Distance(seeker.Position, hero.Position);
        var nightEyes = seeker.Stats.NightVision || CommanderFor(seeker) is { } commander && Vector2.Distance(commander.Position, seeker.Position) < 100;
        // Open ground by day (act 2, StoryMarks.Daylight): the trio is lit as anything is, and seen as far as the scanner reaches.
        var daylight = run.Flags.Contains(StoryMarks.Daylight) && !run.Flags.Contains(StoryMarks.Stealth);
        var reach = seeker.Stats.ScannerRange * (nightEyes || daylight ? 1 : 0.5f);
        var touch = StorySight.Touch * (1 + signature) + hero.Radius;
        var hearing = StorySight.Hearing * signature;
        if (distance > MathF.Max(reach, MathF.Max(touch, hearing)))
            return StoryGlimpse.None;
        var clear = ClearShot(seeker, hero);
        if (clear && distance <= touch)
            return StoryGlimpse.Seen;
        if (clear && distance <= reach && (eyes is not { Searchlight: true } || InBeam(seeker, hero)))
        {
            var light = StoryLightAt(hero.Position);
            var lit = daylight || nightEyes || light == "on" || StoryLampOn(hero.Id)
                || eyes is { Searchlight: true } && distance <= StorySight.BeamLength && StoryLampOn(seeker.Id)
                || light == "emergency" && distance <= StorySight.Dim;
            if (lit)
                return StoryGlimpse.Seen;
        }
        return distance <= (clear ? hearing : hearing / 2) ? StoryGlimpse.Heard : StoryGlimpse.None;
    }

    /// <summary>Whether a hero stands inside a searchlight's cone: within its half-angle of where the seeker's upper body points.</summary>
    private bool InBeam(Machine seeker, Machine hero)
    {
        var way = hero.Position - seeker.Position;
        if (way.LengthSquared() < 0.01f)
            return true;
        var off = MathF.IEEERemainder(DetMath.Atan2(way.Y, way.X) - GunHeading(seeker), 2 * MathF.PI);
        return MathF.Abs(off) <= StorySight.BeamHalfAngle * MathF.PI / 180;
    }

    /// <summary>
    /// The seam in <see cref="NearestEnemy"/>: a machine of the ship's picks out a hero of the trio only once it has spotted it
    /// (full suspicion) and sees it now. Anything else, and any other pair, it picks out as ever.
    /// </summary>
    private bool StoryHides(Actor from, Actor target)
    {
        if (Story is not { } run || target is not Machine hero || hero.Race != run.Options.Race || from is not Machine seeker || seeker.Race == run.Options.Race
            || !run.Seats.Any(seat => Wired?.Heroes.GetValueOrDefault(seat)?.Hero == hero.Id))
            return false;
        return run.Sight.Seekers.GetValueOrDefault(seeker.Id) is not { Suspicion: >= 1 } eyes || !eyes.Sees.Contains(hero.Id);
    }

    /// <summary>
    /// A tick of the story's stealth, first in the story's tick so the director reads what came of it: the heroes'
    /// signatures, new seekers watched and gone ones forgotten, then each seeker in id order looks and listens, grows more
    /// or less suspicious, and hunts, searches, loses its quarry or calms down.
    /// </summary>
    private void UpdateSight()
    {
        var run = Story!;
        var sight = run.Sight;
        sight.News.RemoveAll(news => news.Tick != Tick);
        var heroes = StoryQuarries(run);
        UpdateSignatures(run, heroes);
        foreach (var machine in Machines.Where(m => !sight.Seekers.ContainsKey(m.Id) && WatchesByItself(run, m)).OrderBy(m => m.Id).ToList())
            StoryWatch(machine);
        foreach (var gone in sight.Seekers.Keys.Where(id => Find<Machine>(id) is not { IsDead: false }).ToList())
            sight.Seekers.Remove(gone);

        var spotted = false;
        // The ship alert after a call while the trio sneaks: suspicion lingers (StoryMarks.Alert).
        var alert = StoryMarks.Alerted(run, Time);
        foreach (var eyes in sight.Seekers.Values)
        {
            var seeker = Find<Machine>(eyes.Id)!;
            eyes.Sees.Clear();
            var (glimpse, quarry) = (StoryGlimpse.None, (Machine?)null);
            if (!eyes.Blind && !seeker.DrivenByPlayer && seeker.Inside is null)
            {
                foreach (var (_, _, hero) in heroes)
                {
                    var now = StoryPerceives(seeker, hero);
                    if (now == StoryGlimpse.Seen)
                        eyes.Sees.Add(hero.Id);
                    // The stronger glimpse wins; of two alike the hero it had noticed already, then the nearer.
                    if (now > glimpse || now == glimpse && now != StoryGlimpse.None && quarry is not null && quarry.Id != eyes.Quarry
                        && (hero.Id == eyes.Quarry || Vector2.DistanceSquared(hero.Position, seeker.Position) < Vector2.DistanceSquared(quarry.Position, seeker.Position)))
                        (glimpse, quarry) = (now, hero);
                }
            }
            // Section 2's Thresher: a Grunt still and dark in a clamp row he takes for one of the row's, staring at it a while
            // (StorySight.CamoCap); what he sees close up he is sure of faster, what he catches at the edge of his eye slower.
            var stalks = StoryStalks(seeker);
            if (stalks && quarry is not null && glimpse == StoryGlimpse.Seen && StoryCamouflaged(quarry) && eyes.Suspicion >= StorySight.CamoCap)
            {
                glimpse = StoryGlimpse.None;
                eyes.Sees.Remove(quarry.Id);
            }
            eyes.Suspicion = Math.Clamp(eyes.Suspicion + Dt * glimpse switch
            {
                StoryGlimpse.Seen or StoryGlimpse.Heard when stalks => StalkerRise(seeker, quarry!, glimpse),
                StoryGlimpse.Seen => StorySight.RiseSeen,
                StoryGlimpse.Heard => StorySight.RiseHeard,
                _ => -StorySight.Fall * (alert ? StorySight.AlertFall : 1),
            }, 0, 1);
            if (stalks && quarry is not null && StoryCamouflaged(quarry))
                eyes.Suspicion = MathF.Min(eyes.Suspicion, StorySight.CamoCap);
            // Since when it has each hero it sees in its sights, sure of it (its spotting's stinger comes then): it draws on
            // one before it fires (StoryHoldsFire), and a hero out of its sight gets that moment again.
            foreach (var gone in eyes.SightSince.Keys.Where(id => !eyes.Sees.Contains(id)).ToList())
                eyes.SightSince.Remove(gone);
            if (eyes.Suspicion >= 1)
            {
                foreach (var seen in eyes.Sees)
                    eyes.SightSince.TryAdd(seen, Time);
            }
            if (quarry is not null)
            {
                eyes.Quarry = quarry.Id;
                eyes.Spot = quarry.Position;
                if (glimpse == StoryGlimpse.Seen)
                    eyes.SeenAt = Time;
            }
            if (!eyes.Wary && eyes.Suspicion >= StorySight.WaryAt)
            {
                eyes.Wary = true;
                Tell(StorySightKind.Suspicious, eyes);
            }
            React(run, seeker, eyes, glimpse, quarry);
            if (seeker.Order is AttackOrder { Target: var target } && eyes.Sees.Contains(target))
                spotted = true;
        }
        // The HUD's SIGNATURE DETECTED (StoryMarks.Spotted) while a hunter has its quarry in sight.
        if (spotted)
            run.Flags.Add(StoryMarks.Spotted);
        else
            run.Flags.Remove(StoryMarks.Spotted);
        // His chases: the watchdog, and his own size again once he has calmed down (GameWorld.StoryChase).
        UpdateChases(run);
        // Section 2's rounds, guard, lures and healing (GameWorld.StoryStealth).
        UpdateStealth(run);
    }

    /// <summary>What a seeker does with what it saw or heard this tick.</summary>
    private void React(StoryRun run, Machine seeker, StorySeeker eyes, StoryGlimpse glimpse, Machine? quarry)
    {
        // The armoury's boss on its way into the room (GameWorld.CloseIn) is not turned to hunt what it sees.
        if (seeker.DrivenByPlayer || seeker.Id == run.Waves.Boss && (Time < run.Waves.ClosingUntil || seeker.Order is MoveOrder))
            return;
        // On his way out of where a chase took him that may not go on (gate H is open): he hunts again once he is out, at his
        // own size, or he would squeeze after the trio through the gate (GameWorld.StoryChase).
        if (seeker.Squeeze is not null && run.Stealth.Chases.ContainsKey(seeker.Id) && !MayChase(run, seeker))
            return;
        switch (seeker.Order)
        {
            case AttackOrder attack when Find<Machine>(attack.Target) is { } hunted && run.Seats.Any(seat => Wired?.Heroes.GetValueOrDefault(seat)?.Hero == hunted.Id):
                // On the hunt: it keeps its eyes on its quarry while it can, and goes to look where it saw it last when it cannot.
                if (eyes.Quarry != hunted.Id || eyes.SeenAt < 0)
                    (eyes.Quarry, eyes.Spot, eyes.SeenAt) = (hunted.Id, hunted.Position, Time);
                // Section 2's Thresher chases (GameWorld.StoryChase): he squeezes after it and closes in by himself.
                var chase = Chase(run, seeker, hunted.Position);
                if (eyes.Sees.Contains(hunted.Id))
                {
                    (eyes.Spot, eyes.SeenAt, eyes.Suspicion) = (hunted.Position, Time, 1);
                    eyes.Wary = true;
                    // In sight but beyond its fire, at the end of its way (a Grunt far down a duct it cannot get into): it does not
                    // stand there aiming for as long as the Grunt stays, it goes to look from the nearest place it can get to.
                    // A chaser comes nearer instead while there is a way, and its watchdog moves it on where there is none.
                    if (chase is not null)
                        chase.Aim = hunted.Position;
                    else if (BeyondFire(seeker, hunted) && seeker.PathIndex >= seeker.Path.Count)
                        Search(seeker, hunted.Position, attack.Back);
                }
                else if (Time - eyes.SeenAt >= StorySight.LoseAfter
                    || chase is not null && Time - eyes.SeenAt >= StorySight.ChaseLostAt && seeker.PathIndex >= seeker.Path.Count)
                {
                    // Lost. A chaser goes for where it saw its quarry last, and has lost it once it is there (or as near as it gets).
                    Search(seeker, eyes.Spot, attack.Back, chase is not null);
                    Tell(StorySightKind.Lost, eyes);
                }
                break;

            case SearchOrder search:
                if (eyes.Suspicion < 1 || quarry is null)
                    break;
                // Seen beyond its fire, it goes on looking from nearer before it hunts (a hunt there would stand and aim).
                // A chaser on its way to a place to look from goes on to it while it has no shot at what it sees: its watchdog
                // sent it there from a hunt that could neither fire nor get nearer (the Locator lit behind the Leitstand's
                // consoles), and hunting again at once it would stand where it stood, for good.
                if (glimpse == StoryGlimpse.Seen && !BeyondFire(seeker, quarry) && (search is not { Chase: true, Since: null } || ClearShot(seeker, quarry)))
                    Hunt(seeker, eyes, quarry, search.Back);
                else if (Moved(seeker, quarry.Position, search))
                    // It sees or hears it somewhere else now: it looks there instead.
                    Search(seeker, quarry.Position, search.Back, search.Chase);
                break;

            case AttackOrder:
                // A fight of its own with something else: it sees to that first.
                break;

            default:
                if (eyes.Caller)
                {
                    // The leader does not hunt: it turns to what it sees and calls it out to its squad.
                    if (eyes.Suspicion >= 1 && quarry is not null && glimpse == StoryGlimpse.Seen)
                    {
                        Face(seeker, quarry.Position);
                        if (Call(run, seeker, eyes, quarry))
                            Tell(StorySightKind.Spotted, eyes);
                    }
                    else if (eyes.Wary && eyes.Suspicion <= 0)
                    {
                        eyes.Wary = false;
                        Tell(StorySightKind.Calm, eyes);
                    }
                }
                else if (eyes.Suspicion >= 1 && quarry is not null)
                {
                    if (glimpse == StoryGlimpse.Seen)
                        Hunt(seeker, eyes, quarry, PutAside(seeker));
                    else
                    {
                        Search(seeker, quarry.Position, PutAside(seeker));
                        Tell(StorySightKind.Searching, eyes);
                    }
                }
                else if (eyes.Wary && eyes.Suspicion <= 0)
                {
                    eyes.Wary = false;
                    Tell(StorySightKind.Calm, eyes);
                }
                break;
        }
    }

    /// <summary>
    /// Whether a hero is beyond a seeker's fire (<see cref="StorySight.FireReach"/>, <see cref="StoryHoldsFire"/>): a hunter at
    /// the end of its way would stand and aim there without a shot.
    /// </summary>
    private bool BeyondFire(Machine seeker, Machine hero) =>
        Vector2.Distance(seeker.Position, hero.Position) > StorySight.FireReach;

    /// <summary>How far from where it searches a seeker must hear a hero again to go and look there instead, metres.</summary>
    private const float SearchMoves = 8;

    /// <summary>It has spotted a hero: one that fights hunts it as a counterattack (what it did comes back after); one that cannot goes to look.</summary>
    private void Hunt(Machine seeker, StorySeeker eyes, Machine hero, Interrupted? back)
    {
        eyes.Suspicion = 1;
        (eyes.Quarry, eyes.Spot, eyes.SeenAt) = (hero.Id, hero.Position, Time);
        if (seeker.CanFight)
        {
            // From a search, the hunt goes back to what the search broke off.
            if (seeker.Order is SearchOrder && back is not null)
            {
                var orderedAt = seeker.OrderedAt;
                Send(seeker, new AttackOrder(hero.Id, Back: back with { Chases = true, TargetLastNotEvading = Time, NextClosingCheck = Time + ClosingCheckInterval }), hero.Position);
                seeker.OrderedAt = orderedAt;
            }
            else
                Counterattack(seeker, hero);
        }
        else
            Search(seeker, hero.Position, back);
        Tell(StorySightKind.Spotted, eyes);
        Call(Story!, seeker, eyes, hero);
    }

    /// <summary>
    /// A seeker that spotted a hero calls the others by its data link (docs/STORY.md, Klang: Datenfunk): every other seeker
    /// of the ship within <see cref="StorySight.CallReach"/> that is not hunting one of the trio already turns to the spot,
    /// wary; those within half the reach that can come go to search it. While the trio still sneaks (before the core's
    /// alarm) the ship stays alert for <see cref="StorySight.AlertFor"/> seconds (<see cref="StoryMarks.Alert"/>). The view
    /// hears a cue (<c>datalink</c>: the modem's screech) at the caller. A seeker calls at most once in
    /// <see cref="StorySight.CallEvery"/> seconds; false when it did not call now.
    /// </summary>
    private bool Call(StoryRun run, Machine caller, StorySeeker eyes, Machine hero)
    {
        if (eyes.CalledAt >= 0 && Time - eyes.CalledAt < StorySight.CallEvery)
            return false;
        eyes.CalledAt = Time;
        var spot = hero.Position;
        foreach (var other in run.Sight.Seekers.Values)
        {
            if (other.Id == eyes.Id || other.Blind || Find<Machine>(other.Id) is not { IsDead: false, DrivenByPlayer: false, Inside: null } machine
                || Vector2.Distance(machine.Position, caller.Position) > StorySight.CallReach
                || machine.Order is AttackOrder { Target: var aim } && run.Seats.Any(seat => Wired?.Heroes.GetValueOrDefault(seat)?.Hero == aim))
                continue;
            (other.Quarry, other.Spot) = (hero.Id, spot);
            other.Suspicion = MathF.Max(other.Suspicion, StorySight.WaryAt);
            if (!other.Wary)
            {
                other.Wary = true;
                Tell(StorySightKind.Suspicious, other);
            }
            if (!other.Caller && machine.Order is not SearchOrder && Vector2.Distance(machine.Position, caller.Position) <= StorySight.CallReach / 2)
                Search(machine, spot, PutAside(machine));
        }
        if (!run.Flags.Contains(StoryMarks.Alarm))
            run.Timers[StoryMarks.Alert] = Time + StorySight.AlertFor;
        StoryEvents.Cue(this, "datalink", spot, caller.Id);
        return true;
    }

    /// <summary>Whether a machine is the hero of one of the trio's seats.</summary>
    private bool IsTrioHero(StoryRun run, Machine machine) => run.Seats.Any(seat => Wired?.Heroes.GetValueOrDefault(seat)?.Hero == machine.Id);

    /// <summary>
    /// The seam in <see cref="UpdateCombat"/>: a seeker of the ship's holds its fire at a hero of the trio until it has drawn
    /// on it, <see cref="StorySeeker.Draw"/> seconds of seeing it without a break (the stinger of its spotting comes first,
    /// and a hero that breaks the line gets that moment again); one it does not see now, or further than
    /// <see cref="StorySight.FireReach"/>, it does not fire at; a caller (the Commander) never fires at the trio. It still
    /// aims, so the Grunts know whom to ram. Any other shot goes as ever.
    /// </summary>
    private bool StoryHoldsFire(Machine shooter, Actor? target)
    {
        if (Story is not { } run || target is not Machine hero || !IsTrioHero(run, hero) || run.Sight.Seekers.GetValueOrDefault(shooter.Id) is not { } eyes)
            return false;
        if (eyes.Caller || Vector2.Distance(shooter.Position, hero.Position) > StorySight.FireReach)
            return true;
        return !eyes.SightSince.TryGetValue(hero.Id, out var since) || Time - since < eyes.Draw;
    }

    /// <summary>The share of a hit a hero of the trio takes from a seeker of the ship's (<see cref="StorySeeker.Harm"/>): the story's difficulty; 1 for any other hit.</summary>
    private float StoryHarm(Actor target, Actor? dealer)
    {
        if (Story is not { } run || target is not Machine hero || dealer is null || !IsTrioHero(run, hero)
            || run.Sight.Seekers.GetValueOrDefault(dealer.Id) is not { } eyes)
            return 1;
        return eyes.Harm;
    }

    /// <summary>
    /// The seam in <see cref="TakeAim"/>: a seeker whose aim falls off with the distance (<see cref="StorySeeker.Wild"/>, the
    /// Thresher) sends a burst at one of the trio wide by the chance <see cref="StorySight.WildChance"/> gives for how far off
    /// the hero is, to one side or the other, low or high, rolled on the sim's dice; any other burst stays as it was taken.
    /// </summary>
    private FireData StoryAim(Actor shooter, Actor target, FireData data)
    {
        if (Story is not { } run || target is not Machine hero || !IsTrioHero(run, hero)
            || run.Sight.Seekers.GetValueOrDefault(shooter.Id) is not { Wild: true })
            return data;
        var chance = StorySight.WildChance(Vector2.Distance(shooter.Position, hero.Position));
        if (chance <= 0 || Random.NextSingle() >= chance)
            return data;
        var side = Random.Next(2) == 0 ? -1 : 1;
        return data with { Wide = side, WideBy = Random.NextSingle(), Lift = Random.NextSingle() };
    }

    /// <summary>
    /// Where a round of a burst sent wide (<see cref="StoryAim"/>) is aimed: beside the target's <paramref name="mark"/>, square to
    /// the line from <paramref name="from"/>, so far out that neither the round nor its burst touches the target
    /// (<see cref="StorySight.WideClear"/>, <see cref="StorySight.WideSpread"/>), and between the floor and the target's
    /// middle, so that it strikes the floor beside the target or the wall beyond it rather than fly over the deck's walls.
    /// </summary>
    private Vector3 WideOf(Actor target, WeaponSpec weapon, FireData burst, Vector2 from, Vector3 mark)
    {
        var at = new Vector2(mark.X, mark.Y);
        var way = at - from;
        var left = way.LengthSquared() > 1e-4f ? Vector2.Normalize(new Vector2(-way.Y, way.X)) : Vector2.UnitY;
        var by = target.Radius + BurstOf(weapon.TypeName).Radius + StorySight.WideClear + burst.WideBy * StorySight.WideSpread;
        var floor = Terrain?.At(target.Position) ?? 0;
        return new Vector3(at + left * (burst.Wide * by), floor + burst.Lift * MathF.Max(0, mark.Z - floor));
    }

    /// <summary>What a seeker puts aside to search: its round where it was going, an order with the end of its way, or where it stood.</summary>
    private static Interrupted PutAside(Machine machine) => machine.Order switch
    {
        PatrolOrder patrol => new Interrupted(patrol, patrol.Points[patrol.Next], Chases: false),
        IdleOrder => new Interrupted(new ReturnOrder(machine.Position, machine.Position + new Vector2(DetMath.Cos(machine.Facing), DetMath.Sin(machine.Facing)), 1), null, Chases: false),
        _ => new Interrupted(machine.Order, machine.PathIndex < machine.Path.Count ? machine.Path[^1] : machine.Position, Chases: false),
    };

    /// <summary>
    /// Sends a seeker to look about <paramref name="spot"/>; what a search broke off is what this one comes back to. A spot
    /// it cannot get to (a Grunt seen in the cable duct from the corridor beside it) it looks about from the nearest place of
    /// its own reach: sent onto the spot itself, the end of its run set it down there through the wall. The search after a
    /// chaser's hunt (<paramref name="chase"/>, GameWorld.StoryChase) goes at the hunt's pace for
    /// <see cref="StorySight.ChaseSearchFor"/> seconds, to the spot itself or else to where it sees the spot from, and on from
    /// there (play test 2026-12-12, P-10: it went at the search's slow pace to the nearest place, swept 15 s and gave up).
    /// </summary>
    private void Search(Machine seeker, Vector2 spot, Interrupted? back, bool chase = false)
    {
        if (back?.Order is SearchOrder older)
            back = older.Back;
        if (chase && StoryChaseOf(seeker) is { } hunt)
        {
            hunt.Looked.Clear();
            LookFrom(seeker, hunt, spot, back, Time + StorySight.ChaseSearchFor);
            return;
        }
        spot = ReachableSpot(seeker, spot);
        var orderedAt = seeker.OrderedAt;
        var searchFor = Story!.Flags.Contains(StoryMarks.Alarm) ? StorySight.SearchForHunting : StorySight.SearchFor;
        Send(seeker, new SearchOrder(spot, Time + searchFor, back), spot);
        seeker.OrderedAt = orderedAt;
    }

    /// <summary>
    /// Whether what a seeker searches for is now so far from where it looks that it should look there instead. The search's
    /// spot is the nearest place the seeker can get to (<see cref="Search"/>), so a quarry it cannot get to (deep in a duct)
    /// is measured by that place too: measured as it stands, it would be "elsewhere" on every tick, and each new search
    /// would start the walk afresh, never sweeping, never running out. A chaser's search knows where it takes its quarry to
    /// be (<see cref="StoryChase.Aim"/>), whatever place it looks from, and measures by that.
    /// </summary>
    private bool Moved(Machine seeker, Vector2 quarry, SearchOrder search) =>
        search.Chase && StoryChaseOf(seeker) is { } chase
            ? Vector2.DistanceSquared(quarry, chase.Aim) > SearchMoves * SearchMoves
            : Vector2.DistanceSquared(quarry, search.Spot) > SearchMoves * SearchMoves
                && Vector2.DistanceSquared(ReachableSpot(seeker, quarry), search.Spot) > SearchMoves * SearchMoves;

    /// <summary>The spot itself if a machine can drive there, else the nearest place of the area it can drive in (its own spot when there is none).</summary>
    private Vector2 ReachableSpot(Machine machine, Vector2 spot)
    {
        if (!Nav.OnPlanet(machine.Position) || !Nav.OnPlanet(spot))
            return spot;
        var mobility = MobilityOf(machine);
        var (x, y) = Nav.Cell(machine.Position);
        var region = Nav.Region(x, y, mobility);
        if (region == 0)
            return spot;
        return Nav.NearestPointIn(spot, region, mobility) ?? machine.Position;
    }

    /// <summary>
    /// A searching machine walks to the spot, then looks about it, sweeping, and when its time is up takes up what it put aside.
    /// A chaser (<see cref="SearchOrder.Chase"/>) looks about each place only <see cref="StorySight.ChaseSweepFor"/> seconds,
    /// towards where its quarry was last, and then goes on to the next place to look from, until its time is up.
    /// </summary>
    private void UpdateSearch(Machine machine, SearchOrder search)
    {
        var chase = search.Chase ? StoryChaseOf(machine) : null;
        if (search.Since is not { } since)
        {
            // A chaser walks on to the place it set out for though its time runs out on the way: stopped short, it would look
            // about twice running a few steps apart. The look about there is its last.
            if ((chase is not null || Time < search.Until) && FollowPath(machine))
                return;
            machine.Path.Clear();
            machine.PathIndex = 0;
            var towards = chase is null ? Vector2.Zero : chase.Aim - machine.Position;
            machine.Order = search with
            {
                Since = Time,
                Until = chase is null ? MathF.Max(search.Until, Time + StorySight.SweepAtLeast) : search.Until,
                Facing = towards.LengthSquared() > 1 ? DetMath.Atan2(towards.Y, towards.X) : machine.Facing,
            };
            return;
        }
        var looked = chase is not null && Time - since >= StorySight.ChaseSweepFor;
        if (chase is null ? Time >= search.Until : looked && Time >= search.Until)
        {
            EndSearch(machine, search);
            return;
        }
        if (looked)
        {
            LookFrom(machine, chase!, chase!.Aim, search.Back, search.Until);
            return;
        }
        var (sweep, period) = chase is null ? (StorySight.SearchSweep, StorySight.SearchPeriod) : (StorySight.ChaseSweep, StorySight.ChaseSweepFor);
        var swing = sweep * MathF.PI / 180 * DetMath.Sin(2 * MathF.PI * (Time - since) / period);
        LookTowards(machine, search.Facing + swing);
    }

    /// <summary>A search found nothing: the machine calms down at once, and goes back to its round (or stands).</summary>
    private void EndSearch(Machine machine, SearchOrder search)
    {
        if (StorySeekerOf(machine.Id) is { } eyes)
        {
            (eyes.Suspicion, eyes.Wary) = (0, false);
            Tell(StorySightKind.Calm, eyes);
        }
        if (search.Back is { } back)
            TakeUpAgain(machine, back);
        else
            machine.Order = Order.Idle;
    }

    /// <summary>Turns a machine where it stands to a heading (radians), at its own rate.</summary>
    private void LookTowards(Machine machine, float heading) =>
        Face(machine, machine.Position + new Vector2(DetMath.Cos(heading), DetMath.Sin(heading)) * 10);

    /// <summary>
    /// The seam at the head of a machine's order: a seeker of the story that is wary, but not yet sure, stops where it is and
    /// turns to what it noticed (on its round, idle, standing its ground or going back); one dwelling at a point of its
    /// round stands sweeping its beam. True while it holds so, and its order waits.
    /// </summary>
    private bool StoryHolds(Machine machine)
    {
        if (StorySeekerOf(machine.Id) is { Blind: false } stalker && stalker.Searchlight && Story!.Flags.Contains(StoryMarks.Stealth)
            && (stalker.Suspicion < StorySight.WaryAt || stalker.Quarry == 0) && StalkerHolds(Story, machine))
            return true;
        if (machine.Order is not (PatrolOrder or IdleOrder or StandGroundOrder or ReturnOrder) || StorySeekerOf(machine.Id) is not { } eyes || eyes.Blind)
            return false;
        if (eyes.Suspicion >= StorySight.WaryAt && eyes.Suspicion < 1 && eyes.Quarry != 0)
        {
            Face(machine, eyes.Spot);
            return true;
        }
        if (machine.Order is PatrolOrder dwelling && Time < eyes.DwellUntil)
        {
            var at = eyes.DwelledAt;
            var length = eyes.DwellTimes.TryGetValue(at, out var seconds) ? MathF.Abs(seconds) : StorySight.DwellTime;
            var sweep = eyes.DwellSweeps.TryGetValue(at, out var degrees) ? degrees : StorySight.DwellSweep;
            var since = eyes.DwellUntil - length;
            LookTowards(machine, eyes.DwellFacing + sweep * MathF.PI / 180 * DetMath.Sin(2 * MathF.PI * (Time - since) / length));
            _ = dwelling;
            return true;
        }
        return false;
    }

    /// <summary>
    /// The seam where a patrol reaches a point of its round: at a dwell point (<see cref="PatrolOrder.Pauses"/>) a seeker of
    /// the story stands for <see cref="StorySight.DwellTime"/> seconds sweeping its beam either way of the point's heading
    /// (the marker's, or the way it came); true while it starts that. The next time it is asked it goes on.
    /// </summary>
    private bool StoryDwells(Machine machine, PatrolOrder patrol)
    {
        // Section 2's rounds switch at the point he reaches, and count their laps (GameWorld.StoryStealth).
        if (StoryArrives(machine, patrol))
            return true;
        if (patrol.Pauses is not { } pauses || !pauses.Contains(patrol.Next) || StorySeekerOf(machine.Id) is not { } eyes)
            return false;
        if (eyes.DwelledAt == patrol.Next)
        {
            eyes.DwelledAt = -1;
            return false;
        }
        var seconds = eyes.DwellTimes.TryGetValue(patrol.Next, out var time) ? time : StorySight.DwellTime;
        // A dwell kept for the way east (negative) is passed by on the way west.
        var before = patrol.Points[(patrol.Next + patrol.Points.Count - 1) % patrol.Points.Count];
        if (seconds < 0 && before.X > patrol.Points[patrol.Next].X)
            return false;
        eyes.DwelledAt = patrol.Next;
        eyes.DwellUntil = Time + MathF.Abs(seconds);
        eyes.DwellFacing = eyes.DwellAngles.TryGetValue(patrol.Next, out var angle) ? angle * MathF.PI / 180 : machine.Facing;
        return true;
    }

    /// <summary>
    /// Sends a machine on a round of the deck's markers <paramref name="prefix"/>_1, _2 … in turn (the Thresher's
    /// <c>patrol_thresher</c>), dwelling at those tagged <c>dwell</c> and sweeping about the marker's heading there.
    /// </summary>
    public PatrolOrder StoryPatrol(Machine machine, string prefix)
    {
        var deck = Deck ?? throw new InvalidOperationException("a round of the deck's markers needs a deck");
        var points = new List<DeckMarker>();
        for (var i = 1; deck.Markers.FirstOrDefault(m => m.Name == $"{prefix}_{i}") is { } marker; i++)
            points.Add(marker);
        if (points.Count == 0)
            throw new KeyNotFoundException($"deck {deck.Name} has no marker {prefix}_1");
        var pauses = Enumerable.Range(0, points.Count).Where(i => points[i].Tags.Contains("dwell")).ToList();
        if (Story is not null)
        {
            var eyes = StoryWatch(machine);
            eyes.DwellAngles.Clear();
            foreach (var i in pauses)
                eyes.DwellAngles[i] = points[i].Angle;
        }
        var patrol = new PatrolOrder([.. points.Select(p => p.Position)], 0, pauses);
        Send(machine, patrol, patrol.Points[0]);
        return patrol;
    }

    /// <summary>Notes what a seeker's suspicion came to (<see cref="StorySight.News"/>).</summary>
    private void Tell(StorySightKind kind, StorySeeker eyes) =>
        Story!.Sight.News.Add(new StorySightNews(Tick, kind, eyes.Id, eyes.Quarry, eyes.Spot, eyes.Suspicion));

    // ---- hits ------------------------------------------------------------------------------------------

    /// <summary>
    /// The seam in <see cref="ReactToHit"/>: a hit always gives the shooter away. A seeker hit by a hero of the trio is sure
    /// of it at once and sees it this tick, so it may turn on it.
    /// </summary>
    private void StoryStruck(Actor target, Actor shooter)
    {
        if (Story is not { } run || target is not Machine struck || shooter is not Machine hero || hero.Race != run.Options.Race
            || !run.Seats.Any(seat => Wired?.Heroes.GetValueOrDefault(seat)?.Hero == hero.Id))
            return;
        var eyes = run.Sight.Seekers.GetValueOrDefault(struck.Id) ?? (WatchesByItself(run, struck) ? StoryWatch(struck) : null);
        if (eyes is null || eyes.Blind)
            return;
        (eyes.Suspicion, eyes.Quarry, eyes.Spot, eyes.SeenAt) = (1, hero.Id, hero.Position, Time);
        eyes.Sees.Add(hero.Id);
        if (!eyes.Wary)
        {
            eyes.Wary = true;
            Tell(StorySightKind.Spotted, eyes);
        }
    }

    /// <summary>
    /// The story's veto on a hit (in WiredHit): nothing hurts an unkillable seeker (the prologue's Thresher). The hit still
    /// gives its dealer away. True when the hit is vetoed.
    /// </summary>
    private bool StoryShrugs(Actor target, Actor? dealer)
    {
        if (StorySeekerOf(target.Id) is not { Unkillable: true })
            return false;
        if (dealer is not null)
            ReactToHit(target, dealer);
        return true;
    }
}
