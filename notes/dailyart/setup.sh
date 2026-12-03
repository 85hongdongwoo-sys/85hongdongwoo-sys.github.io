#!/bin/bash
# Recreates the Daily art pipeline in a fresh session: /home/claude/{vid,pbn,pbnm2,xmas/fonts}
set -e
S=$(cd "$(dirname "$0")" && pwd)
mkdir -p /home/claude/vid/src3 /home/claude/pbn /home/claude/pbnm2 /home/claude/xmas/fonts /home/claude/kokoro
cp -n $S/vid/* /home/claude/vid/ ; cp -n $S/pbn/* /home/claude/pbn/ ; cp -n $S/pbnm2/* /home/claude/pbnm2/ ; cp -n $S/fonts/* /home/claude/xmas/fonts/
[ -f /home/claude/vid/music5.wav ] || ffmpeg -y -loglevel error -i /home/claude/vid/music5.mp3 -ar 44100 -ac 2 /home/claude/vid/music5.wav
pip install --break-system-packages -q kokoro-onnx soundfile scikit-image scikit-learn opencv-python-headless scipy pillow numpy
cd /home/claude/kokoro
[ -f kokoro-v1.0.onnx ] || curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -f voices-v1.0.bin ] || curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
echo "pipeline ready in /home/claude/vid"
