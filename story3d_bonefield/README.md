# Scary 3D story: El Silbón 3, He can hear you
26 s, English. Darker, more detailed look that the user asked for (bone field at night, wrinkled Whistler with long hair, blocky kid in a yellow raincoat, counter and noise meter on screen). All our own designs.
- `bw.py` noisy bump materials (`npr`), many thin strands (`strands`), Silbón, bones and skulls, field, kid, night light; `anim.py` shots; `cap.py` captions, counter, noise meter, cards; `mix.py` sound
- Set-up: `story3d/setup.sh /tmp/w3`, copy these files there. Order: `voice.py`, `anim.py p SECONDS...`, `mix.py`, `anim.py r 5` (30 fps, about 2 hours), `cap.py fr30 out.mp4`
