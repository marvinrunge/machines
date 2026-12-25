using Godot;

namespace Machines.Game;

// The deck's look in the game: the one of the match under way, and reading a planet's file.
public sealed partial record DeckLook
{
    /// <summary>The look of the deck of the match under way.</summary>
    public static DeckLook Current { get; set; } = Ship;

    /// <summary>The look of a planet's deck: its .look file over the ship's light, or the ship's light without one (or with one that cannot be read).</summary>
    public static DeckLook Load(string planet)
    {
        var file = System.IO.Path.Combine(Paths.Data.PlanetsFolder, planet, planet + ".look");
        if (!System.IO.File.Exists(file))
            return Ship;
        try
        {
            return Parse(System.IO.File.ReadAllText(file));
        }
        catch (Exception exception) when (exception is System.IO.IOException or UnauthorizedAccessException or FormatException)
        {
            GD.PushWarning($"deck look {planet}: {exception.Message}");
            return Ship;
        }
    }

    /// <summary>A colour of a look as Godot's.</summary>
    public static Color Colour(System.Numerics.Vector3 rgb) => new(rgb.X, rgb.Y, rgb.Z);
}
