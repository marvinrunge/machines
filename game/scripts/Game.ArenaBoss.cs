using Godot;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// The bosses of a growing arena, seen and heard: the atom sign that lights up on the Gorilla's back, the Bumblebee's blue ball,
// what each attack looks like, the shield about their lair and what is called out. Arena is the remake's own addition.
public partial class Game
{
    private static readonly Color BallColour = new(0.25f, 0.55f, 1f), CoreColour = new(1f, 0.42f, 0.05f);

    /// <summary>Where the Gorilla's sign sits, in its head's own axes (ahead, up, right), and how wide it is.</summary>
    private static readonly Vector3 SignAt = new(-4.32f, 2.05f, 0);

    private const float SignWidth = 4.2f;

    /// <summary>The boss whose lights hang on its view: the sign, the ball, and the seconds to its next sparks.</summary>
    private int _litBoss;

    private MeshInstance3D? _bossSign, _bossBall, _bossDome;
    private double _bossSparks;

    /// <summary>The lights of the boss, every frame.</summary>
    private void LightBoss(ArenaRun arena, double delta)
    {
        var fight = arena.Fight;
        if (_litBoss != 0 && _litBoss != (fight?.Id ?? 0))
        {
            _bossSign?.QueueFree();
            _bossBall?.QueueFree();
            (_bossSign, _bossBall, _litBoss) = (null, null, 0);
        }
        var now = World.Time;
        var shielded = fight is null ? 0 : Math.Clamp(1 - (now - fight.ShieldedAt) / 0.7f, 0, 1);
        if (shielded > 0 && _bossDome is null)
        {
            _effects.AddChild(_bossDome = Effects.NewShield(HudInk.Gold, -1));
            _bossDome.GlobalTransform = new Transform3D(Basis.Identity.Scaled(new Vector3(1, 0.5f, 1) * arena.Map.Boss.Leash), ActorView.World(arena.Map.Boss.Position));
        }
        if (_bossDome is not null)
        {
            _bossDome.Visible = shielded > 0;
            _bossDome.SetInstanceShaderParameter("strength", shielded * 0.8f);
            _bossDome.SetInstanceShaderParameter("struck", shielded);
        }
        if (fight is null || !_views.TryGetValue(fight.Id, out var view))
            return;
        _litBoss = fight.Id;
        _bossSparks -= delta;
        if (fight.Kind.Id == ArenaBosses.Gorilla)
        {
            // Beside the model, not hung from it: what a machine's damage does to its meshes would do for the sign.
            if (_bossSign is null)
                _effects.AddChild(_bossSign = Effects.NewAtomSign(CoreColour, SignWidth));
            _bossSign.Visible = view.Visible;
            _bossSign.GlobalTransform = view.PartTransform("head") * new Transform3D(new Basis(Vector3.Up, -Mathf.Pi / 2), SignAt);
            var glows = fight.CoreGlows(now);
            var energy = glows ? Math.Clamp((now - fight.CoreFrom) / 0.25f, 0, 1) * Math.Clamp((fight.CoreUntil - now) / 0.4f, 0, 1) : 0;
            _bossSign.SetInstanceShaderParameter("energy", 0.15f + energy * (0.95f + 1.3f * fight.CoreLoad + 0.2f * MathF.Sin(now * 12)));
            _bossSign.SetInstanceShaderParameter("load", fight.CoreLoad);
        }
        else
        {
            if (_bossBall is null)
                _effects.AddChild(_bossBall = FxShaders.NewOrb(BallColour, 3, 1));
            var charges = fight.BallCharges(now) && !fight.BallLaid;
            _bossBall.Visible = charges && view.Visible;
            if (charges)
            {
                var grown = Math.Clamp((now - fight.BallFrom) / ArenaBosses.BallCharges, 0, 1);
                _bossBall.GlobalPosition = BallAt(view);
                _bossBall.Scale = Vector3.One * (1.5f + 5 * grown);
                _bossBall.SetInstanceShaderParameter("energy", 2 + 3 * grown + 3 * fight.BallLoad);
            }
            if (fight.Landed(now) && _bossSparks <= 0)
            {
                _bossSparks = 0.45;
                _effects.SparkShower(view.Centre, Vector3.Up, 16, BallColour.Lightened(0.4f));
            }
        }
        if (fight.Slumped(now) && _bossSparks <= 0)
        {
            _bossSparks = 0.3;
            _effects.SparkShower(view.Centre + Vector3.Up * 2, Vector3.Up, 24, CoreColour);
        }
    }

    /// <summary>Where the Bumblebee's ball charges: under its abdomen, behind.</summary>
    private static Vector3 BallAt(ActorView view) => view.Centre - view.GlobalBasis.X * view.Bounds.Size.X * 0.22f - Vector3.Up * view.Bounds.Size.Y * 0.35f;

