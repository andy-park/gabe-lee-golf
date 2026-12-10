#!/usr/bin/env python3
"""Stage only public website files for Cloudflare Workers."""
from pathlib import Path
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(root / "scripts/check_site.py")], check=True)
out = root / "_site"
if out.exists():
    shutil.rmtree(out)
out.mkdir()
for name in ("index.html", "robots.txt", "sitemap.xml"):
    shutil.copy2(root / name, out / name)
shutil.copytree(root / "images", out / "images")
print("Static assets staged:", out)
