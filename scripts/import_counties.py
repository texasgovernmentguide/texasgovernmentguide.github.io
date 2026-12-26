#!/usr/bin/env python3
"""Turns the two saved state directories and the map shapes into data/counties.json,
data/entities.json and data/offices.json. Run it only when you have new raw files.
Officeholder names in the raw files are dropped on purpose: offices last, people change."""
import json, re, pathlib, collections
R=pathlib.Path(__file__).resolve().parent.parent; D=R/'data'
C=json.load(open(D/'raw/comptroller-county-directory.json')); S=json.load(open(D/'raw/sos-county-officials.json')); G=json.load(open(D/'raw/county-shapes.json'))
READ='2026-12-23'
key=lambda s: re.sub(r'[^a-z]','',s.lower())
slug=lambda s: re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
byname={key(g['name']):g for g in G}; F={g['fips']:g for g in G}
def kind_of(suffix,name):
    n=name.lower()
    for pat,k in [(r'groundwater|\bgcd\b|uwcd|\bgwcd\b','groundwater'),(r'navigation|\bport\b','navigation'),(r'\besd\b|emergency serv|rural fire|fire prevention','esd'),(r'hospital|\bhd\b(?!#)|medical district|health','hospital'),(r'management district|\bmmd\b|improvement district|\bid\b|economic dev|\bpid\b','management'),(r'\bmud\b|wcid|fwsd|\bpud\b|\bwsd\b|utility|water supply|water control|municipal water|\bmwa\b|\bwd\b|water district|\bsud\b','utility'),(r'drainage|\bdd\b','drainage'),(r'levee|\blid\b','levee'),(r'river authority','river'),(r'watershed','watershed'),(r'college','college'),(r'road|\brd\b|\brud\b','road')]:
        if suffix not in('00','02','03') and re.search(pat,n): return k
    return TYPE.get(suffix,'other')
TYPE={'00':'county','02':'school','03':'city','04':'utility','05':'utility','06':'groundwater','07':'navigation','08':'drainage','09':'levee','10':'road','11':'hospital','12':'fire','15':'college','20':'water','21':'watershed','22':'water','27':'river','40':'esd'}
def clean(n):
    n=re.sub(r'\s+',' ',n).strip()
    for a,b in [('Consolidated Independent School District','CISD'),('Independent School District','ISD'),('Common School District','CSD'),('Underground Water Conservation District','UWCD'),('Groundwater Conservation District','GCD')]: n=n.replace(a,b)
    return n
def phone(p):
    m=re.search(r'\(?(\d{3})\)?[-. ]*(\d{3})[-. ]*(\d{4})(.*)',p or ''); 
    return f'({m[1]}) {m[2]}-{m[3]}'+(' '+m[4].strip() if m[4].strip() and len(m[4])<14 else '') if m else ''
def web(u):
    u=(u or '').strip()
    if not u or '.' not in u or ' ' in u: return ''
    return u if u.startswith('http') else 'http://'+u
counties=[]; ents={}; names=collections.defaultdict(collections.Counter); offices=[]; warn=[]
sos=collections.defaultdict(list)
for x in S:
    for k in('w','t'): x.setdefault(k,'')
    x.setdefault('p',[])
    if x['c']: sos[key(re.sub(r' County$','',x['c']))].append(x)
