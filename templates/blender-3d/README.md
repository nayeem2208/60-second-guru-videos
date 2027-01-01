# Blender 3D (test style, 23 Dec 2026)

> **Owner rules, 30 Dec 2026 (top priority):** (1) **Check the final mp4 before posting**: look at frames of out/video.mp4 every 0.25 s
> and around every cut for glitches, and make sure every word is readable (the 30 Dec video was too bright behind the text: no
> blown-out walls behind the headline, light bloom, a dark panel with white text over bright shots). (2) **Detailed, natural 3D, not a
> children's cartoon:** texture and colour variation on every object (a potato gets a lumpy displaced shape, eye spots, speckles,
> patchy colour, dirt in crevices), imperfect shapes, small real-world props, and proper key / fill / rim lighting with a darker
> background. Details in the playbook's "Owner's notes from 30 Dec 2026".
>
> **Owner rules, 29 Dec 2026:** (1) **No text inside the 3D render.** Words, numbers, YES / NO buttons, labels and stamps all go in the
> 2D layer (scenes.js); older notes below about extruded 3D numbers and 3D buttons are replaced by this. (2) **Fun first:** open on a
> comic beat and explain with light gags (see the playbook's "Fun first" section): props squash, wobble, bonk and react.

A soft "clay toy" 3D look in the channel's white and sky-blue brand, made with
Blender in the cloud workspace (no laptop needed). The owner asked for it on
23 Dec 2026 because most AI Reels doing well are 3D. **First test video:**
"The slow car always catches you" (`example/`).

## What it looks like

- A curved white studio backdrop that fades to pale sky blue, soft area lights,
  rounded glossy props (cars, traffic lights, bars, buttons, big extruded red or
  white numbers).
- **No host on screen (owner, 23 Dec 2026: "no need of that boy underneath").** The
  first test had the 3D host Guru at the bottom of every shot; from the next video the
  subject fills the frame instead. `host()` stays in lib3d.py but is not used. Without
  the host, aim the camera a little lower (target z about 0.3-0.6) or move it closer so
  the props fill the lower half too, and keep readable things below the headline.
- Flash shots turn the whole backdrop sky blue (the "big turn" frames).
- The 2D layer from the mascot-host style sits on top: the building headline (DM Sans
  with red italic serif key words, size 66), the mono top strip with a counter and
  progress ring, and red rubber stamps.
- Voice: **ElevenLabs** (Samara X, British female, `eleven_v4`), one take for the
  whole script; plus ElevenLabs sound effects (car brake, impact boom).

## Pipeline

1. **Script** in `script.md` as usual (scenes with markers).
2. **Voice:** generate one ElevenLabs take of the whole narration (generations_count 1),
   download it to `assets/narration.mp3`, and set
   `"voice": { "provider": "recording", "src": "assets/narration.mp3" }` in video.json
   (`pace` 1.12 speeds it up without changing pitch). `explainroo voice .` splits it
   into scenes and writes `build/timeline.json` (scene starts, words, markers).
3. **Blender:** a per-video `build3d.py` imports `lib3d.py`, reads `build/timeline.json`,
   and builds one shot per scene in its own zone along X (40 m apart), with camera
   keys per scene, the host, lip sync from the word times, and props that pop in on
   words. Test with `--stills 0,0.3,2,...` (PNG stills in `out3d/stills/`), then
   `--render` (frames in `out3d/frames/`, resumable: existing frames are skipped).
4. **Clips:** `make_clips.py` cuts the frames into one 1080x1920 clip per scene
   (`assets/clips/<scene>.mp4`).
5. **Overlay:** `scenes.js` plays each clip full frame (`s.clip(..., { full: true })`)
   and draws the headline, top strip, stamps, jolts and sounds on top.
6. `explainroo check`, stills, `render`, `verify` as usual.

## Setup in a fresh cloud session

```bash
uv venv -q -p 3.13 ~/bvenv
pip download bpy --no-deps -d /tmp/bpy    # ~430 MB wheel, Blender 5.3.x for Python 3.13
uv pip install -p ~/bvenv/bin/python /tmp/bpy/bpy-*.whl numpy
~/bvenv/bin/python example/build3d.py --stills 0,1,3
```

## Speed and cost (2-core cloud workspace)

- Cycles on CPU (Eevee needs a GPU and fails here). 540x960, 10 samples, adaptive
  sampling, OpenImageDenoise, persistent data, 24 fps, upscaled to 1080x1920:
  about **8 s a frame**, so a 37 s video (~890 frames) renders in **about 2 hours**.
  Start the daily run early enough, or render the day before.
- ElevenLabs: about 260-300 credits for a 35-40 s narration, 8 credits per sound
  effect (Starter plan: 30,383 credits a month).
- Claude usage: building a new video's shots is more work than a 2D video
  (estimate 1.3-1.5x once this template exists; the first build was more).

## Layout rules learned on the first test

- Keep everything the viewer must read **below ~30% of the frame height**: the
  headline and top strip live in the top 300-560 px. Big 3D numbers at about z 3.1
  (size 1.9) in a zone, signs and plates at z 3.3 or lower, bars max ~3 m tall.
- The camera looks at about z 1.0 from (x-5, -14, 6.2); the visible width at the
  road is only about 6.8 m, so keep props within x-3 .. x+3.5 of the zone centre.
  A 4 m car fills more than half the frame.
- Keep the camera at least ~6 m high when it moves in, or the camera-parented host
  sinks into the floor.
- Arms hang along -Z: raising them sideways is a rotation about **Y** (left +, right -),
  forward is a negative X rotation.

## Lessons from the first no-host video (24 Dec 2026, Claude live translation)

- **Speed:** on this run Cycles took ~12-13 s a frame (not 8), so a 34 s video at 24 fps
  would have needed ~3 h. Rendering every other frame (`--render --step 2`, 8 samples)
  and filling the gaps with the previous frame (`fill_frames.py` in that video's folder)
  took 75 min for 409 frames; the 3D moves at 12 fps under a 24 fps 2D layer and still
  reads fine. Measure the first 10 frames and switch to `--step 2` if it's over ~9 s a frame.
  Don't run explainroo stills/checks while Blender renders: both fight for the 2 cores.
- **No-host camera:** a straight-on camera (camera x = target x) about 8 m back at
  z 4.0, looking at z 2.3, fills the frame below the headline. The visible width at the
  subjects is only ~4.4 m, so keep props within about x-2 .. x+2.2 of the zone centre
  (two bean figures at x-1.3 and x+1.7, speech bubbles max ~2 m wide, 3D words size ~1.0).
- `jolt()` in lib3d takes the camera's *current* location as its base, which is the
  last key you set, not the pose at that time; that video's build3d.py redefines it to
  `frame_set(t)` first and use the evaluated position.
- A flat cylinder scaled up as a "sound ring" turns into a solid disc; use a torus or
  thin outline if you want rings.

## Files

- `lib3d.py`: studio, lights, camera, materials, primitives (rounded boxes, capsules,
  3D text), props (car, traffic light, road, bean figure), the host and its animation
  helpers, render loop.
- `example/`: the slow-car test (build3d.py, scenes.js, script.md, video.json,
  make_clips.py) and stills.

## Lessons from the stitches video (25 Dec 2026)

- One big upright prop (a 4.2 x 3.4 m rounded "skin" slab) straight in front of a camera at
  about d 7, z 4.2, looking at z 2.6 fills the frame below the headline from frame 0 with no host.
  Raising the camera target (tz 2.4-2.6) pushes the props lower in the frame, away from the headline.
- `capsule()` grows along local -Z from its origin; rotated (0, 90°, 0) it runs toward -X, so put
  the origin at the right end of a horizontal stitch or bar.
- Keep 3D words at size ~0.75 (CATGUT at 0.95 was cut off at the sides of the 4.4 m view).
- `--step 2` at 8 samples ran ~11 s a frame on the light scenes and ~15 s on the end scenes;
  431 frames took 84 min. Starting the render ~15 min after the run starts leaves time for posting at 8:00.
- `primitive_torus_add` works in the bpy module for rings; `_finish` must be imported by name
  (`from lib3d import _finish`), because `import *` skips underscore names.

## Cinematic style v2 (26 Dec 2026, owner: "improve the animation, update its details and style")

The owner asked for a less basic look, like the 3D fact Shorts that do well (reference: The Fact
Flow's Jeddah Tower vs Burj Khalifa Short, a showdown question answered at the end). First video in
this look: "Regular or premium?" (`examples-2026-12-26-premium-fuel-cinematic/build3d.py`).

- **Real places, not a white studio:** Nishita sky at golden hour (sun elevation ~9°, background
  strength 0.25) + a warm sun lamp (3.2) + a cool sky-fill sun (0.6); a huge asphalt ground plane
  with a noise texture; set pieces built from rounded boxes (fuel station canopy, pumps with glowing
  buttons, road lane marks, a dark "engine room" box for close-ups).
- **Colour:** AgX view transform with the "AgX - Punchy" look. AgX washes out very bright emission
  (an orange fire ball at strength 8 rendered pale pink); keep emission at 2-4 and add a 2D colour
  flash on top for explosions.
- **Camera:** low angles (z 0.6-2 m) close to the subject (d 3.5-6 m), depth of field
  (f/2.2, focus_distance keyed per shot), a car passing right in front of the lens works well.
  Zones are 80 m apart so the next set doesn't show in the background.
- **Cars:** `sedan()` in that build (metallic clear-coat paint, tinted glass cabin, chrome rims,
  glowing head/tail lights, spinning wheels via `spin_wheels`). Side-on shots of two cars in
  parallel lanes hide the far car: angle the camera ~30° or stagger them.
- **Words:** keep 3D text to one or two key numbers (93, 87, $2.1B); everything else goes in the 2D
  layer (headline, stamps). Use `light: true` for the headline only on dark shots.
- **Speed:** ~11 s a frame at 540x960, 8 samples, `--step 2`: 506 frames in 84 min for a 42 s video.
  A still with scene build takes ~12 s, so a 7-still check costs under 2 min.
- **Hook:** a showdown question the viewer can answer only at the end ("Regular or premium? ... does
  it make your car any faster?"), with the two rivals on screen at frame 0 and a VS stamp at 0.22 s.

## Lessons from the leg-bounce video (27 Dec 2026, indoor cinematic)

- **Indoor set:** a room is just a wood floor (wave texture, coat 0.4) and one back wall with a glowing
  window panel, lit by a warm sun + cool fill; a sky-blue wall makes the "weird part" / result shots.
  Make the floor deep (34 m, centred at y -4) or a wide camera sees its front edge.
- **Seated legs at 2x size** (`leg()` / `seat_set()` in that build): thigh capsule along +X, shin from a
  knee empty, sneaker; a bounce is the hip empty rotating -7° about Y with the knee counter-rotated.
  Camera ~2.5-2.9 m away at z 0.9 looking at z 1.15-1.2 fills the frame below the headline.
- **Pushing things down in frame = raise the camera target (tz)**, not lower it. 3D words close to a
  close camera must sit at about z 1.5 or lower or they land in the headline zone.
- **X-ray look:** Principled Alpha 0.22 + a little emission, with `transparent_max_bounces` 6; glowing red
  capsules inside as arteries, flattened spheres as blood cells keyed along a path every 0.12 s.
- **Speed:** ~13 s a frame at 8 samples, `--step 2`: 450 frames in ~100 min. The cloud container
  restarted once mid-render and killed the nohup job; rerunning the same `--render --step 2` command
  resumed from the existing frames (check the last PNG ends in IEND first).
- Stamps stay on screen until the scene ends: give a later stamp in the same scene its own y.

## Lessons from the Mars orbiter video (28 Dec 2026, space set)

- **Starfield world:** a Voronoi texture (scale 60) on the world's Generated coordinates, `Distance < 0.09`
  mixed into a near-black navy, with the star colour at strength ~14. At scale 180 / 0.035 the stars were
  sub-pixel and vanished.
- **Metal in space renders black:** fully metallic gold foil has nothing to reflect against a dark sky. Use
  metallic ~0.45, roughness 0.35 and a tiny emission (0.12) so the probe still reads as gold.
- **Planets:** a noise texture into a 3-stop colour ramp plus a bump gives a good Mars; an Alpha 0.12 sphere
  ~4% larger makes the atmosphere glow. Altitude rings = thin emissive tori around the planet centre.
- **Speed:** dark space shots ~9 s a frame; a planet filling the frame with the transparent atmosphere
  shell ~16 s; sky-blue sets ~13 s. 510 frames (`--step 2`) took ~95 min.
- With the camera target at z ~2.6-3.4 (8 m back) the props sit below the headline; at z ~1.8 the 3D
  year/number landed inside the headline zone.

## Lessons from the train-wheels video (29 Dec 2026, fun-first, no 3D text)

- **Cute characters from primitives:** a loco from rounded boxes (deep blue `#1565C0` body, deep red `#B5121B` nose; AgX turns
  `#E0261C` salmon-pink) with googly eyes (white spheres + black pupil spheres on an empty whose location is keyed so the eyes dart
  around). A giant red steering wheel (torus + spokes) on a column in front of the cab is the opening gag; `squash()` (scale keys
  1.2/0.75 then settle) on its pop sells the bonk.
- **Cone wheels:** `primitive_cone_add` with radius1 = the fat (inside) radius, rotated `(0, 90° * side, 0)` so the fat end faces
  the track centre on both wheels (the opposite sign puts the fat end outside, which is wrong). Exaggerate for the reveal
  (0.78 / 0.30, width 0.5) and swap from a near-cylinder wheelset with a pop and a boing.
- **Loop track:** two thin tori for rails, a flattened torus for ballast, radial sleepers; things that go round it are children of a
  pivot empty at the loop centre (rotate the pivot; a child at +X facing -Y moves forward when the angle decreases).
- **Framing without a host:** for a small loco, camera ~3.5 m away at z 1.1-1.2 looking at z 2.1 fills the frame; for loop shots
  pull back to 9-15 m and 4.5-5.5 m high or the train crops.
- **Look pass (owner's 10-technique checklist, 29 Dec 2026):** see "LOOK PASS" at the end of that build3d.py. Grass tufts and trees are
  joined meshes made in code and instanced with `bpy.data.objects.new(name, src.data)` (shared mesh = instancing); signal posts
  with emissive lamps; wave-texture wood and noise-bump scratches; a mirror floor (roughness 0.04) for planar reflection;
  `render.use_motion_blur` (shutter 0.5); height fog = four big vertical alpha cards whose alpha fades with the Generated Y
  coordinate (needs `cycles.transparent_max_bounces` ≥ 8, or the stacked cards render black). Bloom and the grade are an
  ffmpeg filter in make_clips.py (do the bloom in RGB with `format=gbrp`: blending in YUV turned everything magenta).
  Cost: ~10 s a frame at 8 samples, about the same as before.

## Lessons from the potato-chips video (30 Dec 2026, story topic, object characters)

- **Story topics without people on screen:** the characters are objects with googly eyes: a top hat with a moustache and monocle
  (the fussy diner), a chef's hat (the chef), a potato. They react (shake "no", jump with hearts, faint) and nobody real is drawn.
- **Two camera keys must be at least ~2 frames apart.** `cam_key` at ttake-0.12 and ttake-0.1 landed on the same frame, so the
  later key overwrote the hold and the camera slid across three sets for 2 s. After all keys the build sets the camera's
  keyframes to LINEAR (Bezier handles overshoot right after a cut).
- **Key the first camera pose of a scene at the scene start**, not at the first word: when the first key sat ~0.4 s in, the
  camera slid across the cut. fix_cuts.py now also holds the first clean frame there.
- **AgX turns golden yellow to salmon:** chips at `#D9860A`-`#FFC21A` still rendered pinkish; go darker and more orange
  (`#B85E00`-`#F2A900`) and expect warm-pink anyway. An emissive oil disc set inside a pot rim doesn't read; put glowing things in view.
- **Headline backing:** a soft white gradient panel (`backing()` in scenes.js) behind the top strip and headline keeps it readable
  over sky and busy sets (the owner's note on the 29 Dec video). Stamps take `dur` so a stamp leaves before the next one.
- **Mirror lake:** a plane with roughness 0.03 / metallic 0.6 under a house on a shore reflects it cleanly (planar reflection);
  the camera 30 m back at z 2.5 frames the whole house below the headline.
- **Speed:** ~15 s a frame at 8 samples with motion blur (`--step 2`): 543 frames in 2 h 20 min for a 45 s video. Story videos at
  45 s are the limit for the 4:43 am start.

## Lessons from the Claude 3D Builds video (made 30 Dec for 31 Dec 2026, owner's blue references, characters)

- **Models from the owner's references:** `references/2026-12-31-claude-3d-builds/models.py` (guy at a desk, cat-eared robot, holographic
  house, chubby bird, one-eyed monster, 3D printer, bedroom room, desk, chair, laptop, lamp, plants). build3d.py loads it with `exec`
  (everything before its own test shots) so the models are shared, not copied.
- **Explainroo couldn't match one ElevenLabs take** (every scene "0% confirmed") although the audio was fine. Cutting the take into one
  file per scene at the ElevenLabs word times (`assets/narration/<scene>.mp3`, `"src": "assets/narration/"`) fixed it at once.
- **Don't leave a scene empty while the build is pending:** a glowing translucent "blueprint" of the house (Alpha 0.28 + emission),
  a chat bubble and a sketch card fill the 5 s before the floors drop in. Re-render just a scene with `--render --step 2 --from N --to M`
  after deleting its frames.
- **Readability (owner, 30 Dec):** dark panel rgba(12,22,52,0.78) behind the headline (h 310), white text, unspoken words at 0.55,
  top strip 38 px; bloom opacity 0.3, vignette PI/9, brightness +0.025.
- **Speed:** ~14.6 s a frame (24 samples in the lib, overridden to 8; 540x960, motion blur): 461 frames in 1 h 51 min for 38 s.

## Motion v2: lifelike movement (owner, 30 Dec 2026: "no life, no flow, everyone will say this is an AI video")

- Render EVERY frame at 24 fps (`--render`, no `--step 2`): ~13-15 s a frame, ~3.3 h for 38 s. Videos are made a day ahead now.
- `lib_anim.py`: `Cam.pose(t, loc, target, cut=True)` (eased moves; holds CONSTANT to the frame before a cut), `Cam.handheld()`
  (noise modifiers), `breathe`, `blink` (scale an eyes empty in z), `hover`, `hop` (stretch on take-off, squash on landing),
  `pop_in`, `fly_arc` (arc + spin + landing squash), `orbit`, `spin_forever` (the only linear keys).
- Put each character's model under a "flight" empty (`X_f`) and animate path on the empty, idle life on the model, so keys don't fight.
- `guy_rig()` in references/2026-12-31-claude-3d-builds/models.py: pivots root / torso / head / eyes / brows / mouth / sh_L / el_L / sh_R / el_R.
  Arms hang along -Z: side raise = shoulder Y rotation (left +, right -), forward = negative X, elbow bend = Y (left +, right -).
  Poses used: relaxed (sh -35 fwd, el -55), surprise (sh Y ±120, el ±35), hand on head (L sh (-15, 130), el (0, 113)),
  pointing (R sh (-20, -82), el -8), wave (R sh (-10, -150), el swinging -5 .. -45 every 0.28 s).
- fix_cuts.py v2 replaces only the cut frame with the next one (the old version froze ~4 frames at every cut, a visible hitch at 24 fps).
- Preview motion before the full render: every frame of the first 3 s at 270x480, 3 samples (~2.5 s a frame), tiled every 3rd frame.

## Lessons from the Eiffel Tower video (made 31 Dec 2026 for 1 Jan 2027, first "How was it built?" cinematic story)

- **Blender 5 keys inherit the previous key's interpolation.** After `Cam.pose(..., cut=True)` sets a CONSTANT hold key,
  every later camera key was CONSTANT too, so every shot after the first cut was a frozen camera (this probably hit the
  31 Dec Claude video as well). build3d.py now re-eases all camera location/rotation keys at the end (BEZIER, auto-clamped)
  except the hold frames `F(cut) - 1`, and gives the first key of each shot flat FREE handles so the move eases in.
  Check with a quick script that prints the camera position at a few frames inside a shot before rendering.
- **Lens / focus / f-stop keys must be stepped (CONSTANT).** With Bezier they drift toward the next shot's value during the
  whole shot (the catch shot went blurry as focus slid from 17 m to the watch's 0.6 m). Only touch fcurves whose
  data_path is `lens` / `dof.focus_distance` / `dof.aperture_fstop`: in Blender 5 the camera object and its data can share
  one action, so `fcurves(cam.data)` also returns the object's location curves.
- `visible(obj, 0, ...)` in lib3d hides the object for the whole video (both frame-1 keys are skipped). For things visible
  from frame 1 use `hide_keys(o, [(1, False), (F(t_off), True)])`.
- `joined()` must apply rotation/scale after `bpy.ops.object.join()` (and make shared meshes single-user first), or every
  instance of the joined mesh inherits the first part's scale (girders came out 11x too wide).
- Two coplanar surfaces (a 700 m ground box and a set's floor both with their top at z 0) rendered pure black.
- Low golden-hour sun: interior walls behind a set cast huge shadows; set `visible_shadow = False` on backdrop walls.
- Outdoor close-up sets look best against a "sky matte" card (emission gradient warm horizon to blue) instead of a flat wall.
- The tower is a procedural lattice (one shared beam mesh, ~1,700 instances) whose members show when their height is under
  a build-height curve H(t); a 1:22 copy of the same builder makes the tabletop model. ~9-11 s a frame at 540x960, 8 samples,
  motion blur, every frame: 1,387 frames in ~3.5 h.
- ElevenLabs: one take (442 credits for ~150 words). explainroo again couldn't match the single take; a Scribe transcript
  (361 credits) gave word times to cut it per scene. Next time cut at the pauses with `silencedetect` first and only pay for a
  transcript if that fails.

## Lessons from the split-Earth video (made 1 Jan 2027 for 2 Jan 2027, fun-first scale what-if, male voice Anthony)

- **ElevenLabs returns word times** in `creative_get_flow_run_status` (`media[0].words`), so the single take can be cut per scene
  for free (no Scribe). explainroo's Whisper gave every hook word the same bogus time (11.26 s); patching `build/voice/hook.json`
  with the ElevenLabs times (minus the trim, divided by `pace`) and re-running `voice` (no `--force`) fixed the timeline.
- **Big ground planes need Object texture coordinates**: `nmat(..., obj=True)` (noise on Object coords, scale in metres). On the
  default Generated coords a 500 m ground was one flat colour.
- **Zones must not share ground**: a 900 m ground at one zone overlapped the next zone's ground (coplanar = black). Outdoor zones
  are now 500 m apart with 400-500 m grounds; indoor sets are closed rooms (front wall `visible_camera = False`).
- **A top-down camera must be under the ceiling** (the first top-down still was the ceiling); hide lamps/props that hang over the subject.
- **Stamps and counters at y 560**, not 760: at 760 they covered the characters' faces in full-body shots.
- Orange-segment "lunes" (bmesh sphere slice + two half-disc cut faces with an emissive layered-core material, each lune's
  textures anchored to its own pivot) make a globe that can be sliced and fanned out.
- Cow from primitives with a noise-mask hide (`patches()`), idle chewing / tail swish / ear flicks; a joined copy instanced ~260x is the herd.
- **Speed:** ~21 s a frame for the indoor hook room, ~14-16 s outdoors, ~22 s in the vault sets (540x960, 8 samples, motion blur,
  every frame): 937 frames in ~4 h 10 min. Use `setsid nohup ... & disown` so a shell timeout doesn't kill the render.
