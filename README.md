# game-polish-audit

A [Claude Code](https://claude.com/claude-code) skill that audits a video game in a **mid-to-late development stage** and returns a short, prioritized report with verified findings to make it feel better: game feel, key moments, pacing, clarity, identity and accessibility.

It is meant for the stage where the game already works and you are asking *"what is missing to make it feel special?"*, not for fixing bugs or balancing numbers.

## What it does

When you ask Claude to review your game's polish, feel or "juice", the skill:

1. Reads your docs, plans and earlier audits, and notes the decisions and limits they set.
2. Maps the game (screens, levels, modes, characters) with the help of a small scanning script and plans what to cover.
3. **Looks at the game**: captures, recordings and contact sheets, off-screen and without touching your saves. If it cannot run the game, it says so.
4. Audits nine lenses: verb feel, feedback layering, key moments, pacing and difficulty, clarity, identity and cohesion, world reactivity, restraint and accessibility, release hygiene.
5. Tries to prove its own findings wrong, and drops the ones that do not hold.
6. Writes a report to `docs/polish-audit/`: up to five main findings developed in full, the rest in a table, and a coverage map of what was and was not checked.

It has four modes, chosen from what you ask:

| Mode | When |
|---|---|
| General | first audit, or the game changed a lot |
| Follow-up | an earlier audit exists: what is done, what is still open, what nobody has looked at |
| Question | one design question ("how do we make fights more chaotic?"): options compared and a recommendation |
| Plan review | a design or implementation plan, checked against the code before you build it |

Two files in the audit folder carry over between runs: `REGISTRO.md`, a register of every finding and your decision on it, and `COMO-MIRAR.md`, the commands that worked to run and capture your game.

### What makes it different from a generic checklist

- **Everything is anchored to your project:** each finding cites a file and line, a scene, an asset or a doc passage.
- **It is honest about uncertainty:** every finding is tagged by its strongest evidence: `[WATCHED]`, `[MEASURED]`, `[READ]`, `[INFERRED]` or `[PLAYTEST]`. When only a person playing can tell, it gives you the exact test to run instead of pretending to know.
- **It values restraint:** over-juicing, flash and shake overload, and missing accessibility options are findings too, and "what not to do" is part of the report.
- **It respects scope:** cheap, high-impact changes first, with the cheaper 80% version of expensive ideas.
- **It does not edit your game.** It writes only in the audit folder: the report, the register and the "how to look" file. To capture the game off-screen it may add a temporary config file and remove it seconds later (Godot).

## Install

Copy the `game-polish-audit` folder (the one that contains `SKILL.md`) into a skills directory:

```bash
# Available in all your projects
cp -r game-polish-audit ~/.claude/skills/

# Or only in one project
cp -r game-polish-audit /path/to/your/game/.claude/skills/
```

On Windows PowerShell:

```powershell
Copy-Item -Recurse game-polish-audit "$env:USERPROFILE\.claude\skills\"
```

Restart Claude Code (or start a new session) so it picks the skill up.

## Use

Open Claude Code in your game's project folder and ask something like:

- "Run a polish audit on my game."
- "What can I improve in the game feel before I release the demo?"
- "Review my game for juice, key moments and accessibility."
- "Should this game have a story mode?"
- "Review this design plan before I build it."

or invoke it directly with `/game-polish-audit`.

Tips for better results:

- Have a design document or README that says what the game is meant to feel like. If not, the skill will ask you for one sentence.
- Mention what ships next (demo, trailer, Steam page). It changes the priorities.
- Say whether Claude may launch the game, and any limits (no window in front, a separate profile).
- Share recordings, screenshots or your own notes about what feels off. They raise the confidence of the findings.
- Treat the report's numbers (hitstop durations, shake magnitudes, coyote times) as **starting points to tune**, not rules.

The report is written in the language you talk to Claude in, unless you ask for another. The bundled templates are in Spanish and get translated.

## What is inside

```
game-polish-audit/
├── SKILL.md                     workflow, modes and principles
├── references/
│   ├── lenses.md                detailed checklists for the nine audit lenses
│   ├── techniques.md            game feel techniques, starting values, frameworks and sources
│   ├── looking.md               how to capture and look at the game without getting in the way
│   ├── formats.md               templates for the four modes and the register (Spanish)
│   └── engine-notes.md          where to look and which primitives to expect, per engine
└── scripts/
    ├── scan_feedback.py         engine-agnostic scan of feedback coverage (read-only)
    └── look.py                  contact sheets, colour-blind views, video frames, loudness
```

`scan_feedback.py` is a heuristic aid: it lists the project's own feedback functions, event functions from which no feedback call can be reached, accessibility and settings mentions, and placeholder-looking names. With `--since <commit or date>` it also shows what changed. You can run it on its own:

```bash
python -I game-polish-audit/scripts/scan_feedback.py /path/to/your/game
```

Requires Python 3.8 or newer and no extra packages.

`look.py` prepares images and audio for review. It needs Pillow (and NumPy for `cvd`); `frames` and `loudness` need ffmpeg:

```bash
python game-polish-audit/scripts/look.py sheet OUT.jpg A.png B.png     # labelled contact sheet
python game-polish-audit/scripts/look.py cvd OUT_DIR A.png             # three kinds of colour blindness
python game-polish-audit/scripts/look.py frames VIDEO OUT_DIR          # stills of a recording
python game-polish-audit/scripts/look.py loudness assets/audio         # LUFS and peak per file
```

## Engines

Written to work with any engine. Engine-specific notes exist for Godot, Unity, Unreal, GameMaker, web frameworks and LÖVE/custom engines. It has been used on a Godot 4 project; the other engines' notes are based on general knowledge and have had less testing, so improvements and corrections are welcome.

Blueprint-heavy Unreal projects are the hardest case, since visual graphs are not greppable text. The skill marks those findings as inferred and asks for screenshots or exports.

## Limitations

- It cannot feel the game. It reads code, looks at captures and anything you share, and tells you which things need a playtest. Bots do not judge fun or difficulty.
- Numbers and references in `techniques.md` come from well-known talks, books and guidelines but were written from general knowledge and not re-verified line by line. Check specific figures before quoting them.
- The quality of the audit depends on the documentation and evidence available. On a project with no docs and no assets in the repository, expect more `[INFERRED]` and `[PLAYTEST]` findings.

## Sources of inspiration

- Steve Swink, *Game Feel*.
- Jan Willem Nijman, "The Art of Screenshake" (Vlambeer).
- Martin Jonasson and Petri Purho, "Juice it or Lose it".
- Jesse Schell, *The Art of Game Design: A Book of Lenses*.
- Ollie Johnston and Frank Thomas, *The Illusion of Life* (the 12 principles of animation).
- Game Accessibility Guidelines (gameaccessibilityguidelines.com).
- The article that started it: [Game Feel: The Secret Ingredient](https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient) on Game Developer.

## Contributing

Issues and pull requests are welcome, especially:

- Corrections and additions to the engine notes.
- New lenses or sharper probes for genres where the current ones are weak (puzzle, narrative, strategy, racing).
- Verified sources and figures for `techniques.md`.

## License

[MIT](LICENSE)
