"""Render ASSEMBLY.md (and its step images) to an A4 PDF with headless Chrome.

    uv run --with markdown python make_guide_pdf.py

Writes line-spooler-assembly-guide.pdf beside this script. Each step starts
on a new page so its picture and instructions stay together.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'ASSEMBLY.md'
OUTPUT = ROOT / 'line-spooler-assembly-guide.pdf'
CHROME_CANDIDATES = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    'google-chrome', 'chromium', 'chromium-browser',
]

CSS = """
@page { size: A4; margin: 14mm 15mm 16mm 15mm;
        @bottom-center { content: counter(page); } }
html { font-family: -apple-system, 'Helvetica Neue', Helvetica, Arial, sans-serif;
       font-size: 10.2pt; line-height: 1.42; color: #1d2733; }
h1 { font-size: 22pt; color: #20344d; margin: 0 0 4mm; }
h2 { font-size: 15pt; color: #20344d; border-bottom: 2px solid #20344d; padding-bottom: 1.5mm;
     margin: 6mm 0 3mm; break-before: page; }
h1 + p + p + h2, h2.keep { break-before: auto; }
h3 { font-size: 13pt; color: #20344d; margin: 0 0 2.5mm; break-before: page; }
h2 + h3 { break-before: auto; }
img { display: block; max-width: 100%; max-height: 150mm; margin: 2mm auto 3mm;
      border: 1px solid #dde2e8; border-radius: 3px; }
p { margin: 1.6mm 0; }
ul, ol { margin: 1.5mm 0 1.5mm 5mm; padding-left: 4mm; }
li { margin: 0.8mm 0; }
table { border-collapse: collapse; width: 100%; margin: 3mm 0; font-size: 9.4pt; break-inside: avoid; }
th, td { border: 1px solid #c9d1db; padding: 1.6mm 2.2mm; text-align: left; vertical-align: top; }
th { background: #eef2f6; color: #20344d; }
tr:nth-child(even) td { background: #fafbfc; }
code { font-family: Menlo, Consolas, monospace; font-size: 8.8pt; background: #eef2f6;
       padding: 0.2mm 1mm; border-radius: 2px; }
blockquote { margin: 3mm 0; padding: 2mm 4mm; border-left: 4px solid #e4572e; background: #fff6f2; }
blockquote p { margin: 0.5mm 0; }
a { color: #1f5fa8; text-decoration: none; }
.cover-note { color: #4a5a6e; }
"""


def chrome() -> str:
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
        try:
            subprocess.run([c, '--version'], capture_output=True, check=True)
            return c
        except (OSError, subprocess.CalledProcessError):
            continue
    raise SystemExit('Chrome or Chromium is needed to print the PDF')


LIST_ITEM = re.compile(r'^(\s*)([-*]|\d+\.)\s')


def normalise(text: str) -> str:
    """GitHub-flavoured list habits that Python-Markdown reads differently:
    a list straight after a paragraph line, and 3-space nested items."""
    out = []
    for line in text.splitlines():
        m = LIST_ITEM.match(line)
        if m:
            indent = len(m.group(1))
            if indent:
                line = ' ' * (4 * ((indent + 1) // 3)) + line.lstrip()
            prev = out[-1] if out else ''
            if prev.strip() and not LIST_ITEM.match(prev) and not prev.startswith((' ', '|', '>')):
                out.append('')
        out.append(line)
    return '\n'.join(out) + '\n'


def build_html() -> str:
    text = normalise(SOURCE.read_text())
    body = markdown.markdown(text, extensions=['tables', 'sane_lists'])
    body = body.replace('<h2>Storage</h2>', '<h2 class="keep">Storage</h2>')
    return (f'<!doctype html><html><head><meta charset="utf-8"><base href="{ROOT.as_uri()}/">'
            f'<title>Line spooler: assembly guide</title><style>{CSS}</style></head>'
            f'<body>{body}</body></html>')


def main():
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / 'guide.html'
        page.write_text(build_html())
        subprocess.run([chrome(), '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                        '--allow-file-access-from-files', f'--print-to-pdf={OUTPUT}', page.as_uri()],
                       check=True, capture_output=True)
    print(OUTPUT)


if __name__ == '__main__':
    sys.exit(main())