for s,c in sorted(C.items()):
    m=re.match(r'(.+?)\s*-?\s*(\d{3})$',c['h']); nm=m[1].strip(); g=byname.get(key(nm)); assert g,nm
    name=g['name']; cid=slug(name); fips=g['fips']; units=[]
    for u in (c['c'] or {}).get('u',[]):
        mm=re.match(r'(\d{3}-\d{3}-(\d{2}))\s+(.+)',u)
        if not mm: warn.append((cid,u)); continue
        i,t,n=mm[1],mm[2],clean(mm[3]); names[i][n]+=1; e=ents.setdefault(i,{'id':i,'type':kind_of(t,n),'counties':[]})
        if cid not in e['counties']: e['counties'].append(cid)
    rec=sos[key(nm)]; W=[x['w'] for x in rec if re.match('https?://',x['w'] or '')]; W+=[web((c['t'] or {}).get('W'))]; hosts=[re.match(r'https?://[^/]+',w)[0] for w in W if w]; good=[h for h in hosts if not re.search('vote|election|tax|cad|harrisvotes|facebook',h)]; site=collections.Counter(good).most_common(1)
    counties.append(dict(id=cid,name=name,slug=cid,state='TX',fips=fips,comptroller_id=m[2],website=site[0][0]+'/' if site else '',neighbors=sorted(slug(F[n]['name']) for n in g['nb']),coverage='directory',verified=READ,tax_notices=c.get('n') or '',sources=['comptroller-directory','sos-officials','census-shapes']))
    def off(kind,title,addr,ph,url,src,upd='',email=''):
        offices.append(dict(id=f'{cid}-{kind}',county=cid,kind=kind,title=title,address=addr,phone=ph,url=url,email=email,source=src,source_updated=upd,verified=READ))
    a=c['c'] or {}; off('appraisal',f'{name} County Appraisal District' if cid not in('potter','randall') else 'Potter-Randall Appraisal District',a.get('addr',''),phone(a.get('P')),web(a.get('W')),'comptroller-directory',a.get('upd',''))
    t=c['t'] or {}; off('tax','Tax assessor-collector',t.get('addr',''),phone(t.get('P')),web(t.get('W')),'comptroller-directory',t.get('upd',''))
    for role,kind,title in [('Voter registration official','voter','Voter registration'),('Early voting clerk','early-voting','Early voting clerk'),('County clerk','clerk','County clerk'),('County judge','judge','County judge'),('Sheriff','sheriff','Sheriff'),('County treasurer','treasurer','County treasurer')]:
        for x in [r for r in rec if r['r']==role][:1]:
            addr='; '.join(re.sub(r'\s+,',',',z) for z in x['a']); tt=title
            if kind in('voter','early-voting') and x['t']: tt=title+(f" ({re.sub('Administrator','administrator',x['t']).lower()})" if key(x['t'])!=key(title) else '')
            off(kind,tt,addr,phone(x['p'][0] if x['p'] else ''),x['w'] or '','sos-officials')
# The state lists have a few addresses filed under the wrong county. Drop any office whose town
# is the main town of a different county and appears nowhere else in its own county.
def town(a):
    m=re.search(r'([A-Z][A-Za-z.\' ]+?),?\s*(?:TX|Texas)?,?\s*(7[5-9]\d{3}|885\d{2})(?:-\d{4})?\s*$',a or ''); return re.sub(r'^.*(?:\d|St|Ave|Rd|Dr|Box|Suite|Ste|Hwy|Blvd|Room|Rm)\.? ','',m[1]).strip().lower() if m else ''
T=collections.defaultdict(collections.Counter)
for o in offices: T[o['county']][town(o['address'])]+=1
main={c:next((t for t,_ in k.most_common() if t),'') for c,k in T.items()}; owner=collections.defaultdict(set)
for c,t in main.items(): owner[t].add(c)
dropped=[]
nb={c['id']:c['neighbors'] for c in counties}
for o in offices:
    t=town(o['address'])
    if o['source']=='sos-officials' and t and T[o['county']][t]==1 and owner.get(t) and o['county'] not in owner[t]: dropped.append(dict(id=o['id'],listed=o['address'],belongs_to=sorted(owner[t]))); o['address']=''; o['phone']=''; o['flag']='The state directory lists an address in another county, so we left it out.'
json.dump(dropped,open(D/'verification-gaps.json','w'),indent=1)
print('dropped',[(d['id'],d['listed'][-40:]) for d in dropped])
for i,e in ents.items(): e['name']=sorted(names[i].items(),key=lambda z:(-z[1],-len(z[0])))[0][0]; e['aka']=[n for n in names[i] if n!=e['name']]; e['source']='comptroller-directory'; e['verified']=READ
# the seven priority counties: offices read on each county's own site
P=json.load(open(D/'priority-offices.json'))
for cid,lst in P.items():
    if cid.startswith('_'): continue
    ov={k:v for k,v in lst.items() if k!='site'}
    for kind,(title,addr,ph,url) in ov.items():
        o=next((o for o in offices if o['id']==f'{cid}-{kind}'),None)
        new=dict(id=f'{cid}-{kind}',county=cid,kind=kind,title=title,address=addr,phone=ph,url=url,email='',source='county-site',source_updated='',verified=READ)
        if o: o.update(new)
        else: offices.append(new)
    c=next(c for c in counties if c['id']==cid); c['website']=lst['site']; c['coverage']='comprehensive' if cid=='karnes' else 'partial'; c['sources'].append('county-site')
for n,o in [('counties',counties),('entities',sorted(ents.values(),key=lambda e:e['id'])),('offices',offices)]: json.dump(o,open(D/f'{n}.json','w'),indent=1,ensure_ascii=False)
print(len(counties),'counties',len(ents),'entities',len(offices),'offices; shared by 2+ counties:',sum(len(e['counties'])>1 for e in ents.values())); print(collections.Counter(e['type'] for e in ents.values())); print('unparsed units',warn[:8],len(warn))
print('no phone',collections.Counter(o['kind'] for o in offices if not o['phone'])); print([e['name'] for e in ents.values() if e['type']=='other'][:20])
