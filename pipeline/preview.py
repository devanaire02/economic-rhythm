#!/usr/bin/env python3
"""Preview edited notes without downloading any data.

    python3 pipeline/preview.py [out.html]      (default: /tmp/economic-rhythm-preview.html)

Repacks pipeline/content.py onto the current data.json and writes a standalone copy of the
page with that data inside. data.json itself is not changed: the daily build does that.
Check the result with:  node tests/check.cjs <out.html>
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from pack import pack

out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/economic-rhythm-preview.html'
d = json.load(open(os.path.join(ROOT, 'data.json'), encoding='utf-8'))
d.update(pack(d['months']))
js = json.dumps(d, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/')
page = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
css, link = os.path.join(ROOT, 'fonts.css'), '<link rel="stylesheet" href="fonts.css">'
if link in page and os.path.exists(css): page = page.replace(link, '<style>\n' + open(css, encoding='utf-8').read() + '\n</style>', 1)
tag = '<script id="snap" type="application/json">'
a = page.index(tag) + len(tag); b = page.index('</script>', a)
open(out, 'w', encoding='utf-8').write(page[:a] + js + page[b:])
print('Preview written:', out)
