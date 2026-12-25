# Engine notes

Where to look and which primitives implement each technique. Always verify the project's actual engine version before naming an API; names change between major versions.

## Detect engine
| Signal | Engine |
|---|---|
| `project.godot` | Godot (check `config/features` for 3.x vs 4.x) |
| `ProjectSettings/ProjectVersion.txt`, `Assets/` | Unity |
| `*.uproject`, `Content/` | Unreal |
| `*.yyp` | GameMaker |
| `package.json` with phaser/pixi/three/babylon | Web |
| `love` main.lua / `conf.lua` | LÖVE |
| none of the above | custom; read the main loop first |

## Godot (4.x unless noted)
- **Scripts/scenes:** `*.gd`, `*.tscn`, `*.tres`; autoloads in `project.godot [autoload]` (look for audio/UI/transition singletons).
- **Player verbs:** `_physics_process`, `Input.is_action_*`, state machines, `CharacterBody2D/3D`. Buffering/coyote: look for timers or counters near `is_on_floor()`.
- **Feedback primitives:** `create_tween()` (squash, pops, UI), `AnimationPlayer`, `GPUParticles2D/3D` and `CPUParticles`, `AudioStreamPlayer(2D/3D)` with `AudioStreamRandomizer` for variation, `Engine.time_scale` for hitstop/slow-mo (use a timer with `ignore_time_scale`), `Camera2D` offset/position smoothing, `Shader`/`ShaderMaterial` for flash, `CanvasLayer` for UI/transitions.
- **Audio buses:** `default_bus_layout.tres`; check Master/Music/SFX/UI buses, compressor/limiter, and whether settings change bus volume.
- **Settings:** `InputMap` in `project.godot`; look for a settings save (`ConfigFile`) and application at boot.
- **Common flaws:** `Engine.time_scale` used for hitstop without restoring on scene change; tweens not killed on free; many `AudioStreamPlayer.play()` without randomization; particles with `one_shot` not restarted; UI only reacts to mouse, not focus.
- **Import hints:** `.import` files and `assets/` structure show which audio/images are real vs placeholder; check file sizes and naming (e.g. `placeholder`, `test`, `new_`).
- **Running it:** follow `looking.md` first. `godot --headless --path . --import` prepares a fresh copy; `--headless` runs checks without a window but **cannot capture images**. For captures use a real window that stays out of the way: a temporary `override.cfg` in the project root with `[display]`, `window/size/initial_position_type=0`, `window/size/initial_position=Vector2i(-30000, 0)`, `window/size/no_focus=true`, plus `--audio-driver Dummy`. Remove it about two seconds after launch, or the user's own game would open off-screen too; if an `override.cfg` already exists, it belongs to someone else: do not overwrite it. Do not minimise the window.
- **Record a run:** `godot --path . --audio-driver Dummy --resolution 1280x720 --write-movie OUT.avi --fixed-fps 15 -- <game options>`. It includes the sound and does not depend on real time. The game must end by itself, or the file may stay incomplete.
- **User data:** saves live in `user://` (`%APPDATA%/Godot/app_userdata/<project name>/` on Windows). Use the project's own option for another profile if there is one. In a separate copy of the project, `config/use_custom_user_dir=true` with another `config/custom_user_dir_name` isolates everything.
- **Capture from inside:** `get_viewport().get_texture().get_image().save_png(path)`; the destination folder must exist.

## Unity
- **Where:** `Assets/**/*.cs`, prefabs, `Animator` controllers, `ScriptableObject` configs.
- **Primitives:** DOTween/LeanTween if present, `Animator`/`Animation`, `ParticleSystem`/VFX Graph, `AudioSource` + `AudioMixer` (groups, snapshots, ducking), Cinemachine (impulse source for shake, confiner, damping), `Time.timeScale` (use unscaled time for UI), Input System actions, Feel (MoreMountains) if installed.
- **Flaws:** `Update` vs `FixedUpdate` input mixing; `Instantiate` per effect without pooling (stutter); no mixer groups; animation events missing.

## Unreal
- **Where:** `Content/` Blueprints and C++ in `Source/`.
- **Primitives:** Niagara, Camera Shake classes/Camera Anim, `Global Time Dilation` / custom time dilation, MetaSounds / Sound Cues with randomization, Enhanced Input (buffering), Force Feedback, Sequencer for staged moments.
- Blueprints are not greppable as text: ask the user for screenshots/exports or inspect via naming conventions; mark such findings `[INFERRED]` unless you saw them on screen.

## GameMaker
- **Where:** `objects/*/*.gml` events, `rooms`, `sounds`, `sprites`.
- **Primitives:** `layer_*`, `part_system`, `audio_play_sound` with gain/pitch variance, `view_*` camera functions, `image_xscale/yscale` for squash, `lerp`, animation curves, `draw_*` for UI.

## Web (Phaser/Pixi/three/custom)
- **Primitives:** tween libs (GSAP, Phaser tweens), particle emitters, Web Audio API (gain nodes, buses, `AudioContext` resume after user gesture), `requestAnimationFrame` with fixed timestep, camera shake in Phaser (`camera.shake`), `prefers-reduced-motion` media query.
- **Flaws:** audio not unlocked until gesture, variable timestep physics, no sprite atlas, layout breaking on aspect ratios.

## LÖVE / custom
Read the main loop and entity update code, find where input is consumed, where state changes, and add up effect hooks by grepping for the engine's draw/audio calls.

## Language-agnostic grep probes
Use these (adapt to the language) to locate feedback sites. Treat each hit as a lead to read, not a conclusion.
- Input: `Input.`, `is_action`, `GetKey`, `GetButton`, `keyboard_check`, `onKeyDown`
- Tweening/animation: `tween`, `DOTween`, `lerp`, `Animator`, `AnimationPlayer`, `anim`
- Particles: `particle`, `Particles`, `ParticleSystem`, `Niagara`, `emitter`
- Audio: `AudioStreamPlayer`, `AudioSource`, `audio_play`, `.play(`, `Sound`, `bus`
- Time: `time_scale`, `timeScale`, `TimeDilation`, `hitstop`, `slowmo`
- Camera: `shake`, `Camera`, `Cinemachine`, `zoom`, `offset`
- Haptics: `rumble`, `vibrate`, `Haptic`, `ForceFeedback`
- Accessibility: `colorblind`, `reduce`, `subtitle`, `remap`, `settings`
