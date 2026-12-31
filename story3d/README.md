# 3D stories (Blender)
"Who turns off the fridge light?": 46 s story with voices. Render takes about 2.5 hours on 2 cores.
- `world.py` characters (boy, penguin Norman, mum), kitchen, fridge, lights; `anim.py` shots and movement
- `tts.py`, `voice.py` voices and timing (`tl.json`); `mix.py` music and sounds; `cap.py FRAMES OUT.mp4` captions and final file
- Work in /tmp/w. Needs: `pip install bpy onnxruntime`, `apt install espeak-ng`, `npm i --ignore-scripts kokoro-q8-shards kokoro-js` (join the shards into `k.onnx`), config.json from the kokoro-onnx wheel in `kk/`
- Order: `voice.py`, `anim.py p SECONDS...` (previews in `f/`), `anim.py r 5`, `mix.py`, `cap.py fr out.mp4`
