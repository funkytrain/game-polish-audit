#!/usr/bin/env python3
"""Engine-agnostic sweep of a game project. It prints LEADS to read, never verdicts.

Usage:  python -I scan_feedback.py <project_root> [--since <commit or YYYY-MM-DD>]

Sections:
  1. engine and assets
  2. feedback functions the project defines for itself (its own Sfx/Fx/shake wrappers)
  3. event-like functions from which no feedback call can be reached
  4. accessibility and settings mentions, with the matching lines
  5. with --since: what changed, by folder and by file, to build the coverage map

Comments are ignored and tool/test/editor folders are left out of 2-4. No hit does not
mean the feature is missing: it may live in scenes, resources, shaders or under another
name. It never modifies files.
"""
import argparse
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

CODE_EXT = {".gd", ".cs", ".cpp", ".h", ".gml", ".js", ".ts", ".lua", ".py", ".hx", ".java", ".kt"}
HASH_COMMENT = {".gd", ".py"}
SKIP_DIRS = {".git", ".godot", ".import", "node_modules", "Library", "Temp", "Binaries", "Intermediate",
             "Saved", "obj", "bin", "build", "dist", "__pycache__", ".venv", ".claude", ".agents",
             ".cursor", ".vscode", "worktrees", "addons", "Plugins", "vendor", "third_party"}
TOOL_DIRS = {"tools", "tool", "tests", "test", "editor", "ci", "art", "docs", "web", "website", "marketing"}
IMG = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".tga", ".psd", ".aseprite"}
AUD = {".wav", ".ogg", ".mp3", ".flac"}
MODEL = {".glb", ".gltf", ".fbx", ".obj", ".blend"}
PLACEHOLDER = re.compile(r"(?:^|[_\-. ])(placeholder|temp|tmp|wip|todo|untitled)(?:[_\-. ]|$)", re.I)

# Calls that produce feedback on their own, in the engines this skill covers.
PRIMITIVE = re.compile(
    r"create_tween|\btween_property\b|DOTween|\.DO[A-Z]\w+\(|LeanTween|gsap\.|\.animate\(|\.play\(|\bPlayOneShot\b"
    r"|audio_play|playSound|\.emitting\s*=\s*true|\.restart\(|\.Emit\(|Particles[23]D\.new|ParticleSystem"
    r"|SpawnSystem|part_particles|start_joy_vibration|SetMotorSpeeds|ForceFeedback|GenerateImpulse"
    r"|StartCameraShake|\btrauma\s*[+=]|camera\.shake|Engine\.time_scale\s*=|Time\.timeScale\s*=|TimeDilation")
EVENT_NAME = re.compile(
    r"(?:^|_)(hit|hurt|die|died|death|dead|kill|killed|win|won|lose|lost|fail|failed|score|scored|goal|land|landed"
    r"|jump|dash|attack|pickup|picked|collect|collected|unlock|unlocked|levelup|reward|knock|knocked|break|broke"
    r"|broken|explode|steal|stolen|spawn|finish|finished|complete|completed|checkpoint|respawn|throw|thrown|catch"
    r"|caught|grab|drop|dropped|open|opened|buy|bought|combo|resolve|resolved)(?:_|$)")
# Names too common (or called by the engine) to follow by name alone.
GENERIC = {"play", "stop", "start", "update", "setup", "init", "show", "hide", "add", "remove", "set", "get",
           "clear", "reset", "apply", "load", "save", "draw", "process", "ready", "open", "close", "tick",
           "enter", "exit", "run", "new", "free", "pop", "push", "emit", "count", "_ready", "_process",
           "_physics_process", "_draw", "_input", "_init", "_unhandled_input", "constructor", "if", "for",
           "while", "switch", "return", "function", "catch", "match"}
ACCESS = {
    "remapping": r"rebind|key_?bind|remap_(?:key|action|input|button)|PerformInteractiveRebinding|action_erase_events",
    "separate volumes": r"set_bus_volume|AudioMixer|(?:master|music|sfx|effects)_?volume",
    "less shake or motion": r"reduced?_?motion|shake_(?:amount|intensity|scale|enabled)|prefers-reduced-motion",
    "fewer flashes": r"reduced?_?flash|flash_(?:reduc|intensity|amount)",
    "colour-blind aid": r"colou?r_?blind|daltoni|deutera|protan|tritan",
    "subtitles": r"subtitle|closed_?caption",
    "text size": r"(?:text|font|ui)_(?:size|scale)_?(?:option|setting|mult)|content_scale_factor",
    "hold instead of repeat": r"hold_to|hold_instead|auto_?mash|toggle_(?:run|aim|crouch)",
}


