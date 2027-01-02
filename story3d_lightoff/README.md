# Scary 3D story: El Silbón 4, Don't turn your light off
25 s, English, no jokes. Same look as `story3d_bonefield`. He only moves when the head lamp is off; in the end the moon shows a shadow with a hat behind the kid.
- `anim.py`: `lampf` says when the lamp is on, objects of Silbón are hidden from the camera in the shadow shot (only the shadow is seen)
- Work in /tmp/w4. Order: `voice.py`, `anim.py p SECONDS...`, `mix.py`, `anim.py r 5` (30 fps), `cap.py fr30 out.mp4`
