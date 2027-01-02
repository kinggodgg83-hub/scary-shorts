# How each Short is made

Format since Jan 1, 2027 (the user's choice): blocky animated "In this town..." stories. No more plain scary stories.
The `realistic` style is retired. Check `posted.md` for every past story and for an open part 1.

## Story
- First line starts "In this town, ..." and sets ONE strange rule or fact about the town.
- An interesting story, not just scares: mystery, secrets, funny moments, a clue viewers can spot, and a twist at the end.
- New idea each time, or a fresh remake of one of OUR past stories with a different rule, characters and ending.
  Never copy another creator's script, characters or video.
- 45 to 75 seconds, about 120-190 words. Different voices for the characters who speak.
- Usually one full story. About one in three is a two-part story: part 1 ends on a real cliffhanger and says part 2 is tomorrow;
  part 2 is the next day's video, opens with a one-line recap and finishes the story. Put "(Part 1)" / "(Part 2)" in the title.

## Look and energy (the user sent an example on Jan 1 and wants "animation like this")
Every video must look and move like the "numbers" episode in `maker/blocky/`, which was built to match that example:
- Cartoon 3D: flat toon shading, thick dark ink outlines, hot purple/pink/gold sunset with a giant sun, colourful city towers.
- Something big in the first second (riding on a van, a chase, a fall), and a new shot or camera angle every 1-3 seconds.
- Nonstop motion with a REASON (the user does not want everyone dancing all the time): characters act out the line being spoken -
  wave, point, think, shrug, run, duck, cheer once, clap. No looping dance or beat-bobbing unless the story is about dancing.
  Use `surf` (balancing on a vehicle), `hips`, `clap`, `pose`. Keep squash and stretch, jumps on big moments, camera tilt, punch-in on every cut, shake on impacts.
- Big action where the story allows: chases, explosions (`boom`), flying debris (`shards`), money (`rain`, `burst`, `trail`), crashes.
- Pop-up sticker cards and big slanted titles (`ST` in `render.py`), and heavy captions with the spoken word in yellow.
- Upbeat 128 bpm beat that drops out before key moments, plus whoosh, pop, ding, blast and engine sounds. Voices stay clearly louder.
- Our own characters and town only. Do not copy the example's mascot, its text, or any other creator's characters.
- Narrator voice: a little high-pitched, young and enthusiastic, never deep (the user's request). Keep `lively` and the `n` settings
  in `voice.py` (about 185 Hz), write lines with energy, and keep other characters' voices clearly different but not very deep.
Helpers in `scene.js`: `car`, `drv`, `scroll` (endless city street), `pose`, `surf`, `sprint`, `cheer`, `ding`, `DAY`, `NIGHT`, `text` (sign).
Make new scenes, vehicles, props and palettes for each story, so episodes do not look the same.

## Steps
1. `maker/setup.sh blocky <workdir>` (workdir outside this repo). The code there is the finished "numbers" episode.
2. Put the new lines in `L` in `voice.py` (speaker, line, pause, scene name). Run `python3 voice.py`.
3. In `scene.js` keep the engine and build new scenes, props, characters and shots in `draw(t)`. Rewrite everything tied to `M[n]`,
   the numbers over heads (`num`, `pop`) unless the story needs them, and the cues in `sound.py`.
4. Detail and good animation are required (the user asked for this). Keep and use what is there: bending elbows and knees,
   blinking, lips synced to speech (`o.mo=AMP(t)`), idle breathing, walk cycle, gestures while talking, reactions with overshoot,
   props that fall and bounce, camera moves, clouds, birds, smoke, flowers, string lights. Nobody should stand frozen.
   Give each episode some new props or a new place.
5. `python3 render.py test 0.2,1.5,2.8,...` (up to 28 times in seconds), then LOOK at `sheet.jpg`. Also test a few frames 0.1-0.2 s
   apart in moving shots. Fix anything hidden, cut off, frozen, too dark, or faces and numbers covered by captions or cards.
6. `python3 sound.py`, then `./render_all.sh` (run it again until it says "all done"; about 20 minutes, over several calls).
   Chunks can start mid-scene, so `draw(t)` must set everything itself (sign text too) and never rely on earlier frames.
7. `maker/finish.sh out.mp4`. Look at frames of the finished file. 45-75 seconds, under 95 MB.
8. Copy the new `scene.js`, `render.py`, `sound.py`, `voice.py` back to `maker/blocky/` if they improve the engine.

Rules: fiction only; no real people, brands, existing characters or copied stories; no gore, self-harm or
sexual content; no children being hurt. Never claim it is real footage, a real event or Roblox gameplay.
Do not use Roblox's name, logo or characters; the blocky look here is our own.
