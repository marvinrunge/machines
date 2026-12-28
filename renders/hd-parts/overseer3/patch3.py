import re
p="tools/race-recolour.ps1"; s=open(p,encoding="utf8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"; s=s.replace("\r\n","\n")
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("    const double SecondSatNone = 0.45, SecondSatFull = 0.6, SecondValueNone = 0.45, SecondValueFull = 0.65;",
"""    static double SecondSatNone = 0.45, SecondSatFull = 0.6, SecondValueNone = 0.45, SecondValueFull = 0.65;
    // A map with pale, worn yellow and no rust or ochre beside it: the yellow counts from a duller and darker tone on.
    public static void Pale(bool on) {
        SecondSatNone = on ? 0.28 : 0.45; SecondSatFull = on ? 0.4 : 0.6; SecondValueNone = on ? 0.2 : 0.45; SecondValueFull = on ? 0.35 : 0.65;
    }""")
r("# Maps whose yellow is all warning stripes",'# Maps whose yellow is pale and worn, on plain steel (the Overseer 3\'s legs came out in patches, 2026-12-21).\n$pale = "^administrator-3-overseer-leg$"\n# Maps whose yellow is all warning stripes')
r("        [RacePaint]::Amber = $folder.Name -match $amber\n","        [RacePaint]::Amber = $folder.Name -match $amber\n        [RacePaint]::Pale($folder.Name -match $pale)\n")
open(p,"w",encoding="utf8",newline="").write(s.replace("\n",nl))
