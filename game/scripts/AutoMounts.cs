using System.Runtime.CompilerServices;
using Godot;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Game;

/// <summary>
/// The automatic mounts of a Wired hero's model: parts called <c>auto1</c> to <c>auto3</c>, on the shoulders, wings, back, chest
/// or chin of the chassis that have them. A model without them, a stand-in's, is given them where <see cref="HeroDonors.AutoAt"/>
/// says. The remake's own addition, as all of Wired.
/// </summary>
public static class AutoMounts
{
    // A rig given its mounts, kept with the rig it came from, as what HeroRig learns of a body is kept by the body.
    private static readonly ConditionalWeakTable<Rig, Rig> Given = [];

    /// <summary>A chassis' rig with a part for each of its automatic mounts: itself where the model has them all.</summary>
    public static Rig On(Rig body, WiredChassis chassis)
    {
        var parts = body.Nodes.Select(n => new RigPart(n.Parent, n.Name)).ToArray();
        var missing = chassis.Slots.Where(s => s.Mounting.IsAuto() && RigGraft.MountOf(parts, s.Mounting) < 0).Select(s => s.Mounting).ToList();
        return missing.Count == 0 ? body : Given.GetValue(body, _ => With(body, chassis.Id, missing));
    }

    private static Rig With(Rig body, string chassis, List<Mounting> missing)
    {
        var parent = body.UpperBody > 0 ? body.UpperBody : Math.Max(0, Array.FindIndex(body.Nodes, n => n.Name == "body"));
        var nodes = missing.Select(mounting =>
        {
            var at = HeroDonors.AutoAt(chassis, mounting);
            return new RigNode(parent, new Transform3D(Basis.Identity, new Vector3(at.Ahead, at.Up, at.Aside)), null, HeroDonors.AutoPart(mounting)!);
        });
        return new Rig
        {
            Nodes = [.. body.Nodes, .. nodes],
            UpperBody = body.UpperBody,
            Animations = body.Animations,
            Wheels = body.Wheels,
            Tracks = body.Tracks,
            Idle = body.Idle,
            Working = body.Working,
            Weapons = body.Weapons,
            Lights = body.Lights,
            Flaps = body.Flaps,
            Faceplate = body.Faceplate,
            Eye = body.Eye,
        };
    }

    /// <summary>What turns on the automatic mounts that carry something: <paramref name="mountOf"/> says which part of the new rig each is.</summary>
    public static RigTurret[] Turrets(Rig body, IEnumerable<Mounting> armed, Func<Mounting, int> mountOf)
    {
        var parts = body.Nodes.Select(n => new RigPart(n.Parent, n.Name)).ToArray();
        return armed.Where(m => m.IsAuto() && mountOf(m) >= 0).Select(mounting =>
        {
            var at = RigGraft.MountOf(parts, mounting);
            var ahead = body.Nodes[at].Rest.Basis.X;
            for (var p = body.Nodes[at].Parent; p > 0 && p != body.UpperBody; p = body.Nodes[p].Parent)
                ahead = body.Nodes[p].Rest.Basis * ahead;
            return new RigTurret(mountOf(mounting), mounting, body.Nodes[at].Rest.Origin, Mathf.Atan2(ahead.Z, ahead.X));
        }).ToArray();
    }
}
