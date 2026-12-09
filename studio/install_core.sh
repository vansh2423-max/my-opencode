#!/usr/bin/env bash
# Tier A core editing engine — everything the assistant drives directly.
# Ubuntu/Debian (this workspace). Re-run anytime to rebuild the studio.
set -e
sudo apt-get update -qq
sudo apt-get install -y ffmpeg imagemagick sox fonts-inter fonts-montserrat fonts-liberation
pip3 install -r "$(dirname "$0")/requirements.txt"
ffmpeg -version | head -1
python3 -c "import moviepy, PIL; print('moviepy', moviepy.__version__, '| Pillow', PIL.__version__)"
echo "Core studio ready. Proof render: python3 studio/render_demo.py"
