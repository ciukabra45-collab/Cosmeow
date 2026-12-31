# 3D story: Your suitcase is checking you in
31 s. One man tells everything fast, almost without pauses (`am_fenrir`, speed 1.22, pitch 1.08). The user asked for this voice style on 2026-12-31.
- `sw.py` airport, x-ray, bedroom, plane, baggage claim, suitcases, people (needs `base.py`, `hw.py`); `anim.py` shots; `voice.py` + `tts.py`, `mix.py`, `cap.py`
- Work in /tmp/s, set-up as in `story3d/README.md`. Order: `voice.py`, `anim.py p SECONDS...`, `anim.py r 5` (576x1024, about 1 h 30 min on 2 cores), `mix.py`, `cap.py fr out.mp4`
