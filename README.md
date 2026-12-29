# Cosmeow
Foot-tapping rhythm videos (1080x1920, 30 fps, about 1 minute).

- `chart.py`: tempo, steps, holds and slides
- `music.py`: original music, synthesized from the chart
- `plush.py`: fluffy characters (kitten, mouse, puppy) and drawing helpers used by draw.py
- `draw.py`: world, characters, captions. `python3 draw.py still 1 41 85` draws test frames at those beats
- `build.sh NAME`: renders `out/NAME.mp4`
- `publish.sh FILE`: puts the video on the `video` branch and prints a public link
- `EPISODES.md`: what has been made so far

Font: Titan One (SIL Open Font License), saved as `l.ttf`.
