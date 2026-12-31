# 3D story: Your house is at the bus stop
37 s, voices, original characters. Render about 1 h 45 min on 2 cores (648x1152, 5 samples, 15 fps, then captions at 1080x1920).
- `base.py` shared 3D helpers and people (from story3d/world.py), `hw.py` house, street, bus, beach, empty plot, people, light
- `anim.py` shots; `voice.py` + `tts.py` voices and timing; `mix.py` music and sounds; `cap.py` captions and final file
- Set-up is the same as in `story3d/README.md`. Work in /tmp/w. Order: `voice.py`, `anim.py p SECONDS...` (previews in `f/`), `anim.py r 5`, `mix.py`, `cap.py fr out.mp4`
- Child voice: `af_heart` with pitch 1.15. Do not use a male voice pitched up (`am_puck` 1.30): it sounded strange
