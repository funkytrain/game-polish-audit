# Looking at the game

How to get images, video and sound measurements without bothering the user or touching their data.

## Before launching anything

1. Read `COMO-MIRAR.md` in the audit folder. If it exists, use its commands and respect its limits.
2. If it does not, look for the project's own options: search the code for command-line arguments and words like `screenshot`, `capture`, `shot`, `profile`, `seed`, `headless`, `autoplay`; read the testing docs.
3. Look for the user's limits in docs, memory and earlier messages (no window in front, no bots to judge difficulty, a machine that is in use).
4. If no source says whether you may launch the game, ask once. Without an answer, work with existing images and say so.

## Rules

- **Never capture the desktop or another window.** Private things may be on screen. The game must save its own image. If it has no such option, use existing material or propose adding one; do not add it yourself.
- **Protect saves.** Find where the game writes (profile, options, photos, statistics) and use a separate profile. If something cannot be separated, copy that folder first and check afterwards that nothing changed. If neither is possible, do not run that part.
- **Stay out of the way:** off-screen or unfocused window, no sound, and close only what you started. `engine-notes.md` says how for each engine.
- **Runs are short and end by themselves.** Put a time limit on each. A few at a time in parallel is fine; do not saturate the machine.
- **Bots do not judge fun or difficulty.** They are useful to reach a place or a moment, not to say how hard it is.
- An error in the console during your own run is evidence: note it.

## What to capture

Take it from the coverage map, starting with what a new player sees:

- title, main menu, each panel opened from it (options, profile, album, help), and the first launch with an empty profile;
- **every** map or level, from the player's camera, with the interface on; also a wide view if there is one;
- a calm moment and a busy one of the main mode, and each other mode;
- key moments: countdown, win, lose, results, unlock, chapter end, credits;
- every member of a family that has its own card, icon or model.

Also try the uncomfortable cases: the longest language, the smallest supported resolution, a full list, an empty list.

If launching each capture takes long, write one script that takes them all, in groups of three or four in parallel, into a temporary folder.

## Record what happens over time

Still captures of the start of each level show half the game. Endings, defeats, result cards, introductions and transitions carry much of the experience, and faults hide there: a button missing on the last card, a title over a face, a moment with no sound. So record, not only capture:

- one whole match on each map, up to the end of the results;
- for each kind of level, one **win** and one **defeat**, with the card that follows, and what pressing the highlighted button does next;
- the biggest moments of the game (boss, twist, ending) from start to finish;
- each cutscene and introduction.

If the engine can write a video of itself, use it: it is not affected by the window or by other programs, and it keeps the sound, so you can measure whether a moment is silent. Then take one frame every one or two seconds with `look.py frames` and join them with `look.py sheet`. Videos are heavy (a match can take 60 MB or more at 15 frames per second): delete each one once you have its frames and sound figures, and check the free disk space first.

A bot may play for the recording. It shows what appears on screen, not how hard or fun it is, and it often does not move the camera.

## How to look

```
python scripts/look.py sheet OUT.jpg A.png B.png ...      # labelled contact sheet
python scripts/look.py cvd OUT_DIR A.png                  # three kinds of colour blindness
python scripts/look.py frames VIDEO OUT_DIR --every 2     # stills of a clip or recording
python scripts/look.py loudness assets/audio              # LUFS and peak of each file
```

Use sheets to compare (six to nine images each) and then open at full size whatever catches your eye. Go over each image on purpose, not at a glance:

- **Text and interface:** overlaps, cuts, tiny or low-contrast text, things outside their box, leftover test text.
- **Ground and contact:** does anything float, sink or lack a shadow? Is it clear where things stand?
- **Distance and edges:** horizon, end of the world, sky, seams, repeated texture, noise.
- **Shapes and surfaces:** visible facets, stains, jagged edges, one object in another style.
- **Reading at a glance:** where are you, what is dangerous, what do you want? Squint, or shrink the image.
- **Side by side:** which map, character or card has less care than the others?

A still does not show movement, timing or jitter. For those take several captures a fraction of a second apart, or frames of a recording, and otherwise leave it as `[PLAYTEST]`.

For audio, loudness finds files far from their group. It does not tell you whether something sounds good: that needs a person.

What you see in an image is what is there, not the cause. Find the cause in the code before proposing a fix, and check that it is not an effect of your own capture (first frame, missing shader, spectator camera, test profile).

## COMO-MIRAR.md

Leave the next audit what you learned, in the report's language, in the audit folder:

```markdown
# Cómo mirar el juego
Comprobado: <fecha>, <versión o commit>

## Límites
- <lo que el usuario no quiere que se haga, y por qué si se sabe>

## Antes de lanzar
- <perfil aparte, ventana fuera de pantalla, sin sonido…>

## Capturas que funcionan
- <qué se ve>: `<orden exacta>`

## Lo que no se puede capturar todavía
- <qué y por qué>
```
