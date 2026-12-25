# Audit lenses

Detailed checklists for Phase 3. For each lens: what to look for, how to find it in a project, and the typical flaws. Use the questions as probes, not as a form to fill in. Only report what you find evidence for, and mark in the coverage map which lenses you used on which part of the game.

Lenses 3, 5, 6 and 8 are judged mostly **on screen**: open captures before writing about them. Lenses 1, 2 and 9 start in the code. Lens 4 cannot be settled without a person playing.

---

## 1. Verb feel (input to feedback chain)

For every main verb (move, jump, attack, dash, interact, place, aim, shoot, build, select...), trace the chain:

**Input -> Response latency -> Motion -> Feedback -> Consequence -> Recovery**

Probes:
- **Input handling:** Is input read in the right place (physics vs. frame)? Is there input buffering (press slightly early still counts) and forgiveness windows (coyote time, grace on edge, generous hitboxes for the player and strict for enemies)? Any dropped inputs during animations or state transitions?
- **Response:** Is there an instant visible/audible acknowledgment on the same frame as the input? Long wind-ups with no cancel or telegraph feel laggy; none at all feel weightless.
- **Motion:** Are accel/decel curves tuned or is velocity set instantly? Does movement have weight (ease-in/out), arcs, apex hang, variable height by hold duration, fast-fall? Is camera motion supporting the movement (lookahead, smoothing, no jitter)?
- **Anticipation / action / follow-through:** Do actions have a readable beginning, a decisive moment, and a settle?
- **Impact:** On contact (hit, land, pickup, place, collide) is there hitstop, squash/stretch or recoil, particles, a layered sound, and a reaction from the thing hit?
- **Recovery:** Does the verb return control smoothly? Any sluggish recovery that punishes without teaching?
- **Variation:** Is the verb always identical, or do sound/particles/animation vary slightly to avoid repetition fatigue? Does intensity scale with magnitude (soft vs. hard landing, light vs. heavy hit)?
- **Mastery headroom:** Is there a skill ceiling and are expert moves rewarded visibly (combos, perfect timing, style)?

Typical flaws: silent state transitions; identical sound on every repeat; effects not scaled to magnitude; input dropped during animation lock; camera that fights the player; actions with consequence but no acknowledgment.

