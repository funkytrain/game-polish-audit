# Techniques and principles

Reference for Phase 3 and for the fixes you propose. Name a principle when it explains the reason to the developer; the report has no bibliography. Numbers are **starting points to tune by feel**, never rules. Always present them as such and adapt to the game's tempo and tone (a fast arcade game wants shorter, snappier values than a heavy action game).

---

## Foundations: what makes controls feel good

Source: Steve Swink, *Game Feel* (the six building blocks: input, response, context, polish, metaphor, rules). Core idea: game feel is real-time control of virtual objects in a simulated space, with interactions emphasized by polish. Feel is perceived through **responsiveness** (fast, predictable reaction), **sensation** (audiovisual richness), **sense of mastery** (learnable, deep control), and **appeal** of the motion itself.

- Response time: the player's action should visibly acknowledge within ~1 frame to ~100 ms. Beyond ~150 ms it reads as lag unless deliberately telegraphed (heavy wind-up).
- Make the object's motion pleasant on its own (acceleration curves, arcs, weight) before adding effects. Effects on top of bad motion do not rescue it.

## Forgiveness (invisible helpers)

Players should feel skilled, not punished by implementation detail.
- **Coyote time:** allow jumping for ~80-120 ms after leaving a ledge.
- **Jump/action buffering:** accept a press made ~80-150 ms before it becomes valid and fire it as soon as possible.
- **Variable jump height:** cut upward velocity on release; add apex hang (reduced gravity near the top) and heavier fall gravity.
- **Corner correction / ledge nudge:** nudge the player around corners by a few pixels instead of blocking.
- **Generous player hitbox for pickups, strict for hurtboxes;** auto-aim or magnetism assistance where aiming is secondary.
- **Input leniency in combos and timed actions.**
Make forgiveness tunable and, where it affects difficulty, optional.

## Juice

Source: "Juice it or Lose it" (Martin Jonasson & Petri Purho): take a plain prototype and add feedback until each action feels rewarding. "The Art of Screenshake" (Jan Willem Nijman, Vlambeer): stacking small effects (muzzle flash, recoil, bullet casings, camera kick, hitstop, enemy knockback, permanence of debris) transforms perceived power with no change in rules.

Rules of thumb:
- **Proportionality:** feedback magnitude scales with consequence.
- **Layering:** several small simultaneous cues beat one big one.
- **Synchronization:** audio, visual and time effects land on the same frame.
- **Permanence:** leave consequences (debris, scorch marks, shell casings) so the player's actions leave a trace.
- **Variation:** pitch +/- 5-10%, random from 3-5 sample variants, slight rotation/scale jitter.
- **Hierarchy:** reserve the loudest effects for the rarest, most significant events.

### Starting values (tune)
| Technique | Starting point | Notes |
|---|---|---|
| Hitstop (freeze frames) | 40-80 ms light hit, 80-150 ms heavy, 150-250 ms finisher | Freeze attacker and victim; keep camera/particles alive to avoid a dead feel; stacking hits should not accumulate unboundedly |
| Screen shake | trauma model: add 0.2-0.6 per event, decay ~1.5-2.5 /s, shake = trauma^2 or ^3, noise-based (Perlin) offset and small rotation | Always scale by a user setting; cap max; shake the camera, not the HUD |
| Squash and stretch | 10-30% scale deformation over 60-150 ms, volume-preserving (stretch Y, squash X) | Land squash, jump stretch, hit recoil |
| UI pop | scale 1.0 -> 1.15 -> 1.0 over 120-200 ms with ease-out/back | For counters, pickups, button presses |
| Hit flash | 1-3 frames of white/additive on the receiver | Short; avoid flashing the whole screen |
| Slow motion | 0.2-0.5 timescale for 100-400 ms on rare finishers/wins | Rare; ease in/out the timescale |
| Camera punch/zoom | 2-5% FOV or zoom kick, 100-250 ms recover | Subtle; pair with sound |
| Damage ghost bar | main bar drops at once, trailing bar catches up after ~300 ms delay | Shows the size of the loss |
| Number roll-up | 0.6-1.5 s count with tick sounds and rising pitch | Results/score screens |
| Particles for impact | burst of 6-20, lifetime 0.2-0.6 s, plus 1-2 slower lingering elements | Shape follows material |

## Animation principles

