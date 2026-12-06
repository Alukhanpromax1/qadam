"""Build index.html: inline the content, a Twemoji SVG for every emoji used, and the list of voice clips.

Run from the repository root:
    npm install          # brings @twemoji/svg into node_modules
    pip install emoji
    python3 src/build.py
"""
import json
import os
import re

import emoji

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tpl = open(os.path.join(ROOT, "src", "index.template.html"), encoding="utf8").read()
content = json.load(open(os.path.join(ROOT, "src", "content.json"), encoding="utf8"))
tw_dir = os.path.join(ROOT, "node_modules", "@twemoji", "svg")

# every emoji in the content and in the template's script
text = json.dumps(content, ensure_ascii=False) + tpl
found = []
for m in emoji.emoji_list(text):
    if m["emoji"] not in found:
        found.append(m["emoji"])


def tw_file(e):
    cps = [f"{ord(c):x}" for c in e]
    for name in ("-".join(c for c in cps if c != "fe0f"), "-".join(cps)):
        p = os.path.join(tw_dir, name + ".svg")
        if os.path.exists(p):
            return p
    return None


icons, missing = {}, []
for e in found:
    p = tw_file(e)
    if not p:
        missing.append(e)
        continue
    svg = re.sub(r"\s+", " ", open(p, encoding="utf8").read().strip())
    icons[e] = re.sub(r"<\?xml[^>]*>", "", svg).strip()

audio_dir = os.path.join(ROOT, "audio", "kk")
audio_keys = sorted(os.path.splitext(f)[0] for f in os.listdir(audio_dir) if f.endswith(".mp3"))


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


out = tpl.replace("__CONTENT__", js(content)).replace("__ICONS__", js(icons)).replace("__AUDIO__", js(audio_keys))
open(os.path.join(ROOT, "index.html"), "w", encoding="utf8").write(out)
print("emoji:", len(found), "icons:", len(icons), "missing:", missing, "audio:", len(audio_keys), "size:", len(out.encode()) // 1024, "KB")