def strip_comments(txt, ext):
    """Blank out comments, keeping strings and line numbers."""
    if ext in HASH_COMMENT:
        mark, pat = "#", r'"""[\s\S]*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|#[^\n]*'
    elif ext == ".lua":
        mark, pat = "--", r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|--\[\[[\s\S]*?\]\]|--[^\n]*'
    else:
        mark, pat = "/", r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|/\*[\s\S]*?\*/|//[^\n]*'
    return re.sub(pat, lambda m: "\n" * m.group().count("\n") if m.group().startswith(mark) else m.group(), txt)


def functions(txt, ext):
    """Yield (name, line, body). Approximate on purpose: good enough for leads."""
    if ext in HASH_COMMENT:
        lines = txt.split("\n")
        head = re.compile(r"^(\s*)(?:static\s+)?(?:func|def)\s+(\w+)\s*\(")
        for i, line in enumerate(lines):
            m = head.match(line)
            if not m:
                continue
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j].startswith(")")
                                      or len(lines[j]) - len(lines[j].lstrip()) > len(m.group(1))):
                j += 1
            yield m.group(2), i + 1, "\n".join(lines[i:j]).rstrip()
    elif ext == ".lua":
        for m in re.finditer(r"function\s+(?:[\w.]+[.:])?(\w+)\s*\([^)]*\)([\s\S]*?)\nend", txt):
            yield m.group(1), txt.count("\n", 0, m.start()) + 1, m.group(2)
    else:
        for m in re.finditer(r"\b(\w+)\s*(?:=\s*)?(?:async\s*)?\([^()\n]*\)\s*(?:const|override|=>|:\s*[\w<>\[\]]+)?\s*\{", txt):
            if m.group(1) in GENERIC:
                continue
            depth, k = 1, m.end()
            while k < len(txt) and depth:
                depth += (txt[k] == "{") - (txt[k] == "}")
                k += 1
            yield m.group(1), txt.count("\n", 0, m.start()) + 1, txt[m.end():k]


def detect_engine(root):
    names = set(os.listdir(root))
    if "project.godot" in names:
        with open(os.path.join(root, "project.godot"), encoding="utf-8", errors="ignore") as fh:
            m = re.search(r"config/features=PackedStringArray\(([^)]*)\)", fh.read())
        return "Godot " + (m.group(1).replace('"', "") if m else "(version not stated)")
    if "ProjectSettings" in names and "Assets" in names:
        return "Unity"
    if any(n.endswith(".uproject") for n in names):
        return "Unreal"
    if any(n.endswith(".yyp") for n in names):
        return "GameMaker"
    if "conf.lua" in names or "main.lua" in names:
        return "LOVE/Lua"
    return "Web/Node" if "package.json" in names else "unknown"


def singletons(root, files):
    """Name used in calls -> file: Godot autoloads and class_name, or the file name elsewhere."""
    out = {}
    cfg = os.path.join(root, "project.godot")
    if os.path.exists(cfg):
        with open(cfg, encoding="utf-8", errors="ignore") as fh:
            out.update(re.findall(r'^(\w+)="\*?res://([^"]+)"', fh.read(), re.M))
    for rel, d in files.items():
        m = re.search(r"^class_name\s+(\w+)", d["txt"], re.M)
        if m:
            out[m.group(1)] = rel
        elif not rel.endswith(".gd"):
            out.setdefault(os.path.splitext(os.path.basename(rel))[0], rel)
    return out


