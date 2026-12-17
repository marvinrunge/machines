using Godot;
using Machines.Sim.Story;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// The HUD of open ground (act 1): a mark over each spot left to use within 60 m (StoryField), the Locator's prompt at one
// ("Take the power cell (E)", "Put the cells in (E)", "Open the hangar (E)", the graveyard's "Take the old Bolter (E)" ...),
// and the hold's ring round the sight while Use is held (StoryHud.Holds, the one shape every hold has).
public partial class StoryHud
{
    private void DrawField(StoryReadout now)
    {
        // The way back to the pod while its key is held (Act1.Recall): its name under the middle, its ring round the sight.
        _fieldHold = null;
        if (_game.World is { Story: { } calling } calledFrom && now.IsLocator && Act1.RecallShare(calledFrom, calling) is { } recall)
        {
            var centre = Left + (_size.X - Left) / 2;
            _ink.Prompt(new Vector2(centre, _size.Y * 0.58f), Lang.T("Back to the pod"), MenuTheme.Glow, 24);
            _fieldHold = recall;
        }
        if (_game.World is not { Story: { } run } world || run.Field.Spots.Count == 0 && run.Hacks.Registered.Count == 0)
            return;
        DrawSpots(world, run);
        if (!now.IsLocator || !Driving || now.Ending is not null)
            return;
        var middle = Left + (_size.X - Left) / 2;
        if (world.StoryFieldProgress(Game.Me) is { } done)
        {
            _fieldHold = done;
            return;
        }
        if ((FieldPrompt(world, run) ?? HackPrompt(world, run)) is { } prompt)
            _ink.Prompt(new Vector2(middle, _size.Y * 0.64f), prompt, MenuTheme.Glow, 24);
    }

    /// <summary>The prompt of a hack on open ground the Locator stands at (act 1's radio mast), with the key; null when none.</summary>
    private static string? HackPrompt(GameWorld world, StoryRun run)
    {
        if (world.HeroOf(Game.Me) is not { } hero || run.Hacks.OpenBy(Game.Me) is not null)
            return null;
        var near = Game.AimedHack(world);
        return near == Act1.MastTarget ? Lang.T("Hack the radio mast ({0})", KeyMap.Name(KeyMap.Act.Use))
            : near == Act1.ComputerTarget ? Lang.T("Hack the old computer ({0})", KeyMap.Name(KeyMap.Act.Use))
            : near is not null && Act1.StandOf(near) is not null ? Lang.T("Wake the old Grunt ({0})", KeyMap.Name(KeyMap.Act.Use))
            : near is not null && Act2.ClampOf(near) is not null ? Lang.T("Hack the clamp ({0})", KeyMap.Name(KeyMap.Act.Use))
            : near is not null && run.Options.Chapter == StoryOptions.Bunker ? Lang.T(near == Bunker.LightTarget ? "Switch on the light: hack the console ({0})" : "Hack the console ({0})", KeyMap.Name(KeyMap.Act.Use))
            : near == Tomb.InnerTarget ? Lang.T("Hack the inner door ({0})", KeyMap.Name(KeyMap.Act.Use))
            : near == Tomb.GuardianTarget ? Lang.T("Hack the guardian ({0})", KeyMap.Name(KeyMap.Act.Use)) : null;
    }

