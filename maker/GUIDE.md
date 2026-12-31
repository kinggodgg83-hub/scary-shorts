# How each Short is made

Two styles, alternating. Check `posted.md` for the last style and every past story.

1. `maker/setup.sh <style> <workdir>` (workdir outside this repo).
2. Write a NEW original story: hook in the first line, twist at the end, 35-55 seconds, about 95-125 words.
   Put it in the `L` list in `voice.py` (speaker, line, pause, scene name). Run `python3 voice.py`.
3. Rework the visuals for that story. The scripts here are the finished code of one episode of each style:
   reuse the engine (camera, people, houses, captions, lighting), but build new scenes, props and shots.
   Every timing that refers to `M[n]` or a fixed second belongs to the old story and must be rewritten.
   - blocky: `scene.js` (three.js), `render.py` (captions and frames), `sound.py`
   - realistic: `draw.py` (painted scenes), `sound.py`
4. `python3 render.py test` (blocky) or `python3 draw.py test` (realistic) writes `sheet.jpg`. Update the test times, LOOK at it,
   and fix anything hidden, cut off, too dark or covered by captions.
5. `python3 sound.py`, then render both halves: `python3 <render.py|draw.py> r 0 2` and `... r 1 2`.
6. `maker/finish.sh out.mp4`. Under 60 seconds and under 95 MB. Look at frames of the finished file.

Rules: fiction only; no real people, brands, existing characters or copied stories; no gore, self-harm or
sexual content; no children being hurt. Never claim it is real footage or a real event, or Roblox gameplay.
