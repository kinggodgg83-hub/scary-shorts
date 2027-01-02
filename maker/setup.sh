#!/bin/bash
# Usage: maker/setup.sh <blocky|realistic> <workdir>. Copies a style's scripts out and fetches the voice model.
set -e
here="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$2"; cp "$here/$1"/* "$2/"; cd "$2"
pip install --break-system-packages -q kokoro-onnx praat-parselmouth soundfile scipy opencv-python-headless pillow
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
curl -fsSL -o kokoro.onnx $B/kokoro-v1.0.onnx; curl -fsSL -o voices.bin $B/voices-v1.0.bin
if [ "$1" = blocky ]; then npm init -y >/dev/null; npm i three@0.160; python3 -c "import playwright" || pip install --break-system-packages -q playwright; fi