    /// <summary>The prompt of the spot the Locator stands at, with the key; null when none.</summary>
    private static string? FieldPrompt(GameWorld world, StoryRun run)
    {
        if (Game.AimedUse(world) is not { } target || !target.StartsWith(StoryField.Target, System.StringComparison.Ordinal))
            return null;
        var key = KeyMap.Name(KeyMap.Act.Use);
        var name = target[StoryField.Target.Length..];
        if (run.Field.Spots.GetValueOrDefault(name) is { NeedsGrunt: true } spot && !GruntNear(world, run, spot.At))
            return Lang.T("A Grunt must lend a hand");
        if (run.Field.Spots.GetValueOrDefault(name) is { Uses: { } kind } && !StoryUses.Unused(run, kind).Any())
            return kind == Tomb.SmallCharge ? Lang.T("It takes a small charge: the looters carry them")
                : Lang.T("Mending it takes an old Grunt's core: strip the graveyard's wrecks");
        if (run.Field.Spots.GetValueOrDefault(name) is { Bmu: > 0 } costly && costly.Bmu > run.Scrap)
            return name is Tomb.GeneratorSpot or Bunker.GeneratorSpot ? Lang.T("The generator takes {0} BMU", costly.Bmu.ToString("0"))
                : name == Act2.GruntSpot ? Lang.T("A Grunt takes {0} BMU: take the foes' wrecks", costly.Bmu.ToString("0"))
                : Lang.T("Mending it takes {0} BMU: take the foes' wrecks", costly.Bmu.ToString("0"));
        if (run.Options.Chapter == StoryOptions.Bunker)
        {
            return name switch
            {
                Bunker.RecorderSpot => Lang.T("Read the flight recorder ({0})", key),
                Bunker.WeaponSpot => Lang.T("Take the old Gatling ({0})", key),
                Bunker.GeneratorSpot => Lang.T("Feed the generator ({0}) · {1} BMU", key, Bunker.LightBmu.ToString("0")),
                Bunker.BolterSpot => Lang.T("Take the old Bolter ({0})", key),
                _ when Bunker.IsCache(name) => Lang.T("Take the BMU ({0})", key),
                _ when Bunker.IsLever(name) => Lang.T("Pull the lever ({0})", key),
                _ => Lang.T("Take the lift up ({0})", key),
            };
        }
        return name switch
        {
            Act1.LiftSpot => Lang.T("Take the lift down ({0})", key),
            Act1.PowerSpot => Lang.T("Put the cells in ({0})", key),
            Act1.HangarSpot => Lang.T("Open the hangar ({0})", key),
            Act1.FragmentSpot => Lang.T("Read the old Locator ({0})", key),
            Act1.ProbeSpot => Lang.T("Read the old probe ({0})", key),
            Act1.CapsuleSpot => Lang.T("Dig out the capsule ({0})", key),
            Act1.DroneSpot => Lang.T("Take the camera drone ({0})", key),
            Act1.ShedSpot => Lang.T("Take a big charge ({0})", key),
            Act1.SetChargeSpot => Lang.T("Set the charge ({0})", key),
            Act1.EnterSpot => Lang.T("Go into the tomb ({0})", key),
            Tomb.ChargeW or Tomb.ChargeO => Lang.T("Blow the rubble away ({0})", key),
            Tomb.CacheSpot => Lang.T("Take the BMU ({0})", key),
            Tomb.LoreSpot => Lang.T("Read the old record ({0})", key),
            Tomb.PartSpot => Lang.T("Take the electric charge ({0})", key),
            Tomb.GeneratorSpot => Lang.T("Feed the generator ({0}) · {1} BMU", key, Tomb.PowerBmu.ToString("0")),
            Tomb.RecordSpot => Lang.T("Read the record ({0})", key),
            Tomb.UpgradeSpot => Lang.T("Take the scanner booster ({0})", key),
            Tomb.ExitSpot => Lang.T("Leave the tomb ({0})", key),
            Prologue.FuseSpot => Lang.T("Take the fuse ({0})", key),
            Prologue.FuseSlot => Lang.T("Put the fuse in ({0})", key),
            _ when Act1.WreckOf(name) is not null => Lang.T("Take the old Grunt's core ({0})", key),
            Act1.BlueprintSpot => Lang.T("Download the Dozer's blueprint ({0})", key),
            _ when Act1.StandOf(name) is not null => Lang.T("Mend the old Grunt ({0}) · {1} BMU", key, Act1.ProtoMendBmu.ToString("0")),
            Act2.BlueprintSpot => Lang.T("Take the factory's blueprint ({0})", key),
            Act2.DozerSpot => Lang.T("Build the Dozer ({0})", key),
            Act2.GruntSpot => Lang.T("Build a Grunt ({0}) · {1} BMU", key, Act2.GruntBmu.ToString("0")),
            Act2.WatchSpot => Lang.T("Keep watch until night: the raid will come ({0})", key),
            _ when name.StartsWith("site_", System.StringComparison.Ordinal) && Act2.SiteOf(name[5..]) is { } site =>
                site.Light ? Lang.T("Have a searchlight built here ({0})", key) : Lang.T("Have a barricade built here ({0})", key),
            "stern_charge" => Lang.T("Take the electric charge ({0})", key),
            "stern_chassis" => Lang.T("Strip the Grunt 3 ({0})", key),
            _ => Lang.T("Take the power cell ({0})", key),
        };
    }

    /// <summary>
    /// Gold brackets round what Use or the hack would act on now: the thing in reach the player looks at (Game.UseLook; play
    /// test 2026-12-12, G-02: what is used is marked, and only what is looked at is used). They stand at its place, a
    /// little above the ground, as wide as it shows from here, and breathe slowly.
    /// </summary>
    private void DrawAimed(StoryReadout now)
    {
        if (!Driving || now.Ending is not null || _game.World is not { Story: not null } world || GetViewport().GetCamera3D() is not { } camera
            || Game.AimedAt(world) is not { } aimed)
            return;
        var middle = ActorView.World(aimed.At) + Vector3.Up * 1.2f;
        if (camera.IsPositionBehind(middle))
            return;
        var screen = camera.UnprojectPosition(middle);
        if (!float.IsFinite(screen.X) || !float.IsFinite(screen.Y) || !new Rect2(Vector2.Zero, _size).HasPoint(screen))
            return;
        var beside = camera.UnprojectPosition(middle + camera.GlobalBasis.X * Mathf.Max(1.6f, aimed.Radius));
        var half = Mathf.Clamp(screen.DistanceTo(beside), 28 * _u, 170 * _u);
        var arm = half * 0.34f;
        var colour = new Color(HudInk.Gold, 0.72f + 0.28f * Mathf.Sin(Time.GetTicksMsec() / 1000f * 3.2f));
        foreach (var (x, y) in new[] { (-1, -1), (1, -1), (1, 1), (-1, 1) })
        {
            var corner = screen + new Vector2(x, y) * half;
            DrawPolyline([corner - new Vector2(x * arm, 0), corner, corner - new Vector2(0, y * arm)], colour, 2.5f * _u, true);
        }
    }

