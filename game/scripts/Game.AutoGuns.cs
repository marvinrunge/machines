using Godot;
using Machines.Sim.Combat;
using Machines.Sim.World;

namespace Machines.Game;

// What the player has to do with a Wired hero's automatic guns (GameWorld.AutoGuns.cs): nothing, but that one key silences
// them, for lying in wait or sparing something, and lets them fire again. The remake's own.
public partial class Game
{
    private bool _autoGunsHeld;

    /// <summary>A drive's weapons with the bit that silences the automatic guns while the player holds them (<see cref="AutoGun.HoldBit"/>).</summary>
    private int WithAutoGuns(Machine machine, int weapons) =>
        !_autoGunsHeld || machine.AutoGuns.Count == 0 ? weapons : weapons < 0 ? int.MaxValue : weapons | AutoGun.HoldBit;

    /// <summary>The key of the automatic guns, for a hero that has any.</summary>
    private bool AutoGunInput(InputEvent @event)
    {
        if (!KeyMap.Is(@event, KeyMap.Act.AutoGuns) || _driven is not { AutoGuns.Count: > 0 })
            return false;
        _autoGunsHeld = !_autoGunsHeld;
        MenuSounds.Gui("weapchng.wav");
        return true;
    }

    /// <summary>Whether a shot came from one of a hero's automatic guns: it flies to what that gun fires at, not to where the driver looks.</summary>
    private bool IsAutoGun(GameEvent shot) =>
        shot.Gun >= 0 && World.Find<Machine>(shot.Actor) is { AutoGuns.Count: > 0 } machine && shot.Gun >= machine.Weapons.Count;
}
