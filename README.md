# game-polish-audit

A [Claude Code](https://claude.com/claude-code) skill that audits a video game in a **mid-to-late development stage** and returns a reasoned, prioritized, step-by-step guide to make it feel better: game feel, key moments, pacing, clarity, identity and accessibility.

It is meant for the stage where the game already works and you are asking *"what is missing to make it feel special?"*, not for fixing bugs or balancing numbers.

## What it does

When you ask Claude to review your game's polish, feel or "juice", the skill:

1. Detects the engine and reads your docs (design docs, README, TODO, store drafts).
2. Takes an inventory of player verbs, feedback systems (tweens, particles, audio, camera, time effects, haptics), screens and assets, with the help of a small scanning script.
3. States the game's fantasy, pillars and core loop (and asks you to correct them if it inferred them).
4. Audits nine lenses: verb feel, feedback layering, key moments, pacing and difficulty, clarity, identity and cohesion, world reactivity, restraint and accessibility, release hygiene.
5. Triages findings by impact, effort and confidence into four tiers (do first, worth it, polish pass, parked).
6. Writes a report to `docs/polish-audit/YYYY-MM-DD-audit.md` and summarizes the top findings in chat.

Later runs read the previous report and add a **progress** section, so you can use it repeatedly as the game evolves.

### What makes it different from a generic checklist

- **Everything is anchored to your project:** each finding cites a file and line, a scene, an asset or a doc passage.
- **It is honest about uncertainty:** every finding is tagged `[SEEN]`, `[INFERRED]` or `[PLAYTEST]`. Static analysis cannot feel a game, so the skill gives you the exact playtest to run instead of pretending to know.
- **It values restraint:** over-juicing, flash and shake overload, and missing accessibility options are findings too, and "what not to do" is part of the report.
- **It respects scope:** cheap, high-impact changes first, with the cheaper 80% version of expensive ideas.
- **It never edits your project.** The only file it writes is the report.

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

or invoke it directly with `/game-polish-audit`.

Tips for better results:

- Have a design document or README that says what the game is meant to feel like. If not, the skill will ask you for one sentence.
- Mention what ships next (demo, trailer, Steam page). It changes the priorities.
- Share recordings, screenshots or your own notes about what feels off. They raise the confidence of the findings.
- Treat the report's numbers (hitstop durations, shake magnitudes, coyote times) as **starting points to tune**, not rules.

The report language is English regardless of the language you talk to Claude in. To change that, edit the first paragraph of `SKILL.md`.

## What is inside

```
game-polish-audit/
├── SKILL.md                     workflow, principles, report template and quality bar
├── references/
│   ├── lenses.md                detailed checklists for the nine audit lenses
│   ├── techniques.md            game feel techniques, starting values, frameworks and sources
│   └── engine-notes.md          where to look and which primitives to expect, per engine
└── scripts/
    └── scan_feedback.py         engine-agnostic scan of feedback coverage (read-only)
```

`scan_feedback.py` is a heuristic aid: it flags scripts that read input or change state but trigger little feedback, counts assets, lists placeholder-looking names and checks for accessibility and settings signals. You can run it on its own:

```bash
python -I game-polish-audit/scripts/scan_feedback.py /path/to/your/game
```

Requires Python 3.8 or newer and no extra packages.

## Engines

Written to work with any engine. Engine-specific notes exist for Godot, Unity, Unreal, GameMaker, web frameworks and LÖVE/custom engines. It has been used on a Godot 4 project; the other engines' notes are based on general knowledge and have had less testing, so improvements and corrections are welcome.

Blueprint-heavy Unreal projects are the hardest case, since visual graphs are not greppable text. The skill marks those findings as inferred and asks for screenshots or exports.

## Limitations

- It cannot feel the game. It reads code, assets, docs and anything you share, and it tells you which things need a playtest.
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