Source: Disney's 12 principles (Johnston & Thomas, *The Illusion of Life*). Most relevant to games:
- **Anticipation:** a brief opposite motion before an action (crouch before jump, wind-up before strike). Keep short on the player's own actions to protect responsiveness; make it long on enemies for readability.
- **Squash and stretch,** **follow-through and overlapping action** (secondary parts like hair, tail, capes settle after the main body), **slow in and slow out** (easing), **arcs,** **exaggeration,** **timing,** **staging** (make the important thing the clearest thing), **appeal.**
- Easing: prefer ease-out for responses to the player (fast start, soft end); ease-in-out for ambient motion; avoid linear except for mechanical things. "Back"/overshoot easing gives playful bounce; "elastic" sparingly.

## Audio

- **Layer** each important sound: transient/impact + body + material/texture + tail/reverb (+ sub for heavy hits).
- **Vary:** several variants, pitch and volume randomization, avoid immediate repeats.
- **Pitch as information:** rising pitch for combos/streaks/collection chains; falling for failure.
- **Mix:** buses for master/music/SFX/UI/voice; duck music under important cues; keep loudness consistent across assets; check clipping and default volume.
- **Music:** responds to state (intensity layers, stingers on events, different tracks per area, smooth transitions on beats), and silence has value.
- **UI sound:** hover/focus/confirm/back/error each distinct, short, from the same palette.
- **Spatial:** positional audio for off-screen threats; distance attenuation; reverb zones if relevant.
- Audio often accounts for a large share of perceived impact: if a verb has visuals but no sound, that is usually the cheapest high-value fix.

## Camera

- Smooth follow with dead zone and lookahead in the facing/velocity direction; faster catch-up on large displacement.
- Impulse-based shake, zoom punch for impact, framing shifts to emphasize moments; avoid camera control that fights the player.
- Prevent motion sickness: no constant roll, limited bob, options to reduce.

## Staging key moments

- **Fail:** freeze or slow beat -> distinctive sound -> clear cause -> instant retry affordance. Keep the retry loop under ~2 seconds for frequent fails.
- **Win:** freeze/slow-mo beat -> fanfare -> camera emphasis -> tally with roll-up -> "new best"/medal -> clear next button. Let skip/accelerate be possible for repeat players.
- **Onboarding:** "show, don't tell"; teach in a safe space; the first success within ~30-60 s; celebrate it.
- **Transitions:** use a consistent transition language (wipe, iris, fade with sound), cover load hitches, and carry momentum (music continues or crossfades).

## Flow, pacing, difficulty

- Flow (Csikszentmihalyi): balance challenge and skill, clear goals, immediate feedback. Too easy -> boredom, too hard -> anxiety.
- Intensity curves: alternate peaks and valleys; place a quiet beat after intense ones.
- Level teaching pattern (popularized by Nintendo's design talks and Mario level design analyses): **introduce** a mechanic safely, **develop** it with variations, **twist** it with a surprise, **conclude** with a mastery test. Also "Kishotenketsu" style structure.
- Fairness: death should be explicable and avoidable; telegraph, then punish.
- Retention loop: the "one more try" feeling comes from fast retry, short sessions, visible progress, and a nearly-won feeling.

## Design frameworks for framing findings

- **MDA** (Hunicke, LeBlanc, Zubek): mechanics -> dynamics -> aesthetics. Use it to link a missing feedback to the intended emotional aesthetic.
- **Jesse Schell, *The Art of Game Design: A Book of Lenses*:** useful lenses include Surprise, Curiosity, Endogenous Value, Juiciness (Lens of Feedback), Flow, Visible Progress, Moments, Resonance, Unification, The Elemental Tetrad.
- **Self-Determination Theory** (autonomy, competence, relatedness): competence is served by clear feedback and mastery; autonomy by meaningful choice and expression.
- **Sakurai's *Game Maker's Notebook*** (clarity, readability of action, responsiveness) and GMTK (Mark Brown) videos are good vocabulary sources; use them as inspiration rather than citing specifics unless verified.

## Accessibility sources

- Game Accessibility Guidelines (gameaccessibilityguidelines.com): basic/intermediate/advanced checklists.
- Photosensitivity guidance: avoid more than 3 flashes per second over a significant screen area (WCAG 2.3.1 concept); provide reduce-flash options.
- Microsoft's Xbox Accessibility Guidelines (XAGs) and AbleGamers' resources for broader checks.

## Verification note for the auditor

These references come from well-known talks, books and published guidelines, but exact figures vary by game. When a recommendation depends on a specific claim, state it as a principle and a tuning start, not as a quotation. If a web search tool is available and you need to cite a specific number or quote, verify it before including it.
