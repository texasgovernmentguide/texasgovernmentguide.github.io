#!/usr/bin/env python3
"""Checks the data, the guides and the built site. Run after build.py. Exits with 1 if something is broken.
It cannot tell you if a law is read correctly. A person has to do that."""
import json, re, sys, pathlib, datetime, collections
R=pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0,str(R/'builder')); sys.dont_write_bytecode=True
ERR=[];WARN=[]
load=lambda n: json.load(open(R/f'data/{n}.json'))
def check(v,s,at):
    t=s.get('type'); T={'string':str,'array':list,'object':dict,'null':type(None)}
    if t and not any(isinstance(v,T[x]) for x in([t] if isinstance(t,str) else t)): ERR.append(f'{at}: wrong type'); return
    if 'enum' in s and v not in s['enum']: ERR.append(f'{at}: "{v}" is not an allowed value')
    if isinstance(v,str):
        if 'pattern' in s and not re.search(s['pattern'],v): ERR.append(f'{at}: "{v[:60]}" has the wrong format')
        if len(v)<s.get('minLength',0): ERR.append(f'{at}: too short')
        if s.get('pattern','').startswith(r'^\d{4}-\d{2}-\d{2}$'):
            try: datetime.date.fromisoformat(v)
            except ValueError: ERR.append(f'{at}: "{v}" is not a real date')
    if isinstance(v,list):
        if len(v)<s.get('minItems',0): ERR.append(f'{at}: needs at least {s["minItems"]}')
        for i,x in enumerate(v):
            if 'items' in s: check(x,s['items'],f'{at}[{x.get("id",i) if isinstance(x,dict) else i}]')
    if isinstance(v,dict):
        for k in s.get('required',[]):
            if k not in v: ERR.append(f'{at}: missing {k}')
        for k,p in s.get('properties',{}).items():
            if k in v: check(v[k],p,f'{at}.{k}')
DB={}
for f in sorted((R/'schemas').glob('*.schema.json')):
    n=f.name.split('.')[0]; DB[n]=load(n); check(DB[n],json.load(open(f)),n); ids=[x['id'] for x in DB[n] if 'id' in x]
    ERR+= [f'{n}: duplicate id {i}' for i,c in collections.Counter(ids).items() if c>1]
C={c['id'] for c in DB['counties']}; today=datetime.date.today()
if len(C)!=254: ERR.append(f'counties: {len(C)} records, expected 254')
for c in DB['counties']:
    for n in c['neighbors']:
        if n not in C or c['id'] not in next(x for x in DB['counties'] if x['id']==n)['neighbors']: ERR.append(f'counties: {c["id"]} and {n} do not agree that they touch')
for n in('entities',):
    for e in DB[n]: ERR+=[f'{n}: {e["id"]} lists unknown county {x}' for x in e['counties'] if x not in C]
for n in('offices','documents','cities'): ERR+=[f'{n}: unknown county {x["county"]}' for x in DB[n] if x['county'] not in C]
for h in DB['officeholders']:
    if h['county'] not in C: ERR.append(f'officeholders: unknown county {h["county"]}')
    if bool(h['name'])==(h['basis']=='open'): ERR.append(f'officeholders: {h["id"]} has a name it should not have, or is missing one')
cov=collections.Counter(x for a in DB['legal-aid'] for x in a['counties']); ERR+=[f'legal-aid: {x} is covered {cov[x]} times' for x in C if cov[x]!=1]
def age(d): return (today-datetime.date.fromisoformat(d)).days
cfg=json.load(open(R/'config.json'))
if age(cfg['next_review'])>0: WARN.append(f'The review date {cfg["next_review"]} has passed. Check the laws and offices again.')
for k in('laws_checked','data_checked','names_checked'):
    if age(cfg[k])>200: WARN.append(f'{k} is {age(cfg[k])} days old.')
old=[o['id'] for o in DB['offices'] if o.get('source_updated') and re.match(r'\d\d/\d\d/\d{4}',o['source_updated']) and int(o['source_updated'][-4:])<=today.year-4]
if old: WARN.append(f'{len(old)} office listings were last updated by the state four or more years ago. First few: {", ".join(old[:8])}')
WARN.append(f'{sum(not o["phone"] for o in DB["offices"])} offices have no phone number. {sum(not c["website"] for c in DB["counties"])} counties have no confirmed website.')
# guides: every answer needs a source, and strong claims get flagged for a person to read
import parse
P=parse.pages(); seen=set()
for p in P:
    for k in('title','dek','nav'):
        if not p.get(k): ERR.append(f'{p["slug"]}: missing {k}')
    for q in p['qs']:
        a=(p['slug'],q['id']); ERR+=[f'duplicate answer {a}'] if a in seen else []; seen.add(a)
        body=q['short']+' '+' '.join(q['lines'])
        if re.search(r'\$[\d,]+|\b\d+ (business |calendar |school )?days|percent',body) and not any(c['kind'] in('tx','us','tac','const','case','rule') for c in q['cites']): WARN.append(f'Has a number but no law cited: {p["slug"]}#{q["id"]}')
PR=load('problems'); nodes={o['to'] for s in PR['steps'].values() for o in s['o']}|{x['to'] for x in PR['problems']}
ERR+=[f'problems: {x} does not exist' for x in nodes if x not in PR['steps'] and x not in PR['results']]
# built site: links, anchors, titles
S=R/'dist'
if S.exists():
    H={}; T=collections.defaultdict(list); n=0
    for f in S.rglob('*.html'):
        t=f.read_text(encoding='utf-8'); H[f.resolve()]=(t,set(re.findall(r'\bid="([^"]+)"',t)))
        if 'http-equiv="refresh"' not in t: T[re.search('<title>(.*?)</title>',t)[1]].append(f.name)
        if len(re.findall('<h1',t))!=1 and 'http-equiv="refresh"' not in t: ERR.append(f'{f.relative_to(S)}: needs exactly one h1')
    ERR+=[f'{f.relative_to(S.resolve())}: printed quotes inside a tag' for f,(t,_) in H.items() if re.search(r'<[a-z][^<>]*=[“”]',re.sub(r'<(script|style)\b.*?</\1>','',t,flags=re.S))]
    ERR+=[f'Same title on {len(v)} pages: {k}' for k,v in T.items() if len(v)>1]
    for f,(t,_) in H.items():
        if f.name=='404.html': continue
        for u in set(re.findall(r'(?:href|src)="([^"]*)"',t)):
            if re.match(r'https?:|mailto:|tel:|data:',u): continue
            n+=1; u,_,h=u.partition('#'); g=f if not u else (f.parent/u).resolve(); g=g/'index.html' if g.is_dir() else g
            if not g.exists(): ERR.append(f'{f.relative_to(S.resolve())}: broken link {u}')
            elif h and g in H and h not in H[g][1] and not re.match('q=',h) and not ('get-help/find' in str(g)) : ERR.append(f'{f.relative_to(S.resolve())}: no #{h} on {u or "this page"}')
    print(f'{len(H)} files, {n} internal links checked')
print('\n'.join('ERROR '+e for e in ERR[:60])); print('\n'.join('CHECK '+w for w in WARN))
rep=R/'reports'; rep.mkdir(exist_ok=True)
(rep/'maintenance.md').write_text(f'# Maintenance report\n\nMade on {today}. {len(ERR)} errors, {len(WARN)} things for a person to look at.\n\n'+''.join(f'- **Error:** {e}\n' for e in ERR)+''.join(f'- {w}\n' for w in WARN))
print(f'{len(ERR)} errors, {len(WARN)} notes. Report: reports/maintenance.md'); sys.exit(bool(ERR))
