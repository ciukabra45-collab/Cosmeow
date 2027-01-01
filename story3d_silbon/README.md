# Scary 3D story: El Silbón, the Whistler
33 s, English, loops. Based on the old folk legend of the plains of Venezuela and Colombia (own character design): when the whistle sounds close he is far away, when it sounds far away he is next to you.
- `zw.py` Silbón, night plains, boy's room with a real window, grandma's doorway, outside wall, lights (needs `base.py`, `hw.py`); `anim.py` shots; `voice.py` (`am_fenrir`, speed 1.13, pitch .95) + `tts.py`; `mix.py` whistle, bones, wind, drone; `cap.py`
- Set-up: `story3d/setup.sh /tmp/w`, copy these files there. Order: `voice.py`, `anim.py p SECONDS...`, `mix.py`, `anim.py r 6` (576x1024, real 30 fps, about 2.5 hours on 2 cores), `cap.py fr30 out.mp4`. 15 fps looked shaky to the user, so this one is 30 fps with no fast trembling
