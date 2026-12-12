# Godot 4.8: what the remake can use

Checked 2026-12-12 against the 4.8 release page (https://godotengine.org/releases/4.8/), the 4.8 migration guide and
the class reference. The game was on 4.7.2 then and is on 4.8 since 2026-12-12, Forward+, C# on .NET 10.

## Upgrading

The upgrade itself is small:

- **.NET:** 4.8 needs at least .NET 10, and every project here already targets `net10.0`. Nothing to do.
- **Where 4.7.2 is named:** `game/Machines.csproj` (`Godot.NET.Sdk/4.7.2`), `config/features` in `game/project.godot`,
  `GODOT_VERSION` in `.github/workflows/build.yml`, and `docs/DEVELOPMENT.md` (the editor and the export templates).
- **Alt+Enter:** 4.8 adds a built-in full-screen toggle (`ui_toggle_fullscreen`). It goes around `OptionsPage.FullScreen`,
  so the saved setting and the window can disagree. Either turn it off with
  `display/window/size/enable_toggle_fullscreen_shortcut=false`, or have the options page follow the window's mode.
- **Other breaking changes** (BlendSpace2D `triangles`, `DisplayServer.orientation_changed`, `ClassDB.can_instantiate`,
  `Node3D._enter_world`, GDExtension shadowing): none of them is used in `game/scripts`.
- **New-project defaults** (multi-bounce AO, balloon focus, ignoring joypads while the window is unfocused) do not
  reach an existing project. Each one has to be switched on by hand.

## Tried on the branch

Branch `godot-4.8-features` runs on 4.8 with contact shadows on from Medium up (`QualityTiers.ContactShadows`, the sun
only, never in the classic look), multi-bounce AO, alpha-test coverage for the grass's mipmaps and Alt+Enter left
off. It builds with no warnings. The before and after pictures (hilly map, High, 1920×1080) are in
`renders/godot-4.8/` (`before/`, `after/`, side by side in `compare/`), kept on the machine they were taken on, not
in git (48 MB). What they show:

- **Grass and bushes stand on the ground.** Each tuft gets a dark foot where it meets the ground, and the bushes'
  shadows close up under their leaves. Contact shadows read the cut-out grass correctly, with no solid cards.
- **Machines:** the shadows under tracks and legs reach right up to them and no longer stop short.
- **Grainy, jagged shadow edges, fixed.** There were two causes. The contact shadows' blur (default 1) is noise and
  laid a checkerboard along the edges, so it is now 0. The sun's soft shadows had the grain since before 4.8: the
  sun's disc (1.2°) makes them PCSS shadows, sampled with a pattern that turns from pixel to pixel. High sampled them
  at `SoftLow`, and nothing smooths over the frames since FSR 2 became the player's choice. Each tier now samples
  one step more: Medium `SoftLow`, High `SoftMedium`, Ultra `SoftUltra` (as the films). Measured GPU time, meadow
  in first person at 1080p (RTX 2070 Super): 13.4 ms before, SoftMedium +0.4 ms, SoftHigh +1 ms, SoftUltra +4 ms.
  A smaller sun disc or no PCSS gave harder edges with grain still in them.
- **Hard dark slits at the tufts' roots, softened.** Blur did not help: the slits stayed at every value, and from
  0.35 up the checkerboard came back. They came from `rendering/lights_and_shadows/contact_shadow/surface_thickness`
  (Godot's default 0.01), how thick the trace takes what it passes to be, so each blade shadowed the blades behind it.
  It is now 0.005. At 0.04 the slits grew and a slab of shadow appeared under the constructor's arm. At 0.003 the
  tufts lost their feet and the gap under the machines' tracks came back. The other hidden setting, `shadow_length`
  (Short, Medium, Long), stays at Medium.
- **Dotted shadows on the bushes, fixed (in 4.7.2 too).** Where one leaf card lay just over another, its shadow fell
  in a scatter of dark dots. The cause was PCSS, the soft shadow Godot draws when the sun has a size
  (`LightAngularDistance` 1.2°): its search for what casts the shadow is noisy for casters a hair above the surface. The
  dots stayed with hard shadows, with SoftUltra, with an 8192 shadow map, with a 120 m reach, without alpha to coverage
  and with more bias. They went with a sun of size 0. The sun now lights at size 0 with the fixed blur of 1.5, and the
  sun disc in the procedural sky comes from a twin light that lights nothing (`SkyMode` SkyOnly, 1.2°). Shadow edges
  look the same as before, and the meadow costs the same (13.9 ms against 13.8 ms on High).
- Alpha-test coverage does not show at these distances. Look further out than 150 m before keeping it for that reason.

## Worth doing, most effect first

### 1. Screen-space contact shadows: grass, stones, machines' feet

This is the big one for the remake. Today the grass and the stones cast **no** shadows (`GroundScatter.AddPiece(...,
shadows: false)`). A shadow-map texel is larger than a tuft, so they only flickered. That leaves tufts and pebbles
lit as if they float. Contact shadows are traced in screen space from the depth buffer, so tufts that small get a
dark foot without a larger shadow map. Machines' tracks and legs get a firmer contact with the ground too.

- Enable: project setting `rendering/lights_and_shadows/contact_shadow/enabled` (off by default).
- Per light: `Light3D.shadow_contact_shadows_allow` (default `true`) and `shadow_contact_shadows_blur`
  (`PARAM_CONTACT_SHADOW_BLUR`, `0` sharp, default `1`). Only the **directional** light (the sun) uses it in 4.8.
- Cost: about 0.1 ms at 1080p on an RTX 2070 Super, and around 1 ms at 4K on an RTX 5090. One report says the
  normal-roughness prepass costs even with no light using it. SSAO already needs that prepass, so it costs us
  nothing extra from Medium up.

Where it fits:

- `QualityTiers`: a new `ContactShadows => Q >= GraphicsQuality.Medium`, applied with the shadow settings in `Apply`.
- `PlanetLook` sun (line 139): set the blur. Check how it looks on `PaintedShadows` planets, where the sun casts
  no shadow map. It is unclear whether contact shadows need `ShadowEnabled`.
- Films (`Cinematic.Quality`): on.

Things to check by eye once the editor is on 4.8:

- **Grass uses alpha scissor plus alpha to coverage.** The release notes do not say whether cut-out materials
  write the depth the trace reads. If the tufts show up as solid cards in their contact shadows, raise the
  scissor threshold or try `ALPHA_HASH`.
- **Dithering:** the trace is noisy and meant to be smoothed by TAA or FSR 2. With MSAA plus SMAA (our default
  without FSR 2), it may show as grain at 4K. Raise the blur, or keep contact shadows to Ultra, or to FSR 2.
- **How far the shadow reaches is set in pixels.** It changes with render scale (Low draws at 0.67), so tune the
  look on High.
- Swaying and trampled grass is fine, because it is traced from the frame's own depth.
- The 4.8 notes do not state Mobile or Compatibility support. We only ship Forward+.

### 2. Preserve alpha test coverage: grass that stays thick far away

The grass blades are a 128 px alpha-scissor texture made in code (`GroundScatter.Blades`) with
`image.GenerateMipmaps()`. Plain mipmaps average the alpha down, so far blades drop below the 0.3 threshold and
thin out. Part of why the grass seems to "end" before it fades at 200–250 m is this. 4.8 adds
`Image.generate_mipmaps(..., preserve_alpha_test_coverage, alpha_test_threshold)`. Pass `true, 0.3f` to match
`ALPHA_SCISSOR_THRESHOLD`. It is a one-line change. The same applies to the keyed classic textures in
`ClassicAssets` (lines 1294–1399) and the bushes and dead trees, if they are cut out. For imported textures it is
the Import dock's **Preserve Alpha Test Coverage** option.

### 3. Multi-bounce ambient occlusion

Forward+ only. It brightens SSAO in deep creases the way bounced light would, so corners stop going muddy black
under strong SSAO. It is free to try: `rendering/lights_and_shadows/multi_bounce_occlusion/enabled=true` (on by default
only in new projects). Compare the hangar and the base interiors before and after.

### 4. Trail3D for shots and engines

A new node for ribbons: lifetime by time or distance, billboarded, UVs pinned in the world, and our own shader on
it. It suits the missiles, the flyers' wing-tip trails and tracer rounds. Today those are particles
(`Effects.VapourTrail`, `ProjectileViews`). Particle trails break into puffs at speed, and a ribbon does not.
This is new work, not a swap, so it belongs after the look items above.

### 5. Smaller items

- **Fog in sky reflections:** non-volumetric fog now reaches the WorldEnvironment's sky reflections. Shiny hulls on
  hazy planets should stop reflecting a clear sky. You get it on upgrade. Check that the look still suits.
- **Makima interpolation** for animation tracks: smooth with less overshoot than cubic. Useful for camera paths in
  the films (`FilmCamera`) if they are keyframed.
- **Physics queries without allocation:** we use no Godot raycasts in `game/scripts` (the sim does its own), so
  this does nothing for us.
- **Faster C#/C++ interop** and faster removal of many children: you get these on upgrade. Removal helps when a big
  battle is cleared.
- **Texture mip streaming:** only helps with large texture sets. Try it if VRAM becomes a limit on planets with the
  HD textures, not before.
- **Label auto font size:** could replace hand-sized labels in the classic GUI where translated text overflows.

## Not in 4.8

The release has no wind or foliage system, no MultiMesh or LOD changes, no FSR or upscaling changes, and no general
shadow-quality changes. The wind and trampling in `GroundScatter` stay as they are.