How to find: read the player controller/state machine; list each state entry/exit and what it triggers; grep for tween/animation/particle/audio calls near those transitions (`scripts/scan_feedback.py` lists the project's own feedback functions and the event functions that never reach one).

---

## 2. Feedback layering

For each important event, check which channels respond. Rich events use several in sync; trivial events use few.

| Channel | Questions |
|---|---|
| Visual on object | squash/stretch, flash, scale pop, shake, color change, trail, squash on receiver |
| Particles/VFX | burst, dust, sparks, ambient trail, screen-space overlay; lifetime and density suited to the event |
| Audio | layered sounds (attack + impact + material + tail), pitch/volume variation, ducking, distinct sound per outcome, positional audio |
| Camera | impulse shake with falloff, zoom punch, lookahead, framing for emphasis, slow-mo |
| Time | hitstop, brief slow-motion on key kills/wins, anticipation freeze |
| UI | number pop, bar animation (damage ghost bar), counter roll-up, icon bounce, toast |
| World | environment reacts: foliage sway, props knocked, decals, screen-edge effects |
| Haptics | controller rumble tied to events, with an off switch |

Probes: Is there an event whose consequence is big but whose feedback is one channel only? Is there one with huge feedback but small consequence (fatigue and devalued big moments)? Is feedback hierarchy consistent (the bigger the event, the bigger the response)? Are feedback channels in sync (sound lands on the same frame as the visual impact)?

---

## 3. Key moments

These carry more perceived quality per hour of work than anything else. Walk the full flow and examine each.

- **Boot and first launch:** logo/splash length, skippable, language/settings defaults, first input within seconds. Does the first screen already express the game's identity?
- **Main menu:** transitions between screens, hover/focus/press feedback, music, controller navigation, quit confirmation, a sense of life (idle animation, parallax).
- **Onboarding (first 5 minutes):** Does the player learn by doing? Is the first success quick and celebrated? Are teaching moments safe (no punishment while learning)? Are prompts contextual, input-device aware and dismissible? Is there a "hook" moment early that shows the fantasy at full strength?
- **First failure:** is it fair, understandable, and quick to retry?
- **Near-miss and clutch moments:** is there a reward/acknowledgment for narrow escapes?
- **Damage/low health/danger:** audio and visual escalation; clarity of source.
- **Death/fail:** is the cause communicated? Time to retry (should be near instant for frequent fails)? Does the fail moment have its own staging (freeze, sound, transition) instead of an abrupt cut?
- **Victory/level end:** staged payoff: freeze or slow-mo, fanfare, camera move, score tally with roll-up, "new best", stars/medals, a clear next action. Is the results screen a reward or a form?
- **Progression milestones:** unlocks, new areas, upgrades, with ceremony proportional to importance.
- **Pause/resume/quit/return:** pause feel, resume countdown where needed, state kept.
- **Transitions:** scene changes, level loading, fades. Hard cuts, flashes of unstyled content, loading with no feedback.
- **End/credits/return to menu:** a good last impression.

Typical flaws: results screen is a static list; death cuts to black with no staging; tutorial is a wall of text; first victory is not celebrated; menus are silent and instant; no "one more try" loop speed.

---

## 4. Pacing and difficulty

- Map the experience as an intensity curve: where is tension, release, downtime, surprise? Flat curves bore; relentless curves exhaust.
- **Teaching ramp:** one new idea at a time, introduced safely, then tested, then combined (introduce, develop, twist, conclude).
- **Difficulty:** spikes, cliffs, dead zones; fairness (deaths feel like the player's fault); catch-up and assist options; whether an expert and a novice both have a good time.
- **Session shape:** natural stopping points, length of a run/level vs. the target session, repetition across runs (variation, procedural seeds, modifiers).
- **Variety:** do mechanics, enemies, visuals, music change at a rhythm that keeps the player curious? Is any content a long stretch of the same?
- **Reward cadence:** frequency and size of rewards; are there long droughts or reward inflation?
- **Downtime:** travel, waiting, menus, loading. Cut or make interesting.

Mostly `[INFERRED]` or `[PLAYTEST]`. Bots and scripts do not measure how hard or fun something is for a person, so say which test a person should run (e.g. time-to-first-fail, time-to-first-success, fail count per level on a fresh player).

---

## 5. Clarity and readability

- **Cause and effect:** after any event the player should know what happened and why (what hit me, what did I just pick up, why did the score change).
- **Affordances and signifiers:** interactables look interactable; hazards look dangerous consistently; consistent color/shape language.
- **Visual hierarchy in play:** player, threats, collectibles and goals each separable at a glance, including in chaos and in motion. Check contrast against all backgrounds, silhouette clarity, VFX not hiding gameplay.
- **Telegraphs:** enemies/hazards announce before they act, with enough time and a distinct audio cue.
- **Rendering and staging:** for each place, look at the ground, the distance, the edges of the world and the contact between things: does anything float, flicker, cut through something else, look unfinished or break the style? Does anything look like one thing and behave like another?
- **Consistency across a set:** when the game has several of something (levels, characters, items, modes), put them side by side. Which one is missing its icon, sound, name, colour, explanation or special touch?
- **Every refusal explains itself:** when the game does not count something the player did, does it say why?
- **UI:** font legibility at target resolution, safe margins, HUD density, information the player needs vs. noise, numbers formatted, consistent iconography, controller glyphs matching the device, localization overflow.
- **Goals:** does the player always know the objective or the next step? Is there a recovery path when lost (hint, marker, recap)?
- **Audio clarity:** mix balance between music, effects, voice, UI; important cues not masked; ducking.
- **Camera:** shows what the player needs; no motion sickness triggers; no obstruction.

---

## 6. Identity and cohesion

- **One voice:** does art direction, palette, UI skin, typography, sound design, music, writing, naming and juice style feel like one author? List mismatches (placeholder-looking assets, mixed art resolutions/styles, inconsistent outline, stock-sounding SFX next to custom music, UI that belongs to another game).
- **Signature:** is there one memorable, ownable thing: a mechanic twist, a visual device, a sound, a character, a joke, a recurring motif? If not, propose candidates grounded in what the project already has.
- **Borrowed parts:** list what each distinct character, item and screen plays and shows. Important things that share someone else's sound or picture lose identity.
- **Music and audio identity:** per-area/mode music, adaptive layering or transitions, silence used on purpose, UI sounds in the same sonic palette.
- **Tone consistency:** humor/seriousness, cuteness/menace across menus, text, effects and mechanics.
- **Placeholder audit:** list remaining placeholders by visibility to the player; fix the most visible first.
- **Marketing alignment:** if a trailer/store page exists, does the game deliver the moments it promises? Do screenshots show the strongest, clearest frames?

---

## 7. World reactivity and surprise

- Does the world answer the player (grass bends, water ripples, props react, NPCs notice, sounds vary by surface)?
- Are there small unrequested delights: easter eggs, idle animations, cosmetic reactions, secret interactions, rare variants, funny failure states, text flavor?
- Are there moments of authored spectacle (set piece, reveal, scale change) paced among systemic play?
- Are player expression and personalization offered (cosmetics, naming, replays, photo mode, sharing)?
- Does the game remember things (stats, best runs, achievements that tell stories) and show them?

---

## 8. Restraint and accessibility

Findings in this lens are as valuable as additions.

- **Over-juice:** effects stacked on every event; constant shake; flash overload; sounds so frequent they become noise; particles obscuring gameplay; slow-mo overused. Recommend cuts and a feedback hierarchy.
- **Photosensitivity:** flashing frequency/area, full-screen flashes, strobing effects; provide a reduce-flash option.
- **Motion:** screen shake, camera bob, zoom punches, parallax; provide intensity sliders or a reduced-motion switch.
- **Color:** color-blind safety (do not rely on red/green alone; add shape/pattern/icon); contrast ratios for text.
- **Input:** full remapping, hold vs. toggle, one-handed or simplified options where feasible, adjustable sensitivity and deadzones, controller and keyboard parity.
- **Audio:** separate volume buses (master, music, SFX, UI, voice), subtitles/captions for meaningful audio, visual substitutes for critical audio cues.
- **Difficulty/assist:** options that widen the audience without shaming (assist toggles, skip, extra time).
- **Text:** size options, language coverage, reading speed.
- **Settings persistence:** settings saved, applied at boot, with sane defaults.

---

## 9. Release hygiene

- First 30 seconds on a clean machine: install/launch, window mode, resolution, default volume (too loud at first launch is a common flaw), default language.
- Loading and hitches: stutter on first spawn of effects/shaders (warm-up needed), long loads with no feedback.
- Error and edge states: disconnected controller, lost focus (pause on alt-tab), save corruption, empty states in lists, extreme resolutions/aspect ratios.
- Save/progress: autosave clarity, never lose progress silently. Read the function that writes the save: what is left if the game closes halfway through?
- Developer shortcuts: which debug keys, commands and test content still work in the build the player gets?
- Several players: someone leaves, arrives late or loads slowly; what does each of the others see?
- Performance feel: frame pacing, vsync/frame cap, input latency options.
- Store-facing: capsule and screenshots show clear, strong moments; trailer first 5 seconds; description matches the actual game.
- Legal/credits/third-party licenses for assets and music present.
