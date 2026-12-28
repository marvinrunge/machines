"""One-off: the paint shop hooked into the showroom; showroom.ps1 -Trial; the eye box copy in all races."""
R = "C:/Projekte/machines/"
def edit(f, *ab):
    raw = open(R + f, "rb").read(); bom = raw[:3] == b"\xef\xbb\xbf"; crlf = b"\r\n" in raw; t = raw.decode("utf-8-sig").replace("\r\n", "\n")
    for a, b in ab: assert t.count(a) == 1, (f, t.count(a), a[:80]); t = t.replace(a, b)
    open(R + f, "wb").write((b"\xef\xbb\xbf" if bom else b"") + (t.replace("\n", "\r\n") if crlf else t).encode("utf8"))
edit("game/scripts/Showroom.cs",
     ("        public readonly Node3D?[] Faces = new Node3D?[Looks.Length];\n", "        public readonly Node3D?[] Faces = new Node3D?[Looks.Length];\n        // The race its HD look is shown in, and how many of its meshes the paint shop painted (Showroom.Paint).\n        public Race Race = Race.Red;\n        public int Painted;\n"),
     ("                    case Key.G: ToggleEditor(); break;\n", "                    case Key.G: ToggleEditor(); break;\n                    case Key.L: TogglePaint(); break;\n"),
     ("case Key.N or Key.Pagedown: Jump(_current + 1); break;", "case Key.N or Key.Pagedown: Jump(_current + 1); PaintMoved(); break;"),
     ("case Key.P or Key.Pageup: Jump(_current - 1); break;", "case Key.P or Key.Pageup: Jump(_current - 1); PaintMoved(); break;"),
     ("        Jump(int.Parse(at[0]) - 1);\n", "        Jump(int.Parse(at[0]) - 1);\n        PaintForShot();\n"),
     ("F eyes · T turn · Esc quit", "F eyes · T turn · L Lackierung · Esc quit"),
     ("/// G: the part editor for a built HD model", "/// L: the paint shop: the HD look's race, colours and wear (Showroom.Paint).\n/// G: the part editor for a built HD model"))
edit("game/scripts/LackShader.cs", ("    /// <summary>\n    /// Gives everything painted so under", "    /// <summary>Whether anything under <paramref name=\"root\"/> is painted so.</summary>\n    public static bool Paints(Node root) => root.FindChildren(\"*\", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>()\n        .Any(i => i.Mesh is { } mesh && Enumerable.Range(0, mesh.GetSurfaceCount()).Any(s => Is(mesh.SurfaceGetMaterial(s))));\n\n    /// <summary>\n    /// Gives everything painted so under"))
edit("tools/showroom.ps1", ("    [switch]$Buildings,\n", "    [switch]$Buildings,\n    [string]$Trial = \"\",\n"), ("$env:MACHINES_SHOWROOM = $Only\n", "$env:MACHINES_SHOWROOM = $Only\n$env:MACHINES_HD_TRIAL = $Trial\n"),
     ("# -Buildings shows the buildings instead.\n", "# -Buildings shows the buildings instead; -Trial <folder> takes HD models from there first (ones not in the game yet).\n"), ("[-Only GRUNT] [-Buildings] [-NoBuild]", "[-Only GRUNT] [-Buildings] [-Trial <folder>] [-NoBuild]"))
edit("renders/hd-parts/rad/c5_augen.py", ("i = bpy.data.images.load(a + \"albedo.png\"); w, h", "for c in (\"\", \"-blue\", \"-green\", \"-yellow\"):\n  i = bpy.data.images.load(a + \"albedo\" + c + (\".jpg\" if c else \".png\")); w, h"), ("\nv = np.load", "\n  v = np.load"), ("\np[..., :3] *=", "\n  p[..., :3] *="), ("b + \"albedo.png\"", "b + \"albedo\" + c + \".png\""))
