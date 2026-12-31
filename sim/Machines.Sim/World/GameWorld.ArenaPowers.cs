using System.Globalization;
using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// The growing heroes of an arena (<see cref="ArenaOptions.Growth"/>, docs/KAMPF-PLAN.md): the change from one machine of their
/// line to the next, the three abilities of each line with the choices that make them better, and what those leave on the ground
/// and on the machines they hit. All of it is kept in <see cref="ArenaRun"/> and <see cref="ArenaHero"/> and is in the checksum.
/// An ability hurts machines alone, never a building. Nothing here runs in an arena without growth.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>What an ability's hits count for.</summary>
    public const string SkillWeapon = "SKILL";

    /// <summary>Whether this is an arena whose heroes grow along a line.</summary>
    public bool Growing => Arena is { Options.Growth: true };

    /// <summary>Whether a time has come, give or take half a tick.</summary>
    private bool Came(float at) => Time >= at - Dt / 2;

    private ArenaHero? GrownHero(Actor? actor) => Growing && HeroStateOf(actor) is { } state ? Arena!.Heroes.GetValueOrDefault(state.Player) : null;

    // ---- the change ---------------------------------------------------------------------------------

    /// <summary>
    /// A hero that has come to the level of its line's next stage changes once it has been unharmed for a while or is at home,
    /// and nothing of its abilities is under way; one that waits for its next body comes back as the new machine.
    /// </summary>
    private void UpdateStage(WiredState state, ArenaHero hero, Machine? machine)
    {
        var due = ArenaLines.StageAt(hero.Level);
        if (due <= hero.Stage)
            return;
        if (machine is null)
        {
            hero.ChangeUntil = null;
            Change(state, hero, due, null);
            return;
        }
        if (hero.ChangeUntil is { } until)
        {
            if (Came(until))
            {
                hero.ChangeUntil = null;
                Change(state, hero, due, machine);
            }
            return;
        }
        if (machine.Inside is not null || hero.RecallAt is not null || hero.Powers.Busy(Time) || AnchorPhaseOf(machine) != AnchorPhase.Free
            || Time - state.LastHitAt < ArenaPower.ChangeQuiet && !AtHome(state, machine))
            return;
        hero.ChangeUntil = Time + ArenaPower.ChangeTime;
        Raise(new GameEvent(GameEventKind.ArenaChanging, machine.Id, machine.Position, due, Player: state.Player));
    }

    /// <summary>
    /// The hero is the next machine of its line, with the weapons of its variant at the Mk it has raised them to. Modules and
    /// the ability it bought stay on; its hit points and armour keep their share, so a change mends nothing.
    /// </summary>
    private void Change(WiredState state, ArenaHero hero, int stage, Machine? machine)
    {
        hero.Stage = stage;
        hero.Machine = ArenaLines.Machine(hero.Line!, hero.Variant!, stage);
        state.Form = hero.Form = new ArenaForm(hero.Machine, hero.Level) { Core = hero.Core };
        var loadout = state.Loadout;
        foreach (var weapon in state.Items.Where(i => i.Kind == WiredKind.Weapon).ToList())
        {
            loadout = loadout.Without(weapon.Id);
            state.Items.Remove(weapon);
        }
        var old = loadout.Chassis;
        loadout = loadout.OnChassis(state.Add(WiredKind.Chassis, hero.Machine.Chassis, 0), Cores ? ArenaCores.ModulePlaces : null);
        state.Items.RemoveAll(i => i.Id == old.Id);
        foreach (var part in hero.Machine.Kit!)
        {
            var slot = WiredSlot.Weapon(part.Mounting);
            for (var copy = 0; copy < part.Copies; copy++)
            {
                var item = state.Add(WiredKind.Weapon, part.Weapon, 0, hero.WeaponMk);
                loadout = copy == 0 ? loadout.With(slot, item) : loadout.Adding(slot, item);
            }
        }
        if (machine is not null)
            machine.Size = hero.Machine.Size;
        Wear(state, loadout);
        // What has grown may stand too near a wall.
        if (machine is not null && !Nav.IsFree(machine.Position, MobilityOf(machine)))
            machine.Position = FreeSpotFor(machine.Position, machine.Radius, MobilityOf(machine), machine);
        Raise(new GameEvent(GameEventKind.ArenaChanged, machine?.Id ?? 0, machine?.Position ?? Vector2.Zero, stage, hero.Machine.Chassis, Player: state.Player));
    }

    /// <returns>null if the hero can choose now for a stage it has come to, otherwise why not.</returns>
    private string? Choose(WiredState state, int stage, int choice)
    {
        if (!Growing || Arena!.Heroes.GetValueOrDefault(state.Player) is not { } hero)
            return "only in the arena";
        if (stage < 1 || stage > hero.Stage || choice is < 0 or > 1)
            return "nothing to choose";
        if (hero.Choices[stage - 1] >= 0)
            return "that is chosen already";
        hero.Choices[stage - 1] = choice;
        return null;
    }

    /// <summary>Raises all of the hero's weapons by one Mk for the arena's price, whichever of them was named.</summary>
    private string? RaiseWeapons(WiredState state, ArenaHero hero)
    {
        if (hero.WeaponMk >= WiredBalance.MostMk)
            return "that has no higher Mk";
        var price = state.Priced(ArenaLines.WeaponPrices[hero.WeaponMk - 1]);
        if (Bank(state) < price)
            return "not enough BMUs";
        Charge(state, price);
        hero.WeaponMk++;
        foreach (var weapon in state.Items.Where(i => i.Kind == WiredKind.Weapon).ToList())
            state.Replace(weapon with { Mk = hero.WeaponMk });
        Wear(state, state.Loadout);
        return null;
    }

    // ---- using an ability ---------------------------------------------------------------------------

    /// <returns>null if a hero can use the ability of its line in a slot now, otherwise why not. The HUD and the bots ask the same.</returns>
    public string? WhyNoSkill(WiredState state, int slot)
    {
        if (!Growing || Arena!.Heroes.GetValueOrDefault(state.Player) is not { Line: { } } hero || slot is < 0 or > 2)
            return "no such ability slot";
        if (HeroOf(state) is not { } machine)
            return "the hero is down";
        if (Battle!.InOpening(Time))
            return "the battle has not begun yet";
        if (Battle.Over)
            return "the battle is over";
        if (slot == 2 && hero.Stage < ArenaLines.GreatFrom)
            return "from the second stage on";
        if (Silenced(machine))
            return "its abilities are blocked";
        if (Stunned(hero, machine) || hero.ChangeUntil is not null || hero.Powers.Moving(Time) || hero.Powers.BeamUntil > Time)
            return "not now";
        var skill = hero.Skill(slot);
        if (skill.Id == "anchor")
            return WhyNoAnchor(state, AnchorPhaseOf(machine) == AnchorPhase.Free);
        if (skill.Id is "recoil" && AnchorPhaseOf(machine) != AnchorPhase.Free)
            return "the machine is anchored";
        if (hero.Powers.Site != 0)
            return "not now";
        if (skill.Id == "mines" && hero.MineStock <= 0)
            return "that is not ready yet";
        return hero.ReadyAt[slot] - Time > Dt / 2 ? "that is not ready yet" : null;
    }

    private bool Stunned(ArenaHero hero, Machine machine) => Arena!.Statuses.TryGetValue(machine.Id, out var status) && status.StunUntil > Time;

    private string? UseSkill(WiredState state, int slot, Vector2 aim)
    {
        if (WhyNoSkill(state, slot) is { } why)
            return why;
        var arena = Arena!;
        var hero = arena.Heroes[state.Player];
        var machine = HeroOf(state)!;
        var skill = hero.Skill(slot);
        var powers = hero.Powers;
        var from = machine.Position;
        var way = aim - from;
        way = way.LengthSquared() > 1e-4f ? Vector2.Normalize(way) : new Vector2(DetMath.Cos(machine.Facing), DetMath.Sin(machine.Facing));
        var at = skill.Aim == ArenaAim.Place && Vector2.Distance(from, aim) > skill.Reach ? from + way * skill.Reach : skill.Aim == ArenaAim.Place ? aim : from;
        var wait = skill.Wait;
        var team = Battle!.TeamOf(state.Player);
        hero.RecallAt = null;
        // One that waits for the next shot: the key makes it ready, and again lets it be. A bot's beam burns at once.
        if (skill.Id == "recoil" || skill.Id == "beam" && machine.DrivenByPlayer)
        {
            var ready = powers.Armed != slot;
            powers.Armed = ready ? slot : -1;
            (powers.ArmedAt, powers.ArmedUntil, powers.TriggerUp) = (Time, Time + ArenaPower.ArmedTime, false);
            Raise(new GameEvent(GameEventKind.ArenaSkillLanded, machine.Id, from, slot, ready ? "armed" : "let go", Player: state.Player));
            return null;
        }
        powers.Armed = -1;
        ArenaZone Lay(string kind, Vector2 place, float radius, float strike, float lasts, float length = 0, float share = 1)
        {
            var zone = new ArenaZone(arena.NextZone++, kind, state.Player, team, way, length, radius, Time, Time + strike, Time + strike + lasts, share * SkillShare(hero)) { At = place };
            arena.Zones.Add(zone);
            return zone;
        }
        switch (skill.Id)
        {
            case "grenade":
                Lay("grenade", at, hero.GrenadeRadius, ArenaPower.GrenadeFuse, 0);
                break;
            case "plate":
                powers.PlateUntil = Time + ArenaPower.PlateTime;
                break;
            case "charge":
                var length = hero.Has("charge2") ? ArenaPower.ChargeLonger : skill.Reach;
                Move(machine, powers, ArenaMotion.Charge, way * length, length / ArenaPower.ChargeSpeed);
                if (hero.Is("storm"))
                    hero.ReadyAt[1] = MathF.Min(hero.ReadyAt[1], Time);
                break;
            case "step":
                Move(machine, powers, ArenaMotion.Step, way * skill.Reach, ArenaPower.StepTime);
                powers.BoostUntil = Time + ArenaPower.StepBoostTime;
                // With a second step the first makes only a short wait; the long one begins with the second, or when it is let go by.
                if (hero.Has("step2") && powers.StepAgainUntil <= Time)
                {
                    powers.StepAgainUntil = Time + ArenaPower.StepAgain;
                    wait = ArenaPower.StepGap;
                }
                else
                    powers.StepAgainUntil = 0;
                break;
            case "blade":
                var cut = Cut(hero, machine, way, hero.Has("blade2") ? hero.Gear.Wide(ArenaPower.BladeLonger) : skill.Reach, skill.Width,
                    hero.Is("bladecore") ? hero.Gear.Strong(ArenaPower.BladeDamage) : ArenaPower.BladeDamage, 0);
                if (hero.Is("bladecore"))
                    AddHitPoints(machine, cut * ArenaCores.BladeHeal);
                break;
            case "leap":
                Move(machine, powers, ArenaMotion.Leap, Landing(machine, at) - from, ArenaPower.LeapTime);
                break;
            case "burn":
                // The fire begins a little ahead of it and grows as its jets carry it back (UpdateMotion).
                powers.Trail = Lay("burn", from + way * (machine.Radius + ArenaPower.BurnAhead / 2), skill.Width, 0,
                    hero.Gear.Long(hero.Has("burn2") ? ArenaPower.BurnLonger : ArenaPower.BurnTime) * (hero.Is("burner") ? ArenaCores.BurnerMore : 1), ArenaPower.BurnAhead).Id;
                Move(machine, powers, ArenaMotion.Burn, -way * skill.Reach, ArenaPower.BurnDash);
                break;
            case "mantle":
                Mantle(hero, machine, hero.Gear.Strong(hero.Has("mantle2") ? ArenaPower.MantleShare * ArenaPower.MantleThicker : ArenaPower.MantleShare));
                if (hero.Has("mantle3"))
                {
                    foreach (var mate in Battle.Members[team])
                    {
                        if (mate != state.Player && HeroOf(mate) is { Inside: null } ally && ally.DistanceTo(machine) <= ArenaPower.TeamReach)
                            Mantle(arena.Heroes[mate], ally, hero.Gear.Strong(ArenaPower.MantleShare * ArenaPower.TeamPart));
                    }
                }
                break;
            case "overload":
                Surge(powers);
                powers.OverUntil = Time + hero.Gear.Long(ArenaPower.OverloadTime * (hero.Has("great2") ? ArenaPower.GreatLonger : 1)) * (1 + powers.Surge * ArenaCores.ReactorSurge);
                foreach (var weapon in machine.Weapons.Concat(machine.AutoGuns.SelectMany(a => a.Weapons)))
                {
                    TuneTo(weapon, weapon.Base with { ReloadTime = weapon.Base.ReloadTime * ArenaPower.OverloadRate });
                    weapon.Reload *= ArenaPower.OverloadRate;
                }
                break;
            case "beam":
                Burn(hero, way);
                break;
            case "anchor":
                Anchor(state, AnchorPhaseOf(machine) == AnchorPhase.Free);
                break;
            case "carpet":
                var wide = hero.Has("carpet2") ? hero.Gear.Wide(ArenaPower.CarpetWider) * (hero.Is("artillery") ? ArenaCores.ArtilleryCarpet : 1) : skill.Width;
                Lay("carpet", at, wide, ArenaPower.CarpetDelay, ArenaPower.CarpetSpread, ArenaPower.CarpetLength);
                if (hero.Has("carpet3"))
                    Lay("carpet", at, wide, ArenaPower.CarpetDelay + ArenaPower.CarpetAgain, ArenaPower.CarpetSpread, ArenaPower.CarpetLength, ArenaPower.CarpetAgainShare);
                break;
            case "jam":
                at = Jam(hero, machine, way, skill);
                break;
            case "workshop":
                Lay("workshop", from, skill.Width, 0, hero.Gear.Long(ArenaPower.WorkshopTime));
                if (hero.Is("engineer"))
                {
                    foreach (var mate in Battle.Members[team])
                    {
                        var share = hero.Gear.Strong(ArenaCores.EngineerMantle);
                        if (HeroOf(mate) is { Inside: null } ally && ally.DistanceTo(machine) <= skill.Width
                            && arena.Heroes[mate].Powers.MantleLeft < (ally.MaxHitPoints + ally.MaxArmour) * share)
                            Mantle(arena.Heroes[mate], ally, share);
                    }
                }
                break;
            case "ion":
                if (hero.Has("ion2"))
                {
                    Lay("ion", at, skill.Width * ArenaPower.IonTwinSize, ArenaPower.IonDelay, ArenaPower.IonGrow, share: ArenaPower.IonTwinShare);
                    Lay("ion", at + way * ArenaPower.IonTwinApart, skill.Width * ArenaPower.IonTwinSize, ArenaPower.IonDelay + ArenaPower.IonTwinAfter, ArenaPower.IonGrow, share: ArenaPower.IonTwinShare);
                }
                else
                    Lay("ion", at, skill.Width, ArenaPower.IonDelay, ArenaPower.IonGrow);
                break;
            case "turret":
                if (TurretSpot(at, TurretSizeOf(hero)) is not { } spot)
                    return "obstacles or uneven terrain";
                at = spot;
                SetUpTurret(arena, state, hero, team, spot, way);
                break;
            case "wall":
                Raise(Lay("wall", from + way * (machine.Radius + skill.Reach), hero.Has("wall2") ? hero.Gear.Wide(ArenaPower.WallWider) : skill.Width, 0, hero.Gear.Long(ArenaPower.WallTime), ArenaPower.WallThick));
                break;
            case "alarm":
                Lay("alarm", from, skill.Width, 0, hero.Gear.Long(hero.Has("alarm2") ? ArenaPower.AlarmLonger : ArenaPower.AlarmTime));
                break;
            case "mines":
                LayMine(state, hero, machine, at);
                if (hero.MineStock == hero.MineStore)
                    hero.NextMineAt = Time + wait;
                wait = --hero.MineStock > 0 ? ArenaPower.MineGap : MathF.Max(ArenaPower.MineGap, hero.NextMineAt - Time);
                break;
            case "smoke":
                Lay("smoke", from, hero.Has("smoke2") ? hero.Gear.Wide(ArenaPower.SmokeWider) : skill.Width, 0, hero.Gear.Long(ArenaPower.SmokeTime));
                break;
            case "takeover":
                TakeTroops(arena, state, hero, team, at, skill.Width);
                break;
        }
        hero.ReadyAt[slot] = Time + wait;
        // What hurts gives the hero away, as Wired's abilities do.
        if (skill.Id is not ("smoke" or "mines" or "anchor"))
            Reveal(state);
        Raise(new GameEvent(GameEventKind.ArenaSkillUsed, machine.Id, at, slot, skill.Id, Player: state.Player));
        return null;
    }

    /// <summary>What a reactor core has gathered goes into the great ability that begins.</summary>
    private static void Surge(ArenaPowers powers) => (powers.Surge, powers.Charge) = (powers.Charge, 0);

    /// <summary>The steady beam begins to burn.</summary>
    private void Burn(ArenaHero hero, Vector2 way)
    {
        Surge(hero.Powers);
        hero.Powers.BeamFrom = Time;
        hero.Powers.BeamUntil = Time + ArenaPower.BeamTime * (hero.Has("great2") ? ArenaPower.GreatLonger : 1);
        hero.Powers.BeamFacing = DetMath.Atan2(way.Y, way.X);
    }

    /// <summary>
    /// The hero's next shot sets off the ability made ready (user 2026-12-29: "die nächste normale Attacke"): a recoil shot goes with the
    /// round that has just left, a beam burns in place of the guns, from the next pull of the trigger for as long as it is held.
    /// </summary>
    private void UpdateArmed(WiredState state, ArenaHero hero, Machine machine)
    {
        var powers = hero.Powers;
        var (slot, skill) = (powers.Armed, hero.Skill(powers.Armed));
        if (Came(powers.ArmedUntil))
        {
            powers.Armed = -1;
            Raise(new GameEvent(GameEventKind.ArenaSkillLanded, machine.Id, machine.Position, slot, "let go", Player: state.Player));
            return;
        }
        var pulled = PlayerWeapons.GetValueOrDefault(machine.Id) != 0;
        powers.TriggerUp |= !pulled;
        if (Silenced(machine) || Stunned(hero, machine) || powers.Moving(Time) || hero.ChangeUntil is not null
            || !(skill.Id == "beam" ? pulled && powers.TriggerUp : state.LastShotAt >= powers.ArmedAt && AnchorPhaseOf(machine) == AnchorPhase.Free))
            return;
        var heading = machine.DrivenByPlayer && PlayerYaws.TryGetValue(machine.Id, out var yaw) ? yaw : Heading(machine);
        var way = new Vector2(DetMath.Cos(heading), DetMath.Sin(heading));
        powers.Armed = -1;
        if (skill.Id == "beam")
            Burn(hero, way);
        else
        {
            Cut(hero, machine, way, skill.Reach, skill.Width, ArenaPower.RecoilDamage, hero.Has("recoil2") ? ArenaPower.RecoilPushMore : ArenaPower.RecoilPush);
            Move(machine, powers, ArenaMotion.Recoil, -way * ArenaPower.RecoilBack, ArenaPower.RecoilTime);
        }
        hero.ReadyAt[slot] = Time + skill.Wait;
        Reveal(state);
        Raise(new GameEvent(GameEventKind.ArenaSkillUsed, machine.Id, machine.Position, slot, skill.Id, Player: state.Player));
    }

    /// <summary>What a hero's abilities deal against the table: by its stage and its modules. Its level and its team's points come on top as for its weapons.</summary>
    private static float SkillShare(ArenaHero hero) => hero.Gear.Strong(ArenaLines.SkillShare[hero.Stage]);

    /// <summary>An ability's hit, dealt by the hero.</summary>
    private void Strike(PlayerId player, Machine victim, float damage)
    {
        var dealer = HeroOf(player);
        Damage(victim, Math.Max(1, (int)MathF.Round(damage)), Players.RaceOf(player), dealer, SkillWeapon, player: player);
    }

    /// <summary>The machines of a hero's enemies out in the open, in the order of their ids.</summary>
    private List<Machine> Prey(PlayerId player)
    {
        var race = Players.RaceOf(player);
        return Machines.Where(m => !m.IsDead && m.Inside is null && AreEnemies(race, m.Race)).OrderBy(m => m.Id).ToList();
    }

    /// <summary>All enemies in a cone before the hero are hit, twice as hard from behind for a blade, and thrown back by a push.</summary>
    /// <returns>What they lost by it in all.</returns>
    private int Cut(ArenaHero hero, Machine machine, Vector2 way, float reach, float half, float damage, float push)
    {
        var least = DetMath.Cos(half * MathF.PI / 180);
        var player = machine.Owner;
        var dealt = 0;
        foreach (var victim in Prey(player))
        {
            var to = victim.Position - machine.Position;
            var distance = to.Length();
            if (distance - victim.Radius > reach + machine.Radius || distance > victim.Radius + 1 && Vector2.Dot(to / distance, way) < least || !OpenGround(machine, victim))
                continue;
            var away = distance > 0.1f ? to / distance : way;
            var behind = push <= 0 && Vector2.Dot(new Vector2(DetMath.Cos(victim.Facing), DetMath.Sin(victim.Facing)), away) > 0.3f;
            var before = victim.HitPoints + victim.Armour;
            Strike(player, victim, damage * SkillShare(hero) * (behind ? 2 : 1));
            dealt += before - Math.Max(0, victim.HitPoints) - victim.Armour;
            if (push > 0 && !victim.IsDead)
                Throw(victim, away * push, 0);
        }
        return dealt;
    }

    /// <summary>Whether no rise of the ground lies between two machines; what stands on it does not matter to an ability.</summary>
    private bool OpenGround(Machine from, Machine to) => Terrain is not { } ground || ground.FirstBlocked(AimPoint(from), AimPoint(to), ends: ShotEnds) is null;

    /// <summary>Throws a machine along; where a wall stops it short it is stunned for so long.</summary>
    private void Throw(Machine victim, Vector2 push, float stun)
    {
        if (victim == Arena!.BossMachine || Rooted(victim))
            return;
        var from = victim.Position;
        Shove(victim, push);
        if (stun > 0 && Vector2.Distance(from, victim.Position) < push.Length() * 0.6f)
            Stun(victim, stun);
        if (HeroStateOf(victim) is null)
            StartAfresh(victim);
    }

    /// <summary>
    /// The pulse goes to the first enemy machine in its way, marks it and blocks its abilities; with the chain on to the nearest
    /// other near that one. Where nothing is it goes as far as it reaches.
    /// </summary>
    /// <returns>Where it ends.</returns>
    private Vector2 Jam(ArenaHero hero, Machine machine, Vector2 way, ArenaSkill skill)
    {
        var player = machine.Owner;
        var prey = Prey(player);
        var first = prey.Where(m => OnStrip(m, machine.Position, way, skill.Reach + m.Radius, skill.Width) && OpenGround(machine, m))
            .OrderBy(m => Vector2.DistanceSquared(m.Position, machine.Position)).ThenBy(m => m.Id).FirstOrDefault();
        if (first is null)
            return machine.Position + way * skill.Reach;
        Shock(first);
        if (hero.Is("disruptor"))
        {
            foreach (var other in prey.Where(m => m != first && !m.IsDead && Vector2.Distance(m.Position, first.Position) - m.Radius <= hero.Gear.Wide(ArenaCores.DisruptorReach)))
            {
                Shock(other);
                Raise(new GameEvent(GameEventKind.ArenaSkillLanded, first.Id, other.Position, other.Id, "jam", Player: player));
            }
        }
        else if (hero.Has("jam2") && prey.Where(m => m != first && !m.IsDead && Vector2.Distance(m.Position, first.Position) <= ArenaPower.JamJump)
                .OrderBy(m => HeroStateOf(m) is null).ThenBy(m => Vector2.DistanceSquared(m.Position, first.Position)).ThenBy(m => m.Id).FirstOrDefault() is { } second)
        {
            Shock(second);
            Raise(new GameEvent(GameEventKind.ArenaSkillLanded, first.Id, second.Position, second.Id, "jam", Player: player));
        }
        return first.Position;

        void Shock(Machine victim)
        {
            Strike(player, victim, ArenaPower.JamDamage * SkillShare(hero));
            if (victim.IsDead)
                return;
            StatusOf(victim).SilentUntil = Time + ArenaPower.JamTime;
            Wired!.Located[victim.Id] = MathF.Max(Wired.Located.GetValueOrDefault(victim.Id), Time + ArenaPower.JamMark);
        }
    }

    /// <summary>Whether a machine stands on a strip that goes from a point so far, so wide to either side.</summary>
    private static bool OnStrip(Machine machine, Vector2 from, Vector2 way, float length, float half)
    {
        var to = machine.Position - from;
        var along = Vector2.Dot(to, way);
        return along >= -machine.Radius && along <= length && MathF.Abs(to.X * way.Y - to.Y * way.X) <= half + machine.Radius;
    }

    private void Mantle(ArenaHero hero, Machine machine, float share)
    {
        hero.Powers.MantleUntil = Time + ArenaPower.MantleTime;
        hero.Powers.MantleWhole = hero.Powers.MantleLeft = (machine.MaxHitPoints + machine.MaxArmour) * share;
    }

    /// <summary>A mine from the hero's store; beyond the most a hero has on the ground its oldest go.</summary>
    private void LayMine(WiredState state, ArenaHero hero, Machine machine, Vector2 place)
    {
        var mine = new LandMineState(_nextMineId++, machine.Race, OnFreeGround(place), state.Player);
        LandMines.Add(mine);
        Raise(new GameEvent(GameEventKind.MineLaid, machine.Id, mine.Position, mine.Id));
        while (LandMines.Count(m => m.Owner == state.Player) > hero.MostMines)
            LandMines.Remove(LandMines.Where(m => m.Owner == state.Player).MinBy(m => m.Id)!);
    }

    /// <summary>A hero's store of mines fills up one at a time, whether it is down or not.</summary>
    private void FillMines(ArenaHero hero)
    {
        if (hero.Line?.Id != "spy" || hero.MineStock >= hero.MineStore || !Came(hero.NextMineAt))
            return;
        hero.MineStock++;
        hero.NextMineAt = Time + hero.Skill(0).Wait;
    }

    /// <summary>What a mine deals: the original's 80 points, more from a hero with stronger abilities, in a growing arena by the hero that laid it.</summary>
    private int MineDamage(LandMineState mine) => !Growing || Arena!.Heroes.GetValueOrDefault(mine.Owner) is not { } hero ? (int)MathF.Round(GearOf(mine.Owner).Strong(80))
        : (int)MathF.Round(ArenaPower.MineDamage * SkillShare(hero) * ArenaBalance.Damage(hero.Level) * (hero.Is("minelayer") ? ArenaCores.MinelayerDamage : 1));

    /// <summary>Whether a player sees a mine: always its own team's, in a growing arena an enemy's only from near.</summary>
    public bool SeesMine(LandMineState mine, PlayerId player) => !Growing || !AreEnemies(Players.RaceOf(player), mine.Race)
        || HeroOf(player) is { } hero && Vector2.Distance(hero.Position, mine.Position) <= ArenaPower.MineSeen;

    /// <summary>The enemy's troops in a circle go over to the hero's side for a while, the nearest first; one already ill with the virus does not count.</summary>
    private void TakeTroops(ArenaRun arena, WiredState state, ArenaHero hero, int team, Vector2 at, float radius)
    {
        var most = hero.Has("takeover2") ? ArenaPower.TakenMore : ArenaPower.Taken;
        var ends = Time + hero.Gear.Long(hero.Has("takeover3") ? ArenaPower.TakenLonger : ArenaPower.TakenTime) * (hero.Is("puppeteer") ? ArenaCores.PuppetTime : 1);
        foreach (var troop in arena.Troops.Where(t => t.Team != team && !t.Machine.IsDead && Vector2.Distance(t.Machine.Position, at) - t.Machine.Radius <= radius)
            .OrderBy(t => Vector2.DistanceSquared(t.Machine.Position, at)).ThenBy(t => t.Machine.Id).ToList())
        {
            if (!IsInfected(troop.Machine) && most-- <= 0)
                break;
            Defect(troop.Machine, state.Race);
            troop.Machine.GiveTo(ArenaRun.Nobody);
            troop.Team = team;
            troop.Puppet = hero.Is("puppeteer");
            arena.Proving?.Still.Remove(troop.Machine.Id);
            troop.FallsAt = ends;
            troop.Step = Math.Clamp(arena.Steps(troop.Lane) - troop.Step, 1, arena.Steps(troop.Lane) - 1);
            troop.StirredAt = Time;
        }
    }

    // ---- a tick --------------------------------------------------------------------------------------

    /// <summary>What an ability of a hero's own does while it lasts: it carries the machine along, burns ahead, or runs out.</summary>
    private void UpdatePowers(WiredState state, ArenaHero hero, Machine machine)
    {
        var powers = hero.Powers;
        if (powers.StepAgainUntil > 0 && Came(powers.StepAgainUntil))
        {
            powers.StepAgainUntil = 0;
            hero.ReadyAt[0] = MathF.Max(hero.ReadyAt[0], Time + hero.Skill(0).Wait - ArenaPower.StepAgain);
        }
        if (powers.OverUntil > 0 && Came(powers.OverUntil))
        {
            powers.OverUntil = 0;
            powers.CoolUntil = Time + ArenaPower.OverloadCool;
            foreach (var weapon in machine.Weapons.Concat(machine.AutoGuns.SelectMany(a => a.Weapons)))
                TuneTo(weapon, null);
        }
        if (powers.MantleUntil > 0 && Came(powers.MantleUntil))
        {
            // What has held feeds the great ability.
            if (powers.MantleLeft > 0 && hero.Line?.Id == "knight")
                hero.ReadyAt[2] = MathF.Max(Time, hero.ReadyAt[2] - ArenaPower.MantleBack * powers.MantleLeft / powers.MantleWhole);
            powers.MantleUntil = powers.MantleLeft = 0;
        }
        if (powers.Armed >= 0)
            UpdateArmed(state, hero, machine);
        if (powers.BeamUntil > 0)
            UpdateBeam(state, hero, machine);
        if (powers.Site != 0)
            UpdateSite(hero, machine);
        if (powers.Motion != ArenaMotion.None)
            UpdateMotion(state, hero, machine);
    }

    /// <summary>An ability takes the machine along for so long; its driver has it back afterwards.</summary>
    private void Move(Machine machine, ArenaPowers powers, ArenaMotion motion, Vector2 way, float time)
    {
        powers.Motion = motion;
        (powers.MotionFrom, powers.MotionWay) = (machine.Position, way);
        (powers.MotionAt, powers.MotionEnds) = (Time, Time + time);
        powers.Struck.Clear();
        if (_motion.TryGetValue(machine.Id, out var rolling))
        {
            AnnounceStop(machine, rolling);
            StopDead(rolling);
        }
        if (!machine.DrivenByPlayer)
            StartAfresh(machine);
    }

    /// <summary>Where a leap comes down: on open ground a machine can drive away from, as near to the point as there is.</summary>
    private Vector2 Landing(Machine machine, Vector2 at)
    {
        var mobility = MobilityOf(machine);
        var cell = Nav.Cell(Nav.NearestFreePoint(machine.Position, mobility) ?? machine.Position);
        var ground = Nav.NearestPointIn(at, Nav.Region(cell.X, cell.Y, mobility), mobility) ?? machine.Position;
        var spot = FreeSpotFor(ground, machine.Radius, mobility, machine);
        return Vector2.Distance(spot, ground) < 15 ? spot : ground;
    }

    /// <summary>How fast an assault turns the hull to the way it goes, radians a second.</summary>
    private const float ChargeTurn = 16;

    private void UpdateMotion(WiredState state, ArenaHero hero, Machine machine)
    {
        var powers = hero.Powers;
        var done = Came(powers.MotionEnds);
        var whole = MathF.Max(Dt, powers.MotionEnds - powers.MotionAt);
        if (powers.Motion == ArenaMotion.Leap)
        {
            machine.Position = powers.MotionFrom + powers.MotionWay * Math.Clamp((Time - powers.MotionAt) / whole, 0, 1);
            if (!done)
                return;
            machine.Position = powers.MotionFrom + powers.MotionWay;
            _motion.Remove(machine.Id);
            var radius = hero.Skill(2).Width * (hero.Has("leap3") ? ArenaPower.LeapWider : 1);
            foreach (var victim in Prey(state.Player).Where(v => Vector2.Distance(v.Position, machine.Position) - v.Radius <= radius))
            {
                Strike(state.Player, victim, ArenaPower.LeapDamage * SkillShare(hero));
                Slow(victim, ArenaPower.LeapSlow, ArenaPower.LeapSlowTime);
            }
            if (hero.Is("shade"))
                powers.ShadeUntil = Time + ArenaCores.ShadeTime;
            Raise(new GameEvent(GameEventKind.ArenaSkillLanded, machine.Id, machine.Position, null, "leap", Player: state.Player));
        }
        else
        {
            var before = machine.Position;
            float Share(float at) => done && at >= Time ? 1 : Math.Clamp((at - powers.MotionAt) / whole, 0, 1);
            var step = powers.MotionWay * (Share(Time) - Share(Time - Dt));
            // Never past a wall: a long step goes in short ones.
            Shove(machine, step);
            if (powers.Motion == ArenaMotion.Burn && Arena!.Zones.Find(z => z.Id == powers.Trail) is { } trail)
            {
                // The fire follows its jets, no farther than it has come.
                var begins = powers.MotionFrom + trail.Way * (machine.Radius + ArenaPower.BurnAhead);
                trail.Length = MathF.Max(ArenaPower.BurnAhead, Vector2.Dot(begins - machine.Position, trail.Way) - machine.Radius);
                trail.At = begins - trail.Way * (trail.Length / 2);
            }
            if (powers.Motion == ArenaMotion.Charge)
            {
                // Its hull comes round to the way it storms, so that its wheels roll there.
                var turn = MathF.IEEERemainder(DetMath.Atan2(powers.MotionWay.Y, powers.MotionWay.X) - machine.Facing, 2 * MathF.PI);
                machine.Facing += Math.Clamp(turn, -ChargeTurn * Dt, ChargeTurn * Dt);
                RunInto(state, hero, machine, Vector2.Normalize(powers.MotionWay));
                // It has come to a wall itself.
                done |= step.LengthSquared() > 0.01f && Vector2.Distance(before, machine.Position) < step.Length() * 0.25f;
            }
            if (!done)
                return;
        }
        powers.Motion = ArenaMotion.None;
        powers.Struck.Clear();
    }

    /// <summary>The assault meets what stands in its way: each machine once, thrown ahead and to its side.</summary>
    private void RunInto(WiredState state, ArenaHero hero, Machine machine, Vector2 way)
    {
        foreach (var victim in Prey(state.Player))
        {
            if (hero.Powers.Struck.Contains(victim.Id) || victim.Stats.Locomotion == Locomotion.Glider
                || Vector2.Distance(victim.Position, machine.Position) > machine.Radius + victim.Radius + ArenaPower.ChargeMargin)
                continue;
            hero.Powers.Struck.Add(victim.Id);
            var troop = Arena!.Troops.Exists(t => t.Machine == victim);
            Strike(state.Player, victim, troop && hero.Has("charge3") ? 10_000 : ArenaPower.ChargeDamage * SkillShare(hero));
            Raise(new GameEvent(GameEventKind.WiredRammed, victim.Id, victim.Position, machine.Id));
            if (victim.IsDead)
                continue;
            var to = victim.Position - machine.Position;
            var side = to.X * -way.Y + to.Y * way.X >= 0 ? 1 : -1;
            Throw(victim, Vector2.Normalize(way + new Vector2(-way.Y, way.X) * (side * 0.6f)) * ArenaPower.ChargePush, ArenaPower.ChargeStun);
        }
    }

    /// <summary>The steady beam turns slowly to where the hero's gun points and burns all it goes through.</summary>
    private void UpdateBeam(WiredState state, ArenaHero hero, Machine machine)
    {
        var powers = hero.Powers;
        var let = machine.DrivenByPlayer && PlayerWeapons.GetValueOrDefault(machine.Id) == 0 && Time - powers.BeamFrom >= ArenaPower.BeamLeast;
        if (Came(powers.BeamUntil) || let || Stunned(hero, machine))
        {
            powers.BeamUntil = 0;
            return;
        }
        var goal = machine.DrivenByPlayer && PlayerYaws.TryGetValue(machine.Id, out var yaw) ? yaw : Heading(machine);
        var most = ArenaPower.BeamTurn * MathF.PI / 180 * Dt;
        powers.BeamFacing += Math.Clamp(MathF.IEEERemainder(goal - powers.BeamFacing, 2 * MathF.PI), -most, most);
        const int every = 4;
        if ((Tick + machine.Id) % every != 0)
            return;
        var way = new Vector2(DetMath.Cos(powers.BeamFacing), DetMath.Sin(powers.BeamFacing));
        var skill = hero.Skill(2);
        foreach (var victim in Prey(state.Player).Where(v => OnStrip(v, machine.Position, way, skill.Reach, skill.Width) && Vector2.Dot(v.Position - machine.Position, way) > 0 && OpenGround(machine, v)))
            Strike(state.Player, victim, ArenaPower.BeamDamage * SkillShare(hero) * (1 + powers.Surge * ArenaCores.ReactorSurge) * every * Dt);
    }

    /// <summary>What the abilities have left on the ground strikes when its time comes, burns, mends or goes.</summary>
    private void UpdateZones(ArenaRun arena)
    {
        foreach (var id in arena.Statuses.Keys.Where(id => Find<Machine>(id) is not { IsDead: false }).ToList())
            arena.Statuses.Remove(id);
        foreach (var troop in arena.Troops)
        {
            if (troop.FallsAt is { } falls && Came(falls) && !troop.Machine.IsDead)
            {
                troop.Spent = true;
                (troop.Machine.LastHitBy, troop.Machine.LastHitByPlayer) = (null, null);
                troop.Machine.HitPoints = 0;
            }
        }
        const int every = 5;
        for (var i = 0; i < arena.Zones.Count; i++)
        {
            var zone = arena.Zones[i];
            if (zone.Team < 0)
                UpdateBossZone(arena, zone);
            switch (zone.Kind)
            {
                case "grenade" when Came(zone.StrikeAt):
                    foreach (var victim in Within(zone, zone.Radius))
                        Strike(zone.Owner, victim, ArenaPower.GrenadeDamage * zone.Share);
                    Landed(zone, zone.At);
                    if (arena.Heroes[zone.Owner] is var thrower && thrower.Is("grenadier"))
                        arena.Zones.Add(new ArenaZone(arena.NextZone++, "splinters", zone.Owner, zone.Team, zone.Way, 0, zone.Radius, Time, Time,
                            Time + thrower.Gear.Long(ArenaCores.SplinterTime), zone.Share) { At = zone.At });
                    break;
                case "splinters" when (Tick + zone.Id) % every == 0:
                    Splinter(zone, Within(zone, zone.Radius), every * Dt);
                    break;
                case "wall":
                    MendAtWall(arena, zone);
                    break;
                case "ion" when Came(zone.StrikeAt):
                    // The column burns outwards and hits each machine once, as it gets there.
                    var inner = ArenaPower.IonInner * zone.Radius / 12;
                    var width = zone.Radius * Math.Clamp((Time - zone.StrikeAt) / ArenaPower.IonGrow, 0, 1);
                    foreach (var victim in Within(zone, width).Where(v => !zone.Struck.Contains(v.Id)))
                    {
                        zone.Struck.Add(victim.Id);
                        Strike(zone.Owner, victim, ArenaPower.IonDamage * zone.Share * (Vector2.Distance(victim.Position, zone.At) - victim.Radius <= inner ? 1 : ArenaPower.IonOuterShare));
                    }
                    if (zone.Done++ == 0)
                        Landed(zone, zone.At);
                    break;
                case "carpet":
                    while (zone.Done < ArenaPower.CarpetSteps && Came(zone.StrikeAt + zone.Done * ArenaPower.CarpetSpread / ArenaPower.CarpetSteps))
                    {
                        var length = zone.Length / ArenaPower.CarpetSteps;
                        var from = zone.At + zone.Way * (zone.Done * length - zone.Length / 2);
                        zone.Done++;
                        foreach (var victim in Prey(zone.Owner).Where(v => !zone.Struck.Contains(v.Id) && OnStrip(v, from, zone.Way, length, zone.Radius)))
                        {
                            zone.Struck.Add(victim.Id);
                            Strike(zone.Owner, victim, ArenaPower.CarpetDamage * zone.Share);
                        }
                        Landed(zone, from + zone.Way * (length / 2));
                    }
                    break;
                case "burn" when (Tick + zone.Id) % every == 0:
                    foreach (var victim in Prey(zone.Owner).Where(v => OnStrip(v, zone.At - zone.Way * (zone.Length / 2), zone.Way, zone.Length, zone.Radius)))
                    {
                        Strike(zone.Owner, victim, ArenaPower.BurnDamage * zone.Share * every * Dt);
                        if (!victim.IsDead)
                            StatusOf(victim).HotUntil = Time + ArenaPower.HeatTime;
                    }
                    break;
                case "workshop":
                    Mend(arena, zone);
                    break;
                case "alarm":
                    Alert(arena, zone);
                    break;
            }
            if (!Came(zone.Until))
                continue;
            Lower(zone);
            arena.Zones.RemoveAt(i--);
        }

        List<Machine> Within(ArenaZone zone, float radius) => Prey(zone.Owner).Where(v => Vector2.Distance(v.Position, zone.At) - v.Radius <= radius).ToList();

        void Landed(ArenaZone zone, Vector2 at) =>
            Raise(new GameEvent(GameEventKind.ArenaSkillLanded, 0, at, zone.Id, $"{zone.Kind}:{zone.Radius.ToString("0.0", CultureInfo.InvariantCulture)}", Player: zone.Owner));
    }

    /// <summary>A repair field mends the machines of its team in it, half as much one that was just hit.</summary>
    private void Mend(ArenaRun arena, ArenaZone zone)
    {
        var owner = arena.Heroes[zone.Owner];
        if (owner.Has("workshop2") && HeroOf(zone.Owner) is { } moving)
            zone.At = moving.Position;
        foreach (var player in Battle!.Members[zone.Team])
        {
            if (HeroOf(player) is not { Inside: null } ally || Vector2.Distance(ally.Position, zone.At) - ally.Radius > zone.Radius)
                continue;
            var share = owner.Gear.Strong(ArenaPower.WorkshopMend) * Dt * (Time - Wired!.Heroes[player].LastHitAt < ArenaPower.WorkshopHit ? 0.5f : 1);
            AddHitPoints(ally, ally.MaxHitPoints * share);
            if (ally.Armour < ally.MaxArmour)
                ally.ArmourRegen += ally.MaxArmour * share;
            if (!owner.Has("workshop3"))
                continue;
            var ready = arena.Heroes[player].ReadyAt;
            for (var slot = 0; slot < ready.Length; slot++)
                ready[slot] -= ready[slot] > Time ? Dt : 0;
        }
        foreach (var troop in arena.Troops)
        {
            if (troop.Team == zone.Team && !troop.Machine.IsDead && Vector2.Distance(troop.Machine.Position, zone.At) - troop.Machine.Radius <= zone.Radius)
                AddHitPoints(troop.Machine, troop.Machine.MaxHitPoints * owner.Gear.Strong(ArenaPower.WorkshopMend) * Dt);
        }
    }

    // ---- what the abilities do to a machine -----------------------------------------------------------

    private ArenaStatus StatusOf(Machine machine)
    {
        if (!Arena!.Statuses.TryGetValue(machine.Id, out var status))
            Arena.Statuses[machine.Id] = status = new ArenaStatus();
        return status;
    }

    private void Slow(Machine machine, float share, float time)
    {
        if (machine.IsDead || machine == Arena!.BossMachine)
            return;
        var status = StatusOf(machine);
        if (status.SlowUntil > Time && status.Slow > share)
            return;
        (status.Slow, status.SlowUntil) = (share, Time + time);
    }

    /// <summary>Nobody is stunned longer than <see cref="ArenaPower.MostStun"/>, nor again for a while after.</summary>
    private void Stun(Machine machine, float time)
    {
        if (machine.IsDead || machine == Arena!.BossMachine)
            return;
        var status = StatusOf(machine);
        if (Time < status.StunGuard)
            return;
        status.StunUntil = Time + MathF.Min(ArenaPower.MostStun, time);
        status.StunGuard = status.StunUntil + ArenaPower.StunGuard;
        if (GrownHero(machine) is { } hero && hero.Powers.Motion != ArenaMotion.Leap)
            hero.Powers.Motion = ArenaMotion.None;
        Raise(new GameEvent(GameEventKind.ArenaStunned, machine.Id, machine.Position));
    }

    /// <summary>Whether a machine's abilities are blocked now.</summary>
    public bool Silenced(Machine machine) => Growing && Arena!.Statuses.TryGetValue(machine.Id, out var status) && status.SilentUntil > Time;

    /// <summary>Whether an ability holds a machine where it is, or carries it along: its own driving waits.</summary>
    private bool ArenaHolds(Machine machine)
    {
        if (!Growing)
            return false;
        return Arena!.Statuses.TryGetValue(machine.Id, out var status) && status.StunUntil > Time
            || GrownHero(machine) is { } hero && (hero.Powers.Moving(Time) || hero.Powers.BeamUntil > Time || hero.Powers.Site != 0 && !machine.DrivenByPlayer);
    }

    /// <summary>Whether a machine's weapons are silent: stunned, on its way through the air, changing, behind a beam or cooling down.</summary>
    private bool ArenaHoldsFire(Machine machine) => Growing && (machine == Arena!.BossMachine || Arena.Proving?.Still.Contains(machine.Id) == true || ArenaHolds(machine)
        || GrownHero(machine) is { } hero && (hero.ChangeUntil is not null || hero.Powers.CoolUntil > Time || hero.Powers.Site != 0
            || hero.Powers.Armed >= 0 && hero.Skill(hero.Powers.Armed).Id == "beam"));

    /// <summary>The share of its speed a machine goes at in a growing arena.</summary>
    private float ArenaPace(Machine machine)
    {
        var pace = Arena!.Statuses.TryGetValue(machine.Id, out var status) && status.SlowUntil > Time ? 1 - status.Slow : 1;
        if (GrownHero(machine) is not { } hero)
            return pace;
        // The Bumblebee's fall makes a team faster for a while.
        pace *= 1 + Arena.SpeedOf(Battle!.TeamOf(machine.Owner), Time);
        return hero.ChangeUntil is not null ? pace * ArenaPower.ChangePace : pace;
    }

    /// <summary>Whether a machine stands in a cloud of smoke, where nobody farther than a few metres can pick it out.</summary>
    private bool InSmoke(Actor seeker, Actor target)
    {
        if (!Growing || target is not Machine || !AreEnemies(seeker.Race, target.Race) || LocatedFor(target.Id) > 0
            || Vector2.Distance(seeker.Position, target.Position) - target.Radius <= ArenaPower.SmokeNear)
            return false;
        foreach (var zone in Arena!.Zones)
        {
            if (zone.Kind == "smoke" && Vector2.Distance(zone.At, target.Position) <= zone.Radius)
                return true;
        }
        return false;
    }

    /// <summary>The share of a hit that hot plates, a step just made and the virus' milder drain make of it.</summary>
    private float ArenaSkillShare(Actor target, Actor? shooter, string? weapon)
    {
        var share = 1f;
        if (Arena!.Statuses.TryGetValue(target.Id, out var status) && status.HotUntil > Time)
            share *= 1 + ArenaPower.Heat;
        if (weapon == VirusRules.Weapon && HeroStateOf(target) is not null)
            share *= ArenaPower.VirusShare;
        else if (weapon != SkillWeapon && GrownHero(shooter) is { } hero && hero.Powers.BoostUntil > Time)
            share *= 1 + ArenaPower.StepBoost;
        return share;
    }

    /// <summary>What a shield plate or a mantle lets through of a hit; false when nothing.</summary>
    private bool ArenaGuards(Actor target, Actor? shooter, string? weapon, ref int damage)
    {
        if (shooter is not null && weapon != SkillWeapon && weapon != VirusRules.Weapon && !Salvo.Is(weapon) && WallBetween(shooter.Position, target.Position) is { } wall)
        {
            BatterWall(wall.Wall, shooter.Race, damage);
            return false;
        }
        if (target is not Machine machine || GrownHero(machine) is not { } hero)
            return true;
        var powers = hero.Powers;
        if (powers.PlateUntil > Time && weapon != VirusRules.Weapon && shooter is not null)
        {
            var heading = Heading(machine);
            var way = shooter.Position - machine.Position;
            var cos = hero.Has("plate2") ? ArenaPower.WidePlateCos : ArenaPower.PlateCos;
            if (way.LengthSquared() > 1e-4f && Vector2.Dot(Vector2.Normalize(way), new Vector2(DetMath.Cos(heading), DetMath.Sin(heading))) >= cos)
            {
                powers.GuardedAt = Time;
                return false;
            }
        }
        if (powers.MantleUntil <= Time || powers.MantleLeft <= 0)
            return true;
        powers.GuardedAt = Time;
        var taken = MathF.Min(powers.MantleLeft, damage);
        powers.MantleLeft -= taken;
        damage -= (int)MathF.Round(taken);
        if (hero.Is("reactorcore"))
            powers.Charge = MathF.Min(1, powers.Charge + taken / ((machine.MaxHitPoints + machine.MaxArmour) * ArenaCores.ReactorFull));
        // Never what an ability dealt, or two bulwarks would throw one hit back and forth.
        if (hero.Is("bulwark") && weapon != SkillWeapon && weapon != VirusRules.Weapon && shooter is Machine { IsDead: false } from && taken > 0)
            Damage(from, Math.Max(1, (int)MathF.Round(taken * ArenaCores.BulwarkBack)), machine.Race, weapon: SkillWeapon, player: machine.Owner);
        if (powers.MantleLeft <= 0)
        {
            powers.MantleUntil = powers.MantleLeft = 0;
            Slow(machine, ArenaPower.MantleSlow, ArenaPower.MantleSlowTime);
            Raise(new GameEvent(GameEventKind.ArenaSkillLanded, machine.Id, machine.Position, null, "mantle", Player: machine.Owner));
        }
        return damage > 0;
    }

    /// <summary>A Reaper's kill brings its leap back sooner.</summary>
    private void ReadyLeap(ArenaHero killer)
    {
        if (killer.Line?.Id == "reaper" && killer.ReadyAt[2] > Time)
            killer.ReadyAt[2] = killer.Has("leap2") ? Time : Time + (killer.ReadyAt[2] - Time) / 2;
    }

    /// <summary>Which way a machine's weapons point, in radians, for the shield and the cut the game draws there.</summary>
    public float HeadingOf(Machine machine) => Heading(machine);

    /// <summary>How far a hero's leap is, 0 to 1; null while it does not leap. For the view.</summary>
    public float? LeapShare(Machine machine) => Growing && GrownHero(machine)?.Powers is { Motion: ArenaMotion.Leap } powers
        ? Math.Clamp((Time - powers.MotionAt) / MathF.Max(Dt, powers.MotionEnds - powers.MotionAt), 0, 1) : null;

    /// <summary>How high a machine is off the ground, for the view: a hero in a leap, one a blow has thrown up; 0 on it. Below 0 the Bumblebee, which flies lower than its model hangs.</summary>
    public float LeapHeight(Machine machine)
    {
        if (!Growing)
            return 0;
        if (Arena!.Fight is { } fight && fight.Id == machine.Id)
            return BossHeight(fight);
        if (Arena.Statuses.TryGetValue(machine.Id, out var status) && status.LiftUntil > Time)
        {
            var up = Math.Clamp((Time - status.LiftFrom) / MathF.Max(Dt, status.LiftUntil - status.LiftFrom), 0, 1);
            return 7 * 4 * up * (1 - up);
        }
        if (GrownHero(machine)?.Powers is not { Motion: ArenaMotion.Leap } powers)
            return 0;
        var t = Math.Clamp((Time - powers.MotionAt) / MathF.Max(Dt, powers.MotionEnds - powers.MotionAt), 0, 1);
        return (4 + powers.MotionWay.Length() * 0.22f) * 4 * t * (1 - t);
    }

    /// <summary>The seconds an anchor takes to lock or to come free.</summary>
    private float AnchorTimeOf(Machine machine) => GrownHero(machine) is { } hero ? hero.Has("anchor2") ? ArenaPower.AnchorQuick : ArenaPower.AnchorTime : WiredBalance.AnchorTime;
}
