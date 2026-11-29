#!/usr/bin/env python3
"""Writes preview.html: the README as GitHub renders it, in a light and a dark profile box.

Run from the repository root:  python tools/preview.py
It sends README.md to GitHub's Markdown API through the gh CLI, so the HTML is GitHub's own.
preview.html is for looking at only; it is not part of the profile.
"""
import base64
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# mode=markdown is how a README file is rendered (mode=gfm is for comments and turns line breaks into <br>).
body = subprocess.run(
    ["gh", "api", "markdown", "-f", "mode=markdown", "-F", "text=@README.md"],
    cwd=ROOT, capture_output=True, check=True,
).stdout.decode("utf-8")


def inline(match: re.Match) -> str:
    """Embed each local SVG so the preview is one self-contained file."""
    data = base64.b64encode((ROOT / match.group(1)).read_bytes()).decode("ascii")
    return f'src="data:image/svg+xml;base64,{data}"'


body = re.sub(r'src="(assets/[^"]+\.svg)"', inline, body)

CSS = """
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;font-size:16px;line-height:1.5}
.page{padding:24px 16px}
.light{background:#fff;color:#1f2328}
.dark{background:#0d1117;color:#f0f6fc}
.box{max-width:896px;margin:0 auto;padding:24px;border:1px solid;border-radius:6px}
.light .box{border-color:#d1d9e0}
.dark .box{border-color:#3d444d}
.name{font:12px ui-monospace,SFMono-Regular,Menlo,monospace;margin:0 0 16px;opacity:.7}
.md p,.md ul{margin:0 0 16px}
.md ul{padding-left:2em}
.md li+li{margin-top:.25em}
.md img{max-width:100%;height:auto;border-style:none}
.md sub{font-size:75%;line-height:0;position:relative;bottom:-.25em;vertical-align:baseline}
.light a{color:#0969da}
.dark a{color:#4493f8}
.md a{text-decoration:none}
@media (max-width:767px){.page{padding:16px 0}.box{padding:16px;border-left:0;border-right:0;border-radius:0}}
"""

page = lambda mode: (
    f'<div class="page {mode}"><div class="box"><p class="name">Lunecid / README.md ({mode})</p>'
    f'<div class="md">{body}</div></div></div>'
)
html = (
    '<!doctype html><html lang="ko"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1">'
    f"<title>Profile README preview</title><style>{CSS}</style></head><body>"
    f'{page("dark")}{page("light")}</body></html>'
)
(ROOT / "preview.html").write_text(html, encoding="utf-8", newline="\n")
print("wrote", ROOT / "preview.html", len(html), "bytes")