    private static bool GruntNear(GameWorld world, StoryRun run, NVector2 at) =>
        run.Seats.Skip(1).Any(g => !run.Flags.Contains(StoryMarks.Down(g)) && world.HeroOf(g) is { } grunt
            && NVector2.Distance(grunt.Position, at) <= StoryField.GruntReach + grunt.Radius);

    /// <summary>
    /// A gold diamond over each spot left within 60 m of the hero, and over each hack waiting on open ground; on the crash
    /// planet (acts 1 and 2) only within a few metres, so what lies in the debris is found by looking, not by its mark, or
    /// by the scanner's pulse: for a while after it, every find within its reach shows, with how far it lies.
    /// </summary>
    private void DrawSpots(GameWorld world, StoryRun run)
    {
        if (GetViewport().GetCamera3D() is not { } camera || world.HeroOf(Game.Me) is not { } me)
            return;
        var reach = StoryOptions.OnCrashPlanet(run.Options.Chapter) ? 12 : 60;
        var pulsed = PulsedFinds(world, run);
        foreach (var place in Finds(run))
        {
            var near = NVector2.Distance(place, me.Position) <= reach;
            var shown = pulsed.FirstOrDefault(p => p.At == place).Share;
            if (!near && shown <= 0)
                continue;
            var at = ActorView.World(place) + Vector3.Up * 2.5f;
            if (camera.IsPositionBehind(at))
                continue;
            var screen = camera.UnprojectPosition(at);
            if (!float.IsFinite(screen.X) || !float.IsFinite(screen.Y) || !new Rect2(Vector2.Zero, _size).Grow(40 * _u).HasPoint(screen))
                continue;
            var colour = new Color(HudInk.Gold, near ? 1 : shown);
            var size = near ? 7 : 9;
            // With a black edge: gold on sand was hard to see (play test 2026-12-12, A1-08; StoryHud.Map's Diamond).
            Diamond(screen, size * _u, colour);
            if (!near)
                _ink.Say(screen + new Vector2(0, 24) * _u, $"{Mathf.RoundToInt(NVector2.Distance(place, me.Position))} m", 14, colour, 0.5f, outline: 1);
        }
    }

    private float _capsuleFlicker;

    /// <summary>
    /// The buried capsule's bearing while the player's last pulse shows, if it went out farther off than the scanner's reach
    /// but within <see cref="Act1.CapsuleFaint"/> of it, the core not kept and its spot not open: a point off the capsule by up
    /// to a tenth of the way (so the bearing is rough), and how much it still shows.
    /// </summary>
    private (NVector2 At, float Share)? CapsuleBearing(GameWorld world, StoryRun run)
    {
        if (run.Options.Chapter != StoryOptions.Act1 || _game.MyPulse is not { } pulse || run.Salvage.Contains(Act1.WalkerCore)
            || run.Field.Spots.ContainsKey(Act1.CapsuleSpot))
            return null;
        var distance = NVector2.Distance(pulse.At, Act1.Capsule);
        var share = Mathf.Clamp((Machines.Sim.Survival.WiredBalance.LocateTime - (world.Time - pulse.Time)) / 2, 0, 1);
        if (distance <= pulse.Reach || distance > Act1.CapsuleFaint || share <= 0)
            return null;
        var off = (pulse.At.X * 7 + pulse.At.Y * 13) % 360 * MathF.PI / 180;
        return (Act1.Capsule + new NVector2(MathF.Cos(off), MathF.Sin(off)) * distance * 0.1f, share);
    }

    /// <summary>What is left to find on open ground: each spot left to use, and each hack waiting.</summary>
    private static IEnumerable<NVector2> Finds(StoryRun run) =>
        run.Field.Spots.Values.Select(s => s.At).Concat(run.Hacks.Registered.Where(t => !run.Hacks.Done.Contains(t.Key)).Select(t => t.Value.Position));

    /// <summary>
    /// The finds the player's last scanner pulse reached (GameWorld's Locate, Game.MyPulse), each with how much it still
    /// shows: fully for the pulse's time but its last two seconds, in which it fades out; none on a deck, where the HUD
    /// marks the spots anyway.
    /// </summary>
    private List<(NVector2 At, float Share)> PulsedFinds(GameWorld world, StoryRun run)
    {
        if (_game.MyPulse is not { } pulse || !StoryOptions.OnCrashPlanet(run.Options.Chapter))
            return [];
        var since = world.Time - pulse.Time;
        var share = Mathf.Clamp((Machines.Sim.Survival.WiredBalance.LocateTime - since) / 2, 0, 1);
        if (share <= 0)
            return [];
        return Finds(run).Where(p => NVector2.Distance(p, pulse.At) <= pulse.Reach).Select(p => (p, share)).ToList();
    }
}
