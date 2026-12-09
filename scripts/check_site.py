from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
source = (root / "index.html").read_text(encoding="utf-8")
errors = []
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.main = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            if a["id"] in self.ids:
                errors.append("Duplicate ID: " + a["id"])
            self.ids.add(a["id"])
        if tag == "main":
            self.main += 1
        for key in ("src", "href"):
            if a.get(key):
                self.links.append(a[key])
        if tag == "img":
            for key in ("alt", "width", "height"):
                if key not in a:
                    errors.append("Image missing " + key + ": " + a.get("src", ""))
        if a.get("target") == "_blank" and "noopener" not in a.get("rel", "").split():
            errors.append("Unsafe external link: " + a.get("href", ""))
page = Page()
page.feed(source)
if page.main != 1:
    errors.append("Expected exactly one main landmark")
for value in page.links + re.findall(r"url\(\s*['\"]?([^'\")]+)", source):
    u = urlsplit(value)
    if u.scheme or u.netloc:
        continue
    if u.path and not (root / unquote(u.path).lstrip("/")).exists():
        errors.append("Missing local asset: " + value)
    if not u.path and u.fragment and u.fragment not in page.ids:
        errors.append("Missing anchor: " + value)
blocks = re.findall(r'<script\s+type="application/ld\+json">([\s\S]*?)</script>', source)
if not blocks:
    errors.append("Missing structured data")
for block in blocks:
    try:
        json.loads(block)
    except ValueError as exc:
        errors.append("Invalid JSON-LD: " + str(exc))
try:
    ET.parse(root / "sitemap.xml")
except (OSError, ET.ParseError) as exc:
    errors.append("Invalid sitemap: " + str(exc))
if errors:
    raise SystemExit("\n".join(errors))
print("Website checks passed")
