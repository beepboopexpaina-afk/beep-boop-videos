# Beep Boop daily production playbook

Series: short vertical AI-explainer videos (1080x1920, ~30-40 s) for @beep_boop_explains / Ram's YouTube channel.
Calendar: `automation/calendar.json` (one entry per day; only `status: todo` days are produced automatically).
Days 1-2 were made by Ram, Day 3 was scheduled by hand. Automation starts at Day 4 (Tue 15 Dec 2026).

## Style (fixed; 15 Dec 2026 on Ram's request: ALL videos use the "reel motion" style; it replaces the whiteboard style)
Reference: Ram's Brands Tailer reel, adapted in `WiFi Explained.mp4` and `How Does AI Learn Explained.mp4`. Extract a few stills with ffmpeg and LOOK at them before the first build of a session. Renderer: `automation/reel/` (read its README; working examples in `automation/reel/examples/`). Rules:
- 1080x1920, 30 fps. One scene per spoken sentence (or two short ones). Each scene is a full colour block over a faint dot grid: orange / white / blue, never the same colour twice in a row. A small "Simple AI Explainers" badge stays top-left.
- Each scene has a two-line headline (small light line, big bold keyword line, 2-4 words each) that builds word by word (blur to sharp, drifting up), then a hero illustration that literally shows the sentence (drawn in code, flat glossy shapes with soft shadows: target and arrows for "practices", a QR code built from modules, sliders nudging, a router with waves, etc.). Keep hero art between screen y 560 and 1100 and headlines above y 520.
- The robot mascot stands bottom-centre in every scene (cream head, orange ear cups, big blue eyes, orange antenna ball; blinks and bobs, mouth follows the voice-over loudness, waves at the start and in the outro). Never remove it.
- A dark caption pill at the bottom shows the spoken sentence word by word with orange keywords (hidden in the outro).
- Transitions fill the pauses between sentences (about 0.5 s) and are object-driven: `zoom` (hero zooms past the camera with zoom blur), `ring` (circle wipe), `pushx`, `pushy`, `wipe`. Do not repeat one twice in a row.
- Outro scene (navy): orange card "Simple AI Explainers" + "Follow for more AI, explained simply." The outro line MUST be voiced: generate it as a separate Jessica clip and append it to the voice-over, so the audio covers the whole outro scene (an existing clip of it can be cut from `How Does AI Learn Explained.mp4`, 26.5 s to 29.7 s).
- Script: ~95 words, 35-40 s spoken. Hook in the first sentence, 5-6 simple ideas, plain words.
- Build: write `video.py` (copy an example): `CONFIG` with `audio` (final voice-over wav), `voice_end`, `dur` (audio length + about 0.8 s), `sentences` [(start, end, text, [keywords])] from `ffmpeg silencedetect` or ElevenLabs timestamps, `starts` (each scene start = its sentence start minus 0.03 s; last entry = outro start), `scenes` (dict bg/small/big/hero/labels) and `trans`. Then `python3 -I automation/reel/run.py video.py stills <8-10 times>` and Read `sheet.png`: no overlaps, nothing clipped, spelling right; then `python3 -I automation/reel/run.py video.py make "<Title> Explained.mp4"`.
- The old whiteboard renderer (`automation/whiteboard/`) and navy renderer (`example-day3/`) are kept for reference only and must NOT be used for new videos.

## Voice
ElevenLabs `creative_generate_speech`, model `eleven_v4`, voice "Jessica" voice_id `cgSgspJ2msm6clMCkdW9`. Generate the main script, then a short separate clip "Follow for more AI, explained simply." and splice it after the main audio with a 0.25 s gap (see Day 3: ffmpeg atrim + adelay + amix/concat). Download audio from the elevenlabsusercontent.com URL in the result.
Timing (also drives when the robot talks): find pauses with `ffmpeg silencedetect` (or the ElevenLabs timestamps) to get the start/end of each spoken sentence; use them for the caption notes (`captions`) and for each element's `at` (draw an element as its sentence starts). The robot's mouth is animated automatically from the audio.

