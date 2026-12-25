using Godot;

namespace Machines.Game;

// The crash planet's map for the story's HUD (StoryHud.Map; play test 2026-12-12, A1-01, A1-02): its ground's picture and
// the map's key.
public partial class Game
{
    /// <summary>
    /// The match's map from straight above: the picture the look took of the scenario (<see cref="MiniMaps"/>, taken behind
    /// the loading screen the first time the scenario is played), or the original's overview of the planet with the
    /// original ground; null where neither is there.
    /// </summary>
    internal Texture2D? StoryMapGround
    {
        get
        {
            if (MiniMaps.For(MatchRequest.Current.Scenario) is { } taken)
                return taken;
            if (!_storyPlanetMapAsked)
                (_storyPlanetMapAsked, _storyPlanetMap) = (true, _assets.PlanetMap(World.Planet.Name));
            return _storyPlanetMap;
        }
    }

    private Texture2D? _storyPlanetMap;
    private bool _storyPlanetMapAsked;

    /// <summary>Whether a key is the map's where the story has a map (the crash planet): first person's Next weapons leaves it be there.</summary>
    private bool StoryMapKey(InputEventKey key) => World.Story is { Fog.Any: true } && KeyMap.Is(key, KeyMap.Act.Map);
}
