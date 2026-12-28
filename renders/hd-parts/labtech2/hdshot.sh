# HD Builder for the arm comparison
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
MACHINES_LOOK=Hd MACHINES_STUDIO="C:/Projekte/machines/renders/hd-parts/labtech2/builder,BUILDER" MACHINES_STUDIO_VIEW=35,25 timeout 110 "$G" --path game res://scenes/Studio.tscn >/dev/null 2>&1; find renders/hd-parts/labtech2/builder -name '*context*'
