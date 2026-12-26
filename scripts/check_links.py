#!/usr/bin/env python3
"""Asks every outside link in the built site if it still works. Writes reports/links.md.
Some government sites turn away automated visits, so a 403 here needs a look in a real browser."""
import re, pathlib, urllib.request, urllib.error, concurrent.futures as cf, html, collections, sys
R=pathlib.Path(__file__).resolve().parent.parent; W=collections.defaultdict(set)
for f in (R/'dist').rglob('*.html'):
    for u in re.findall(r'href="(https?://[^"]+)"',f.read_text(encoding='utf-8')):
        u=html.unescape(u)
        if 'statutes.capitol' in u or 'canonical' in u: continue
        W[u.split('#')[0]].add(str(f.relative_to(R/'dist')))
def ask(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (link check)'}),timeout=25) as r: return u,r.status
    except urllib.error.HTTPError as e: return u,e.code
    except Exception as e: return u,type(e).__name__
with cf.ThreadPoolExecutor(12) as x: res=list(x.map(ask,W))
bad=[(u,s) for u,s in res if s!=200]; (R/'reports').mkdir(exist_ok=True)
(R/'reports/links.md').write_text(f'# Outside links\n\n{len(res)} checked, {len(bad)} need a look.\n\n'+''.join(f'- {s}: {u} (on {sorted(W[u])[0]})\n' for u,s in sorted(bad,key=lambda x:str(x[1]))))
print(len(res),'checked,',len(bad),'need a look. See reports/links.md')