    /// <summary>What an attack throws, beside its mark: a rocket or the ball coming down; null for the others.</summary>
    private ZoneLook? BossLookOf(ArenaZone zone, Node3D node, Vector3 at)
    {
        switch (zone.Kind)
        {
            case GameWorld.BossRocket:
                const float Falls = 0.6f, High = 70;
                var rocket = FxShaders.NewStreak(new Color(1f, 0.6f, 0.25f), 4, 1.1f, 8);
                node.AddChild(rocket);
                var slant = new Vector3(0.25f, 1.6f, 0.15f).Normalized();
                return new ZoneLook
                {
                    Node = node,
                    Follow = now =>
                    {
                        var left = zone.StrikeAt - now;
                        rocket.Visible = left is > 0 and < Falls;
                        if (rocket.Visible)
                            rocket.LookAtFromPosition(at + slant * (High * left / Falls), at - slant * 10, Vector3.Up);
                    },
                };
            case GameWorld.BossBall:
                var from = World.Arena?.Fight is { } fight && _views.TryGetValue(fight.Id, out var bee) ? BallAt(bee) : at + Vector3.Up * 12;
                var ball = FxShaders.NewOrb(BallColour, 4, 6.5f);
                node.AddChild(ball);
                return new ZoneLook
                {
                    Node = node,
                    Follow = now =>
                    {
                        var t = Math.Clamp((now - zone.From) / MathF.Max(0.05f, zone.StrikeAt - zone.From), 0, 1);
                        ball.Visible = t < 1;
                        ball.GlobalPosition = from.Lerp(at + Vector3.Up * 2, t) + Vector3.Up * (MathF.Sin(t * MathF.PI) * 22);
                    },
                };
            default:
                return null;
        }
    }

    private void ShowBossLanded(GameEvent e, string kind, Vector3 at, float radius, ActorView? view)
    {
        switch (kind)
        {
            case GameWorld.BossPunch:
                _effects.KickUp(at, new Vector2(12, 12));
                _effects.LocatePulse(at, radius, HudInk.Warning);
                _effects.Explosion(at + Vector3.Up, 5);
                _audio.Play("SID_PUCHIT", at);
                CameraRig.Shake(at, 5, 0.6f);
                break;
            case GameWorld.BossSweep:
                _effects.KickUp(at, Vector2.One * radius);
                _effects.LocatePulse(at, radius, HudInk.Warning);
                _audio.Play("SID_PUCHIT", at);
                CameraRig.Shake(at, 4, 0.5f);
                break;
            case GameWorld.BossRocket:
                _effects.Explosion(at + Vector3.Up, radius * 0.8f);
                _audio.Play("SID_XPLODE", at);
                CameraRig.Shake(at, 1.6f, 0.35f);
                break;
            case GameWorld.BossBall:
                _effects.Blast(at, radius, BallColour);
                _effects.LocatePulse(at, radius, BallColour);
                _effects.SparkShower(at + Vector3.Up * 2, Vector3.Up, 70, BallColour.Lightened(0.4f));
                _audio.Play("SID_IONCANNON", at);
                CameraRig.Shake(at, 4, 0.6f);
                break;
            case GameWorld.BossFlight:
                _effects.Explosion(at + Vector3.Up, radius * 0.9f);
                _effects.Scorch(at, radius * 1.4f);
                _audio.Play("SID_XPLODE", at);
                CameraRig.Shake(at, 2.2f, 0.4f);
                break;
            case GameWorld.BossSting when view is not null && World.Arena?.Zones.Find(z => z.Id == e.Other) is { } strip:
                var end = ActorView.World(strip.At + strip.Way * (strip.Length / 2)) + Vector3.Up;
                _effects.Bolt(view.Centre, end, HudInk.Warning, 0.8f, 0.15f);
                _effects.SparkShower(end, Vector3.Up, 14, HudInk.Warning);
                _audio.Play("SID_PULSECANNON", view.Centre);
                break;
        }
    }

    private static string BossGift(ArenaBossKind kind) => kind.Damage > 0
        ? Lang.T("{0} % more damage for {1} s", (int)MathF.Round(kind.Damage * 100), (int)ArenaBalance.BossBoost)
        : Lang.T("{0} % faster for {1} s", (int)MathF.Round(kind.Speed * 100), (int)ArenaBalance.BossBoost);

