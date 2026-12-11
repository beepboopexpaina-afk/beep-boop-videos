# Beep Boop daily production playbook

Series: short vertical AI-explainer videos (1080x1920, ~35-40 s) for @beep_boop_explains / Ram's YouTube channel.
Calendar: `automation/calendar.json` (one entry per day; only `status: todo` days are produced automatically).
Days 1-2 were made by Ram, Day 3 was scheduled by hand. Automation starts at Day 4 (Tue 15 Dec 2026).

## Style (fixed, from Ram's two reference videos; do not change unless Ram says so)
- Dark navy background with faint rings and sparkles; chibi white robot (big head, blue-ringed eyes, tapered orange antenna, orange chest dots) whose mouth moves with the audio.
- Navy card panels with small-caps labels and pastel chips; title at the start; bold Poppins captions in a dark pill, revealed word by word, key words in orange.
- Outro: "Simple AI Explainers" end card; last spoken line "Follow for more AI, explained simply."
- Reference implementation: `automation/example-day3/render_day3.py` (Day 3). Copy it and rewrite the scenes (`sc_*`, `SCENES`, `CHUNKS`) for the new topic. Keep robot(), card(), chip(), pill(), captions, background, sparkles and the outro. Render 1080x1920, 30 fps, 2x supersampling.
- Script: ~95 words, 35-40 s spoken. Hook in the first sentence, 5-6 simple ideas, plain words, no jargon without explanation. Same tone as Day 3: "AI is just math wired like a brain. Here's how. ..."

## Voice
ElevenLabs `creative_generate_speech`, model `eleven_v4`, voice "Jessica" voice_id `cgSgspJ2msm6clMCkdW9`. Generate the main script, then a short separate clip "Follow for more AI, explained simply." and splice it after the main audio with a 0.25 s gap (see Day 3: ffmpeg atrim + adelay + amix/concat). Download audio from the elevenlabsusercontent.com URL in the result.
Caption timing: find pauses with `ffmpeg silencedetect`, split words proportionally by length inside each pause-delimited segment.
Mouth animation: RMS envelope of the final audio.

## Build steps (video)
1. Write script; generate audio; assemble final_vo.mp3.
2. Copy render_day3.py, rewrite scenes/captions/timings, set AUDIO and DUR.
3. Render stills at several times and LOOK at them (Read the png): no text overlap, nothing clipped, robot not covered, captions inside the pill, topic title spelled correctly.
4. Render in two halves in parallel to mp4, concat, mux AAC audio. Check duration with ffprobe.
5. QA contact sheet of ~8 frames across the video before publishing.

## Thumbnail
Higgsfield `generate_image` (model auto, 9:16). Prompt in the Day 3 style: glossy 3D cute white ceramic robot with big blue eyes, orange ear cups, glowing orange antenna ball, dark navy background with orange bokeh, huge bold title text at the top (white first line, orange second line), topic-relevant pose. Check the title spelling in the result. The sandbox cannot download Higgsfield images, so use the Higgsfield result's public image URL directly as `thumbnail_url` in the manifest (Windsor fetches it).

## Carousel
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
