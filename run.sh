#!/bin/sh
# 파이썬 3.12 이상, Pillow, fonttools. 글꼴에 필요한 글자만 넣어 두 번 짓는다.
set -e
cd "$(dirname "$0")"
PY="uv run -q --no-project --python 3.12 --with pillow --with fonttools --with brotli python"
[ -f static/night.woff2 ] || touch static/night.woff2
$PY build.py "$@"
$PY - <<'P'
import subprocess, sys
from pathlib import Path
t = "".join(p.read_text() for p in Path("dist").rglob("*.html")) + Path("static/app.js").read_text()
subprocess.run([sys.executable, "-m", "fontTools.subset", "static/DoHyeon-Regular.ttf", "--text=" + "".join(sorted({c for c in t if " " <= c <= "힣" and c.isprintable()})), "--flavor=woff2", "--no-hinting", "--output-file=static/night.woff2"], check=True)
P
cp static/night.woff2 dist/
