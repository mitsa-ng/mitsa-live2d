#!/bin/sh
cd /Users/mac/Movies/L2D && exec uv run -q --no-project --no-config --no-build --exclude-newer P7D --python 3.12 --with pillow==13.0.0 --with numpy==2.5.5 python -I "$@"
