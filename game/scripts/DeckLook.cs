using System.Globalization;
using System.Numerics;

namespace Machines.Game;

/// <summary>
/// The light of a deck indoors, the view's alone (the sim knows nothing of it): the ambient light, the haze the lamps
/// shine through and its own glow, how far a corridor reaches and what it fades into, and the colours of the deck's
/// ceiling lamps and of its emergency lamps. Every value starts as the prologue's ship has it; a deck sets its own in
/// <c>data/planets/&lt;name&gt;/&lt;name&gt;.look</c>, a line each (<c>//</c> starts a comment; colours are red green blue, 0 to 1):
/// <code>
/// ambient   r g b [energy]     the light where no lamp shines (the colour is small: the ship's is 0.04 0.042 0.05;
///                              the deck's metal takes little of it, so the mood is rather the next four)
/// haze      r g b [density]    the haze's colour in a lamp's light and how thick it is (the ship's: 0.012)
/// glow      r g b [energy]     the haze's own light, without any lamp: embers, a leak, ice (the ship's: none)
/// fog       begin end          metres: where a corridor starts to fade, and where it is gone (the ship's: 25 140)
/// dark      r g b              what the far end of a corridor fades into (the ship's: black)
/// lamp      r g b [energy]     the ceiling lamps of a group that is "on" (the ship's energy: 1.7)
/// emergency r g b [energy]     the wall lamps of a group on "emergency" (the ship's energy: 0.7)
/// kit       name               the walls, floors and pillars from another kit: its props are <c>name_wall</c> and so on in
///                              place of <c>kit_wall</c> (Props.Get), the ship's where it has none, and no ceiling unless it has
///                              one (then the lamps hang on the walls, DeckLayout.Open): <c>ctrl</c>, the original's "control"
///                              planet, open and black above (tools/blender/control_kit.py, its doors, lamps and dressing
///                              tools/blender/control_props.py)
/// roof                         a ceiling from that kit where it has one (ctrl_ceiling), its lamps still on the walls
/// </code>
/// PlanetLook (the environment) and DeckView (the lamps) read <see cref="Current"/> (DeckLook.Game.cs), which
/// Game.BuildGround sets for each match before either is made. This file knows nothing of Godot, so the tests read every
/// deck's look with it (GreyboxDeckTests).
/// </summary>
public sealed partial record DeckLook
{
    public Vector3 Ambient { get; init; } = new(0.04f, 0.042f, 0.05f);
    public float AmbientEnergy { get; init; } = 1;
    public Vector3 Haze { get; init; } = new(0.55f, 0.56f, 0.6f);
    public float HazeDensity { get; init; } = 0.012f;
    public Vector3 Glow { get; init; }
    public float GlowEnergy { get; init; }
    public float FogBegin { get; init; } = 25;
    public float FogEnd { get; init; } = 140;
    public Vector3 Dark { get; init; }
    public Vector3 Lamp { get; init; } = new(1f, 0.88f, 0.72f);
    public float LampEnergy { get; init; } = 1.7f;
    public Vector3 Emergency { get; init; } = new(1f, 0.12f, 0.07f);
    public float EmergencyEnergy { get; init; } = 0.7f;

    /// <summary>The kit the deck is built from in place of the ship's (empty: the ship's).</summary>
    public string Kit { get; init; } = "";

    /// <summary>Whether the deck is shut above with its kit's own ceiling (the ship's always is).</summary>
    public bool Roof { get; init; }

    /// <summary>The ship's light, the prologue's: what a deck without a look file has.</summary>
    public static DeckLook Ship { get; } = new();

    /// <summary>The look a file sets over the ship's light.</summary>
    /// <exception cref="FormatException">A line is not one of a look's, or its numbers are not numbers or out of range.</exception>
    public static DeckLook Parse(string text)
    {
        var look = Ship;
        var number = 0;
        foreach (var raw in text.Split('\n'))
        {
            number++;
            var comment = raw.IndexOf("//", StringComparison.Ordinal);
            var words = (comment < 0 ? raw : raw[..comment]).Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries);
            if (words.Length == 0)
                continue;
            if (words is ["kit", var kit])
            {
                look = look with { Kit = kit };
                continue;
            }
            if (words is ["roof"])
            {
                look = look with { Roof = true };
                continue;
            }
            var values = new float[words.Length - 1];
            for (var i = 0; i < values.Length; i++)
            {
                if (!float.TryParse(words[i + 1], NumberStyles.Float, CultureInfo.InvariantCulture, out values[i]) || values[i] < 0)
                    throw new FormatException($"line {number}: \"{words[i + 1]}\" is not a number of a look");
            }
            var colour = values.Length >= 3 ? new Vector3(values[0], values[1], values[2]) : default;
            float Fourth(float otherwise) => values.Length > 3 ? values[3] : otherwise;
            look = (words[0], values.Length) switch
            {
                ("ambient", 3 or 4) => look with { Ambient = colour, AmbientEnergy = Fourth(look.AmbientEnergy) },
                ("haze", 3 or 4) => look with { Haze = colour, HazeDensity = Fourth(look.HazeDensity) },
                ("glow", 3 or 4) => look with { Glow = colour, GlowEnergy = Fourth(1) },
                ("fog", 2) when values[1] > values[0] => look with { FogBegin = values[0], FogEnd = values[1] },
                ("dark", 3) => look with { Dark = colour },
                ("lamp", 3 or 4) => look with { Lamp = colour, LampEnergy = Fourth(look.LampEnergy) },
                ("emergency", 3 or 4) => look with { Emergency = colour, EmergencyEnergy = Fourth(look.EmergencyEnergy) },
                _ => throw new FormatException($"line {number}: \"{raw.Trim()}\" is not a line of a look"),
            };
        }
        return look;
    }
}
