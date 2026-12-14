# Beep Boop daily production playbook

Series: short vertical AI-explainer videos (1080x1920, ~35-40 s) for @beep_boop_explains / Ram's YouTube channel.
Calendar: `automation/calendar.json` (one entry per day; only `status: todo` days are produced automatically).
Days 1-2 were made by Ram, Day 3 was scheduled by hand. Automation starts at Day 4 (Tue 15 Dec 2026).

## Style (fixed; 12 Dec 2026 on Ram's request: ALL new videos use the hand-drawn whiteboard style, WITH the robot mascot explaining)
Ram's reference: `automation/reference/whiteboard-style-reference.mp4` ("Claude vs ChatGPT", 1080x1920). WATCH IT (extract stills with ffmpeg) before the first build of a session. Rules:
- Dotted cream paper (#FBFAF6, faint grey dots every 40 px). No navy panels, no photos. Everything looks hand-sketched: wobbly black outlines (double stroke), grey diagonal-hatch fills, yellow (#F2B01C) marker-hatch banners with grey folded ribbon tails.
- A tall virtual page that the camera scrolls down as new things are drawn; the last scene zooms out so the whole page is visible. Elements are drawn on (left-to-right wipe) in step with the voice; icons pop in.
- Title banner first (CAPS, Kalam Bold), a short subtitle in Patrick Hand with one *keyword* in bold with a yellow marker underline. Then 4-5 simple visual beats (speech bubbles, icon boxes, cards with a yellow header ribbon and orange bullets, arrows), then a punchline line (e.g. "Pick by the JOB, not the hype.") and the end text "Simple AI Explainers / Follow for more AI, explained simply."
- THE ROBOT EXPLAINS every video: Ram's chibi white robot (round head, big blue-ringed eyes, orange antenna ball, orange chest dots), drawn sketchy in the same ink style, stands bottom-left on screen the whole time (built into the renderer; `"robot": true` is the default). It waves at the start and end, blinks, bobs, and its mouth moves with the voice-over loudness (taken from the audio automatically). Never remove it.
- The taped paper note (Patrick Hand, auto-wrapped, max 2-3 lines of ~28 characters) sits to the right of the robot like its speech and shows the spoken sentence; it swaps for every sentence. Keep all page drawing between screen y 120 and 1480 so neither the robot nor the note covers it (the zoom-out at the end must also fit in that band).
- Fonts live in `automation/fonts/` (Patrick Hand, Kalam). Renderer: `automation/whiteboard/render_whiteboard.py` (read its docstring; `example_spec.json` is a working sample). Build a `spec.json` per topic: elements (banner, text, bubble, card, icon, arrow, check, circle) with `at`/`dur` timings synced to the voice-over, a camera path, captions. Render 1080x1920, 30 fps, about 1 min per 10 s of video on 2 cores.
- Test with `--stills t1,t2,...` first and LOOK at the PNGs (Read them): no overlaps, nothing clipped or behind the caption note, spelling right; then render the full mp4 once. The old navy-style renderer (`example-day3/`) is kept only for Days 1-3 and must NOT be used for new videos.
- Script: ~95 words, 35-40 s spoken. Hook in the first sentence, 5-6 simple ideas, plain words. Tone: "AI is just math wired like a brain. Here's how. ..."

## Voice
ElevenLabs `creative_generate_speech`, model `eleven_v4`, voice "Jessica" voice_id `cgSgspJ2msm6clMCkdW9`. Generate the main script, then a short separate clip "Follow for more AI, explained simply." and splice it after the main audio with a 0.25 s gap (see Day 3: ffmpeg atrim + adelay + amix/concat). Download audio from the elevenlabsusercontent.com URL in the result.
Timing (also drives when the robot talks): find pauses with `ffmpeg silencedetect` (or the ElevenLabs timestamps) to get the start/end of each spoken sentence; use them for the caption notes (`captions`) and for each element's `at` (draw an element as its sentence starts). The robot's mouth is animated automatically from the audio.

## Build steps (video)
1. Write script; generate audio; assemble final_vo.mp3.
2. Write spec.json for the whiteboard renderer (see Style), set `audio` to final_vo.mp3 and `duration` to audio length + 0.6 s.
3. `python3 automation/whiteboard/render_whiteboard.py spec.json stills.mp4 --stills ...` at ~8 times across the video and LOOK at them (Read the png): no overlap, nothing clipped or hidden by the caption note, spelling right. Fix and repeat.
4. Render the full video: `python3 automation/whiteboard/render_whiteboard.py spec.json "<Title> Explained.mp4"` (muxes the AAC audio). Check duration with ffprobe.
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
