#!/bin/bash
# Tools for the 3D stories: story3d/setup.sh WORKDIR  (Blender, voices)
set -e
mkdir -p "$1"; cd "$1"
python3 -c "import bpy,onnxruntime,skia,scipy" 2>/dev/null || pip install --break-system-packages -q bpy onnxruntime skia-python scipy numpy
which espeak-ng >/dev/null || apt-get install -y -q espeak-ng >/dev/null || (apt-get update -q >/dev/null && apt-get install -y -q espeak-ng >/dev/null)
[ -d node_modules/kokoro-js ] || { npm init -y >/dev/null; npm i --ignore-scripts kokoro-q8-shards kokoro-js >/dev/null 2>&1; }
cat node_modules/kokoro-q8-shards/kokoro-q8.part*.bin > k.onnx
[ -f kk/kokoro_onnx/config.json ] || { pip download --no-deps -q -d kkw kokoro-onnx; mkdir -p kk; (cd kk && python3 -m zipfile -e ../kkw/kokoro_onnx-*.whl .); }
mkdir -p f fr; python3 -c "import onnxruntime as o; o.InferenceSession('k.onnx',providers=['CPUExecutionProvider']); print('ready')"
