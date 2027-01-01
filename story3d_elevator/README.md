# 3D story: Your elevator is taking the stairs
31 s, loops (the last line leads back into the first). One fast male voice for everybody (`am_fenrir`, speed 1.22, pitch 1.08).
- `lw.py` elevator with legs, endless stairs, landing, stairwell, shaft, cabin, gas, groceries (needs `base.py`, `hw.py`); `anim.py` shots; `voice.py` + `tts.py`, `mix.py`, `cap.py`
- Set-up: `story3d/setup.sh /tmp/s`, copy these files to /tmp/s and work there. Order: `voice.py`, `anim.py p SECONDS...` (previews in `f/`), `mix.py`, `anim.py r 5` (576x1024, 15 fps, about 1 hour on 2 cores), `cap.py fr out.mp4`
