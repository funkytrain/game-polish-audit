#!/usr/bin/env python3
"""Quick, engine-agnostic sweep of a game project for feedback coverage.

Usage:  python -I scan_feedback.py <project_root>

Prints (1) detected engine, (2) asset counts, (3) per-script counts of input
handling vs feedback calls, flagging scripts that read input or change state
but trigger little or no feedback, (4) accessibility/settings signals.

This is a heuristic aid for locating leads. It does not judge quality: always
read the flagged code before reporting a finding. It never modifies files.
"""
import os
import re
import sys
from collections import Counter

CODE_EXT = {".gd", ".cs", ".cpp", ".h", ".gml", ".js", ".ts", ".lua", ".py", ".hx", ".java", ".kt"}
SKIP_DIRS = {".git", ".godot", ".import", "node_modules", "Library", "Temp", "Binaries",
             "Intermediate", "Saved", "obj", "bin", "build", "dist", "__pycache__", ".venv",
             ".claude", ".agents", ".cursor", ".vscode", "worktrees", "addons"}

PATTERNS = {
    "input": r"(is_action_(just_)?(pressed|released)|Input\.get_|GetKey|GetButton|GetAxis|keyboard_check|onKeyDown|keydown|love\.keypressed|InputAction)",
    "tween_anim": r"(create_tween|\btween\b|DOTween|LeanTween|\.animate\(|AnimationPlayer|Animator|\blerp\w*\(|gsap|image_[xy]scale)",
    "particles": r"(Particles|ParticleSystem|particle|Niagara|emitter|part_system)",
    "audio": r"(AudioStreamPlayer|AudioSource|audio_play|PlayOneShot|\.play\(|AudioStreamRandomizer|Howl|playSound|play_sound)",
    "camera_fx": r"(shake|Cinemachine|CameraShake|camera\.zoom|zoom_punch|trauma)",
    "time_fx": r"(time_scale|timeScale|TimeDilation|hitstop|hit_stop|slowmo|slow_mo)",
    "haptics": r"(rumble|vibrat|Haptic|ForceFeedback|start_joy_vibration)",
    "state_change": r"(\bstate\s*=|change_state|set_state|SetState|enter_state|\.state\s*=)",
}
ACCESS = {
    "remapping": r"(InputMap|remap|rebind|keybind)",
    "volume_buses": r"(set_bus_volume|AudioMixer|SetFloat\(|bus_volume|master_volume|music_volume|sfx_volume)",
    "reduce_motion": r"(reduce_motion|reduced_motion|screen_shake_(enabled|intensity)|shake_intensity|prefers-reduced-motion|flash_reduc)",
    "colorblind": r"(colorblind|colour_blind|color_blind|daltonis|cvd)",
    "subtitles": r"(subtitle|caption)",
    "settings_save": r"(ConfigFile|PlayerPrefs|save_settings|load_settings|localStorage)",
}
PLACEHOLDER_HINT = re.compile(r"(placeholder|temp|test|todo|new_|untitled|default)", re.I)

IMG = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".tga", ".psd", ".aseprite"}
AUD = {".wav", ".ogg", ".mp3", ".flac"}
MODEL = {".glb", ".gltf", ".fbx", ".obj", ".blend"}


def detect_engine(root):
    names = set(os.listdir(root))
    if "project.godot" in names:
        return "Godot"
    if "ProjectSettings" in names and "Assets" in names:
        return "Unity"
    if any(n.endswith(".uproject") for n in names):
        return "Unreal"
    if any(n.endswith(".yyp") for n in names):
        return "GameMaker"
    if "conf.lua" in names or "main.lua" in names:
        return "LOVE/Lua"
    if "package.json" in names:
        return "Web/Node"
    return "unknown"


def walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in files:
            yield os.path.join(d, f)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    root = os.path.abspath(sys.argv[1])
    if not os.path.isdir(root):
        print(f"Not a directory: {root}")
        return 1

    print(f"Project: {root}")
    print(f"Engine guess: {detect_engine(root)}\n")

    ext_counts = Counter()
    placeholders = []
    code_files = []
    for p in walk(root):
        ext = os.path.splitext(p)[1].lower()
        ext_counts[ext] += 1
        if ext in IMG | AUD | MODEL and PLACEHOLDER_HINT.search(os.path.basename(p)):
            placeholders.append(os.path.relpath(p, root))
        if ext in CODE_EXT:
            code_files.append(p)

    print("Assets:")
    print(f"  images: {sum(ext_counts[e] for e in IMG)}  audio: {sum(ext_counts[e] for e in AUD)}  3D: {sum(ext_counts[e] for e in MODEL)}")
    if placeholders:
        print(f"  files with placeholder-like names ({len(placeholders)}), first 15:")
        for x in placeholders[:15]:
            print(f"    {x}")
    print()

    rows = []
    totals = Counter()
    access_hits = Counter()
    for p in code_files:
        try:
            with open(p, "r", encoding="utf-8", errors="ignore") as fh:
                txt = fh.read()
        except OSError:
            continue
        c = {k: len(re.findall(v, txt)) for k, v in PATTERNS.items()}
        totals.update(c)
        for k, v in ACCESS.items():
            if re.search(v, txt):
                access_hits[k] += 1
        lines = txt.count("\n") + 1
        rows.append((os.path.relpath(p, root), lines, c))

    print("Totals across code:")
    print("  " + "  ".join(f"{k}={v}" for k, v in totals.items()))
    print()

    flagged = []
    for rel, lines, c in rows:
        feedback = sum(c[k] for k in ("tween_anim", "particles", "audio", "camera_fx", "time_fx", "haptics"))
        drivers = c["input"] + c["state_change"]
        if drivers >= 3 and feedback <= max(1, drivers // 6):
            flagged.append((drivers, feedback, lines, rel))
    flagged.sort(reverse=True)

    print("Scripts with many input/state changes but little feedback (read these first):")
    if not flagged:
        print("  none flagged")
    for drivers, feedback, lines, rel in flagged[:20]:
        print(f"  {rel}  ({lines} lines)  input+state={drivers}  feedback={feedback}")
    print()

    print("Feature signals (number of code files mentioning each; 0 = likely missing):")
    for k in ACCESS:
        print(f"  {k}: {access_hits[k]}")
    print()
    missing = [k for k in ("camera_fx", "time_fx", "haptics") if totals[k] == 0]
    if missing:
        print("No usage found for: " + ", ".join(missing) + " (confirm by reading; may be intentional or implemented in scenes/blueprints)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
