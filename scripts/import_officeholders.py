#!/usr/bin/env python3
"""Makes data/officeholders.json, the list of who holds county office from January 1, 2027.
How a name gets in:
  canvass   the county's official canvass report for November 3, 2026
  county    the county's own website, for people elected in 2024
  ballot    the only candidate for the office on the state's certified ballot (2026, or 2024 for offices not up in 2026)
  reported  more than one person ran, and a named news outlet reported the winner from an unofficial count
  open      more than one person ran and we have not confirmed the winner. No name is stored.
The state's own officeholder directory is not used for names. It still listed sheriffs who left office in 2024."""
import json,re,pathlib,collections
D=pathlib.Path(__file__).resolve().parent.parent/'data'; load=lambda n: json.load(open(D/n))
READ='2026-12-26'; B26='https://www.sos.texas.gov/sites/default/files/form-library/documents/2026-ballot-cert.pdf'; B24='https://www.sos.texas.gov/sites/default/files/form-library/documents/2024-ballot-certification.pdf'
key=lambda s: re.sub(r'[^a-z]','',s.lower()); C={key(c['name']):c['id'] for c in load('counties.json')}
# The state directory is used only to copy how a person writes their own name, such as "KP George".
CASE={}
for x in load('raw/sos-county-officials.json'):
    if x.get('n'): CASE.setdefault(key(x['n']),x['n'])
def word(w):
    if '"' in w or '(' in w: return re.sub(r"[A-Z][A-Z'.]*",lambda m: word(m[0]),w)
    if re.fullmatch(r'(II|III|IV|V)[.,]?',w): return w.strip('.,')
    if re.fullmatch(r'(JR|SR)\.?,?',w): return w[:2].capitalize()+'.'
    if '.' in w[:-1] or re.fullmatch(r'[A-Z]\.?',w) or re.fullmatch(r'[B-DF-HJ-NP-TV-XZ]{2}|AJ|EJ|OJ|KP|LJ',w): return w
    if '-' in w: return '-'.join(word(z) for z in w.split('-'))
    if w.startswith('MC') and len(w)>3: return 'Mc'+w[2:].capitalize()
    if re.match(r"[OD]'[A-Z]{2}",w): return w[:2]+w[2:].capitalize()
    return w.capitalize()
def nm(s):
    s=re.sub(r"'([A-Z]{3,})'",r'"\1"',re.sub(r'\s+',' ',s.replace('“','"').replace('”','"')).strip())
    if key(s) in CASE and re.search('[a-z]',CASE[key(s)]): return re.sub(r',\s*(Jr|Sr)',r' \1',CASE[key(s)])
    return re.sub(r'\s*,\s*(?=(Jr|Sr|II|IV))',' ',' '.join(word(w) for w in s.split())).replace(' ,','').strip(' ,')
def kind(o):
    o=re.sub(r'\s*\(unexpired term\)','',o,flags=re.I).upper()
    if o=='COUNTY JUDGE': return ['judge']
    if o in('DISTRICT AND COUNTY CLERK','COUNTY AND DISTRICT CLERK','COUNTY CLERK/DISTRICT CLERK'): return ['both-clerks']
    if o=='SHERIFF/COUNTY TAX ASSESSOR-COLLECTOR': return ['sheriff','tax']
    return {'COUNTY CLERK':['clerk'],'DISTRICT CLERK':['district-clerk'],'COUNTY TREASURER':['treasurer'],'SHERIFF':['sheriff'],'COUNTY TAX ASSESSOR-COLLECTOR':['tax'],'COUNTY ATTORNEY':['county-attorney']}.get(o) or (['district-attorney'] if re.match(r'(CRIMINAL )?DISTRICT ATTORNEY',o) else [])
TITLE={'judge':'County judge','clerk':'County clerk','both-clerks':'District and county clerk','district-clerk':'District clerk','treasurer':'County treasurer','sheriff':'Sheriff','tax':'Tax assessor-collector','county-attorney':'County attorney','district-attorney':'District attorney'}
def title(k,o): 
    o=o.upper()
    if k=='district-attorney':
        m=re.search(r'(\d+)(ST|ND|RD|TH) JUDICIAL',o); return f'District attorney, {m[1]}{m[2].lower()} District' if m else ('Criminal district attorney' if o.startswith('CRIMINAL') else 'District attorney')
    return TITLE[k]
R=collections.OrderedDict()
for yr,f in((2024,'raw/sos-2024-ballot.json'),(2026,'raw/sos-2026-ballot.json')):
    G=collections.OrderedDict()
    for c,o,n,p in load(f):
        if key(c) not in C: continue
        for k in kind(o): G.setdefault((C[key(c)],k),{}).setdefault(o,[]); n in G[(C[key(c)],k)][o] or G[(C[key(c)],k)][o].append(n)
    for (c,k),os in G.items():
        if k=='district-attorney' and len(os)>1: continue   # two district attorneys share the county; leave for a person to sort out
        o,ns=list(os.items())[-1]; un='unexpired' in o.lower()
        if yr==2024 and un: continue                          # that term ended December 31, 2026
        R[(c,k)]=dict(county=c,office=k,title=title(k,o),name=nm(ns[0]) if len(ns)==1 else '',elected=yr,unexpired=un,basis='ballot' if len(ns)==1 else 'open',source=B26 if yr==2026 else B24)
P=load('priority-officeholders.json')
for c,k,n,who,u in P['_reported']:
    k2=k if (c,k) in R else 'both-clerks'; assert R[(c,k2)]['basis']=='open',(c,k); R[(c,k2)].update(name=n,basis='reported',source=u,outlet=who)
num={'1':'1','2':'2','3':'3','4':'4'}
for c,v in P.items():
    if c.startswith('_'): continue
    for x in v['people']:
        k,n,y=x[:3]; ex=x[3] if len(x)>3 else ''; T=None
        if ' ' in k: a,i=k.split(); T=('Commissioner' if a=='commissioner' else 'Justice of the peace')+f', Precinct {i}'; k=f'{a}-{i}'
        if (c,'both-clerks') in R and k=='clerk': k='both-clerks'
        old=R.get((c,k))
        if old and old['name'] and key(old['name'])[-5:]!=key(n)[-5:]: print('CHECK',c,k,old['name'],'vs',n)
        R[(c,k)]=dict(county=c,office=k,title=T or (old or {}).get('title') or TITLE[k],name=n,elected=y,unexpired=ex=='unexpired',basis='ballot' if ex=='ballot' else 'canvass' if y==2026 else 'county',source=B24 if ex=='ballot' else v['canvass'] if y==2026 else v['roster'])
out=[]
for (c,k),r in R.items():
    r=dict(id=f'{c}-{k}',**r); r['start']='2027-01-01' if r['elected']==2026 and not r['unexpired'] else '2025-01-01' if r['elected']==2024 else ''; r['verified']=READ; out.append(r)
out.sort(key=lambda r:r['id']); json.dump(out,open(D/'officeholders.json','w'),indent=1,ensure_ascii=False)
n=collections.Counter(r['basis'] for r in out); print(len(out),dict(n),'counties',len({r['county'] for r in out})); print('open',collections.Counter(r['office'] for r in out if r['basis']=='open'))
