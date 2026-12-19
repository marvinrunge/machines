using System.Text.Json.Nodes;
using Machines.Game;
using Xunit;

namespace Machines.Tests.Import;

/// <summary>A part moved in the showroom's editor and written into its built model (RigAdjust).</summary>
public class RigAdjustTests
{
    private const string Model = """
        {"parts":[],"rig":{"faceplate":1,"eye":[0.5,0,0],"nodes":[
          {"name":"root","parent":-1,"transform":[1,0,0,0,1,0,0,0,1,0,0,0],"parts":[]},
          {"name":"fplat","parent":0,"transform":[1,0,0,0,1,0,0,0,1,2,0,1],"parts":[{"positions":[1,0,0,0,1,0],"normals":[1,0,0,0,1,0]}],
           "sprites":[{"centre":[0,0,0],"width":1,"height":1}]},
          {"name":"gun","parent":1,"transform":[1,0,0,0,1,0,0,0,1,0,0,3],"parts":[{"positions":[0,0,0]}]}],
         "animations":{"walk":{"duration":1,"tracks":[{"node":2,"samples":[[1,0,0,0,1,0,0,0,1,0,0,3]]}]}}}}
        """;

    private static double[] Numbers(JsonNode? n) => n!.AsArray().Select(x => x!.GetValue<double>()).ToArray();

    [Fact]
    public void A_moved_part_carries_its_meshes_sprites_eye_and_children_but_keeps_its_own_transform()
    {
        var model = JsonNode.Parse(Model)!;
        // A quarter turn about z, then 1 up.
        RigAdjust.Bake(model, 1, [0, 1, 0, -1, 0, 0, 0, 0, 1, 0, 0, 1]);
        var nodes = model["rig"]!["nodes"]!;
        Assert.Equal([1, 0, 0, 0, 1, 0, 0, 0, 1, 2, 0, 1], Numbers(nodes[1]!["transform"]));
        Assert.Equal([0, 1, 1, -1, 0, 1], Numbers(nodes[1]!["parts"]![0]!["positions"]));
        Assert.Equal([0, 1, 0, -1, 0, 0], Numbers(nodes[1]!["parts"]![0]!["normals"]));
        Assert.Equal([0, 0, 1], Numbers(nodes[1]!["sprites"]![0]!["centre"]));
        Assert.Equal([0, 0.5, 1], Numbers(model["rig"]!["eye"]));
        Assert.Equal([0, 1, 0, -1, 0, 0, 0, 0, 1, 0, 0, 4], Numbers(nodes[2]!["transform"]));
        Assert.Equal([0, 1, 0, -1, 0, 0, 0, 0, 1, 0, 0, 4], Numbers(model["rig"]!["animations"]!["walk"]!["tracks"]![0]!["samples"]![0]));
        // The gun's own mesh is untouched; it moves with its new transform.
        Assert.Equal([0, 0, 0], Numbers(nodes[2]!["parts"]![0]!["positions"]));
    }

    [Fact]
    public void The_flat_parts_follow_the_rig()
    {
        var model = JsonNode.Parse(Model)!;
        RigAdjust.Bake(model, 1, [1, 0, 0, 0, 1, 0, 0, 0, 1, 0.5, 0, 0]);
        RigAdjust.Flatten(model);
        var parts = model["parts"]!.AsArray();
        Assert.Equal(2, parts.Count);
        Assert.Equal([3.5, 0, 1, 2.5, 1, 1], Numbers(parts[0]!["positions"]));
        Assert.Equal([2.5, 0, 4], Numbers(parts[1]!["positions"]));
    }
}
