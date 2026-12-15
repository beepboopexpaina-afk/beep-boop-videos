# Reel-motion renderer

Style used for every Beep Boop video from 15 Dec 2026 (see `automation/PLAYBOOK.md`).

- `engine.py`  frame renderer (colour-block scenes, kinetic headlines, transitions, robot, caption pill, outro). Helpers for hero art: `router`, `phone`, `cloud`, `glyph`, `arcs`, `sinewave`, `packet`, `popgroup`, `shadow`, `circle`, `pline`, `rr`.
- `run.py`     `python3 -I run.py <video.py> stills t1,t2,...` writes `sheet.png` + stills next to video.py; `python3 -I run.py <video.py> make "<Title> Explained.mp4"` renders (2 workers, about 40 s) and muxes the audio.
- `examples/`  working video modules (hero art per scene is plain cairo code). Copy one, change `CONFIG` + the hero functions. Put the final voice-over (with the voiced outro line) next to it as `voice.wav`.

Needs: `pip install --break-system-packages cairocffi pillow numpy opencv-python-headless` (+ `qrcode` for the QR example) and the Poppins font (system or `carousel-tool/fonts`).