## Build steps (video)
1. Write script; generate audio; assemble final_vo.mp3.
2. Write `video.py` for the reel renderer (see Style), `audio` = final_vo.wav (voice-over incl. the voiced outro line), `dur` = audio length + 0.8 s.
3. Render stills at ~8-10 times across the video with `run.py ... stills` and LOOK at `sheet.png` (Read the png). Fix and repeat.
4. Render the full video with `run.py ... make "<Title> Explained.mp4"` (muxes the AAC audio). Check duration with ffprobe and that the last 3 seconds have audio.
5. QA contact sheet of ~8 frames across the final mp4 before publishing.

## Thumbnail
Thumbnails are UNCHANGED (Ram only changed the video style). Higgsfield `generate_image` (model auto, 9:16). Prompt in the Day 3 style: glossy 3D cute white ceramic robot with big blue eyes, orange ear cups, glowing orange antenna ball, dark navy background with orange bokeh, huge bold title text at the top (white first line, orange second line), topic-relevant pose. Check the title spelling in the result. The sandbox cannot download Higgsfield images, so use the Higgsfield result's public image URL directly as `thumbnail_url` in the manifest (Windsor fetches it).

## Carousel (unchanged)
`python3 carousel-tool/make_carousel.py spec.json carousel-<slug>` (see carousel-tool/README.md; Day 3 spec: cover "What is a / Neural Network?", 4 content slides, closing). Needs the base images in `carousel-chips/`. Put the 6 jpgs in `carousel-<slug>/` and look at them before publishing.

## Files to commit (git push to main of beepboopexpaina-afk/beep-boop-videos)
- `<Title> Explained.mp4`  (video)
- `carousel-<slug>/<prefix>_1..6.jpg`
- `manifests/YYYY-MM-DD.json`  (YYYY-MM-DD = the day the VIDEO goes public)
Manifest fields:
```json
{"day": 4, "date": "2026-12-15", "topic": "How does AI learn?",
 "video_url": "https://raw.githubusercontent.com/beepboopexpaina-afk/beep-boop-videos/main/<url-encoded file name>.mp4",
 "thumbnail_url": "<public image url>",
 "youtube": {"title": "...", "description": "...", "tags": ["AI", "..."]},
 "reel_caption": "...", "carousel_urls": ["https://raw.githubusercontent.com/.../carousel-x/x_1.jpg", "... x_6.jpg"],
 "carousel_caption": "... Follow for more simple AI explainers 🤖\n#ai #..."}
```
After pushing, set that day's `status` to `produced` in `automation/calendar.json`.

## Publishing (done by separate daily tasks, reading the manifest of the day)
- 1:45 PM IST on the video date: YouTube upload (private, publish_at 18:30 IST that day) + thumbnail.
- 6:30 PM IST on the video date: Instagram Reel (video, cover = thumbnail, share to feed).
- 6:30 PM IST the day after the video date: Instagram carousel.
Windsor accounts: YouTube "177059", Instagram "17841456356488258". YouTube allows one upload per day.

## Calendar fields and posting rules (added 14 Dec 2026, from Ram's analytics review)
Some calendar entries carry two extra fields. When an entry has them, use them:
- `hook`: the FIRST spoken sentence of the script, word for word, and the first thing shown on screen. Viewers skip Reels in the first 3 seconds, so open with it.
- `comment_question`: end the Instagram reel_caption and the carousel_caption with this question, and use it as the pinned-comment question. Keep it short and answerable in a word or two.
Other rules for every manifest:
- YouTube title: a specific question or surprising claim, based on `topic`. Do not use the "Explained in 25 Seconds" template.
- Instagram hashtags: 3-5 relevant ones (for example #ai #aiexplained #howitworks plus one topic tag). Never #shorts on Instagram.
- Some topics are everyday tech rather than AI itself (Face ID, QR codes, Wi-Fi). Keep the series tone, and tie the idea back to AI only where it is honest.
- Facts: keep claims general and well established. Do not invent figures. If unsure of a number, leave it out.
- Carousel: end the last content slide's body or the caption with "Save this for later."