def changes(root, since):
    def git(*a):
        r = subprocess.run(["git", "-c", "core.quotepath=off", "-C", root, *a],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        return r.stdout if r.returncode == 0 else None
    base = since
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", since):
        base = (git("rev-list", "-1", "--before=" + since + "T23:59:59", "HEAD") or "").strip()
    out = git("diff", "--numstat", "--no-renames", base, "--") if base else None
    if out is None:
        print(f"Changes since {since}: not available (no git history or unknown commit)")
        return
    folders, files = defaultdict(lambda: [0, 0]), []
    for line in out.splitlines():
        add, dele, path = line.split("\t", 2)
        n = 0 if add == "-" else int(add) + int(dele)
        folder = "/".join(path.split("/")[:-1][:3]) or "."
        folders[folder][0] += 1
        folders[folder][1] += n
        if os.path.splitext(path)[1].lower() in CODE_EXT:
            files.append((n, path))
    print(f"Changed since {since} (base {base[:9]}), folders by lines changed:")
    for f, (n, lines) in sorted(folders.items(), key=lambda x: -x[1][1])[:25]:
        print(f"  {f}: {n} files, {lines} lines")
    print("Code files that changed most:")
    for n, p in sorted(files, reverse=True)[:30]:
        print(f"  {p}: {n}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--since", help="commit or date of the last audit")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        ap.error(f"not a directory: {root}")

    exts, placeholders, files, left_out = Counter(), [], {}, 0
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in names:
            p, ext = os.path.join(d, f), os.path.splitext(f)[1].lower()
            exts[ext] += 1
            rel = os.path.relpath(p, root).replace("\\", "/")
            if ext in IMG | AUD | MODEL and PLACEHOLDER.search(os.path.splitext(f)[0]):
                placeholders.append(rel)
            if ext not in CODE_EXT:
                continue
            if any(x.lower() in TOOL_DIRS for x in rel.split("/")[:-1]):
                left_out += 1
                continue
            with open(p, encoding="utf-8", errors="ignore") as fh:
                files[rel] = {"txt": strip_comments(fh.read(), ext), "ext": ext}

    print(f"Project: {root}\nEngine: {detect_engine(root)}")
    print(f"Assets: images {sum(exts[e] for e in IMG)}, audio {sum(exts[e] for e in AUD)}, 3D {sum(exts[e] for e in MODEL)}")
    print(f"Game code files read: {len(files)} (tool, test and docs files left out: {left_out})")
    if placeholders:
        print("Placeholder-like asset names:", ", ".join(placeholders[:15]))

    funcs, by_name = [], defaultdict(list)
    for rel, d in files.items():
        for name, line, body in functions(d["txt"], d["ext"]):
            funcs.append({"file": rel, "name": name, "line": line, "body": body,
                          "fb": bool(PRIMITIVE.search(body)), "depth": 0})
            by_name[name].append(funcs[-1])
    single = singletons(root, files)
    index = {(f["file"], f["name"]): f for f in funcs}
    call = re.compile(r"(?:\b(\w+)\s*\.\s*)?\b(\w+)\s*\(")
    for f in funcs:
        f["calls"] = set()
        for owner, name in call.findall(f["body"]):
            if owner in single and (single[owner], name) in index:
                f["calls"].add((single[owner], name))
            elif (f["file"], name) in index and owner in ("", "self", "this"):
                f["calls"].add((f["file"], name))
            elif name not in GENERIC and 1 <= len(by_name[name]) <= 2:
                f["calls"].update((g["file"], name) for g in by_name[name])
        f["calls"].discard((f["file"], f["name"]))
    for depth in range(1, 4):  # feedback reached through up to three calls
        for f in [g for g in funcs if not g["fb"] and any(index[c]["fb"] for c in g["calls"])]:
            f["next"] = depth
        for f in funcs:
            if f.pop("next", None):
                f["fb"], f["depth"] = True, depth

    uses = Counter(c for f in funcs for c in f["calls"] if index[c]["fb"] and index[c]["depth"] <= 1)
    print("\nFeedback functions of this project (called from most places):")
    for (rel, name), n in uses.most_common(20):
        print(f"  {name}  {rel}:{index[(rel, name)]['line']}  called from {n} functions")

    silent = [f for f in funcs if not f["fb"] and f["body"].count("\n") >= 4
              and EVENT_NAME.search(re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", f["name"]).lower())
              and not re.match(r"_?(is|has|can|get|allows|should|bot)_", f["name"])]
    print(f"\nEvent-like functions with no feedback call found ({len(silent)}). The caller, a scene or a signal may add it:")
    for f in sorted(silent, key=lambda f: -f["body"].count("\n"))[:25]:
        print(f"  {f['file']}:{f['line']}  {f['name']}")

    print("\nAccessibility and settings mentions (0 = not found under these names, search by hand):")
    for label, pat in ACCESS.items():
        hits = [(rel, d["txt"].count("\n", 0, m.start()) + 1, m.group())
                for rel, d in files.items() for m in re.finditer(pat, d["txt"], re.I)]
        print(f"  {label}: {len(hits)}")
        seen = set()
        for rel, line, word in hits:
            if rel not in seen and len(seen) < 3:
                seen.add(rel)
                print(f"      {rel}:{line}  {word}")
    if args.since:
        print()
        changes(root, args.since)
    return 0


if __name__ == "__main__":
    sys.exit(main())
