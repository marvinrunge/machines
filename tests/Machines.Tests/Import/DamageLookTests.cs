namespace Machines.Tests.Import;

/// <summary>What damage does to the look of a machine or building (<see cref="DamageLook"/>).</summary>
public class DamageLookTests
{
    private const float Fresh = 0.3f;

    [Fact]
    public void Damage_shows_and_a_repair_takes_all_of_it_back()
    {
        var whole = DamageLook.Of(Fresh, served: 60, lost: 0);
        var hurt = DamageLook.Of(Fresh, served: 60, lost: 0.9f);
        Assert.Equal(0, whole.Wreck);
        Assert.Equal(1, hurt.Wreck, 0.001f);
        Assert.True(hurt.Age > whole.Age + 0.4f);

        // Step by step repaired it looks less and less of a wreck, and whole again as if it had never been hit.
        var before = hurt;
        for (var lost = 0.9f; lost > 0; lost -= 0.1f)
        {
            var now = DamageLook.Of(Fresh, 60, lost);
            Assert.True(now.Wreck <= before.Wreck && now.Age <= before.Age);
            before = now;
        }
        Assert.Equal(whole, DamageLook.Of(Fresh, 60, 0));
    }

    [Fact]
    public void Time_in_the_field_wears_the_paint_but_makes_no_wreck()
    {
        var (age, wreck) = DamageLook.Of(Fresh, served: 5000, lost: 0);
        Assert.Equal(0.6f, age, 0.001f);
        Assert.Equal(0, wreck);
        Assert.Equal(1, DamageLook.Of(Fresh, 0, 0, weathered: true).Age, 0.001f);
    }
}
