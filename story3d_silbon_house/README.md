# Funny-scary 3D story: El Silbón 5, He walked into your house
24 s, English. Same look as `story3d_bonefield`, inside a house: he bangs his head on the door frame, chases the kid, gets the lamp in the face, rides a skateboard into the kitchen, stands up with a pot on his head... and gives back the kid's hat.
- `bw.py`: also hall, front door, lamp, skateboard, kitchen, pots; the kid's hat (`K.cap`) can be taken off; `anim.py`: `at`, `run`, `hands`, `potc` move Silbón
- Work in /tmp/w5. Order: `voice.py`, `anim.py p SECONDS...`, `mix.py`, `anim.py r 5` (30 fps), `cap.py fr30 out.mp4`