    /// <summary>What a boss of a growing arena does, called out and heard. True if the event was one of its.</summary>
    private bool ShowBossEvent(WiredHud hud, GameEvent e, Vector3 at, int own)
    {
        var view = _views.GetValueOrDefault(e.Actor);
        switch (e.Kind)
        {
            case GameEventKind.ArenaBossComing:
                hud.Call(Lang.T("{0} comes in {1} s", ArenaBosses.Of(e.Detail!).Name, e.Other ?? 0), BossGift(ArenaBosses.Of(e.Detail!)), HudInk.Gold, 3);
                _audio.PlayGui("gui/sounds/waypoint.wav");
                return true;
            case GameEventKind.ArenaBossCame:
                hud.Call(Lang.T("{0} is here", ArenaBosses.Of(e.Detail!).Name), Lang.T(e.Detail == ArenaBosses.Gorilla
                    ? "Take it from behind, when the sign on its back glows"
                    : "Shoot at its blue ball while it charges, and at it when it has landed"), HudInk.Gold, 3.6f);
                _audio.PlayGui("gui/sounds/waypoint.wav");
                _effects.LocatePulse(at, 40, HudInk.Gold);
                return true;
            case GameEventKind.ArenaBossFell:
                if (e.Other is not { } winner)
                    return true;
                hud.Call(winner == own ? Lang.T("Your team beat {0}", ArenaBosses.Of(e.Detail!).Name) : Lang.T("The enemy beat {0}", ArenaBosses.Of(e.Detail!).Name),
                    BossGift(ArenaBosses.Of(e.Detail!)), winner == own ? HudInk.Gold : HudInk.Danger, 3.2f);
                _audio.PlayGui(winner == own ? "gui/sounds/taskmach.wav" : "gui/sounds/hpcritic.wav");
                CameraRig.Shake(at, 0.5f, 0.8f);
                return true;
            case GameEventKind.ArenaBossAttacks:
                ShowBossAttack(e, at, view);
                return true;
            case GameEventKind.ArenaBossShielded:
                if (e.Player == Me)
                    hud.Refuse(Lang.T("Too far: only from inside its circle"));
                return true;
            case GameEventKind.ArenaBossBurst:
                var middle = view?.Centre ?? at + Vector3.Up * 6;
                var ball = e.Detail == "ball";
                _effects.Explosion(middle, 7);
                _effects.LocatePulse(at, 26, ball ? BallColour : CoreColour);
                _effects.SparkShower(middle, Vector3.Up, 80, ball ? BallColour.Lightened(0.4f) : CoreColour);
                _audio.Play("SID_XPLODE_CONSTR_SMALL", at);
                CameraRig.Shake(at, 4, 0.6f);
                view?.Shake();
                if (e.Player is { } by && World.Battle!.TeamOf(by) == own)
                    hud.Call(Lang.T(ball ? "The ball has burst" : "The core has burst"), Lang.T("Hit it now, it lies still"), HudInk.Gold, 2);
                return true;
            case GameEventKind.ArenaBossAway:
                if (World.HeroOf(Me) is { } hero && NVector2.Distance(hero.Position, e.Position) < 90)
                    hud.Call(Lang.T("{0} goes home", ArenaBosses.Of(e.Detail!).Name), Lang.T("It mends there: fight it close to its lair"), HudInk.Warning, 2.4f);
                return true;
            default:
                return false;
        }
    }

    private void ShowBossAttack(GameEvent e, Vector3 at, ActorView? view)
    {
        if (view is null)
            return;
        switch (e.Detail)
        {
            case GameWorld.BossPunch:
                // Its fists come down as the ground is struck.
                view.Play("punchA", Machines.Sim.Combat.Blast.PunchLanding / ArenaBosses.PunchWarns);
                _audio.Play("SID_PUNCH", view.Centre);
                break;
            case GameWorld.BossSweep:
                view.Play("punchB", Machines.Sim.Combat.Blast.PunchLanding / ArenaBosses.SweepWarns);
                _audio.Play("SID_PUNCH", view.Centre);
                break;
            case GameWorld.BossRocket:
                for (var side = -1; side <= 1; side += 2)
                {
                    var shoulder = view.Centre + view.GlobalBasis.Z * (side * view.Bounds.Size.Z * 0.25f) + Vector3.Up * view.Bounds.Size.Y * 0.3f;
                    _effects.Bolt(shoulder, shoulder + new Vector3(0, 60, side * 6), new Color(1f, 0.6f, 0.25f), 1, 0.4f);
                    _effects.SparkShower(shoulder, Vector3.Up, 30);
                }
                _audio.Play("SID_MLAUNCH8", view.Centre);
                break;
            case GameWorld.BossBall:
                _audio.Play("SID_ELECTRICCHARGE", view.Centre);
                break;
            case GameWorld.BossFlight:
                _effects.KickUp(at, new Vector2(8, 8));
                _audio.Play("SID_FLY_BLAST", view.Centre);
                break;
        }
    }
}
