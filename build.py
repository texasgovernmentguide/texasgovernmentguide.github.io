#!/usr/bin/env python3
"""Builds the site. Needs only Python 3.
  python3 build.py            writes the site to dist/
  python3 build.py --preview  writes a copy you can open by double-clicking dist-preview/index.html
  --out FOLDER  another folder    --lite  puts the 247 directory counties on one page"""
import sys, json, shutil, pathlib, re, collections
ROOT=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(ROOT/'builder')); sys.dont_write_bytecode=True
import core
from core import *
a=sys.argv[1:]; core.OPT['preview']='--preview' in a; core.OPT['lite']='--lite' in a
OUTDIR=pathlib.Path(a[a.index('--out')+1]) if '--out' in a else ROOT/('dist-preview' if core.OPT['preview'] else 'dist')
core.OUT[0]=OUTDIR
import pages_main as M, pages_more as X, pages_new as W
if OUTDIR.exists():
    for f in OUTDIR.iterdir():
        if f.name in('.git','CNAME'): continue
        shutil.rmtree(f) if f.is_dir() else f.unlink()
AS=OUTDIR/'assets'; AS.mkdir(parents=True)
for f in (ROOT/'static').iterdir(): (shutil.copytree if f.is_dir() else shutil.copy)(f,AS/f.name)
M.home(); M.hubs(); M.guides(); M.texas(); M.finder(); M.search(); X.tools(); X.letters(); X.learn(); X.glossary(); nlaw=X.laws(); X.library(); X.write_policy(); X.concern(); X.legal_help(); X.investigations(); W.oversight(); W.packet(); W.benefits(); W.outside(); nw=W.lawwatch(); MAP,HASH=X.redirects()
page('/404.html','Page not found','We could not find that page.',head('We could not find that page.','The link may be old or mistyped.')+'<div class="wrap pad" style="padding-top:0"><p class="row"><a class="btn" href="/">Front page</a> <a class="btn line" href="/search/">Search</a> <a class="btn line" href="/get-help/find/">Problem finder</a></p></div>',noindex=True)
# data for the browser
PR=json.load(open(ROOT/'data/problems.json')); R=PR['results']
for i,r in R.items():
    if W.WATCH.get(i): r['watch']=W.WATCH[i]
for r in R.values(): r['law']=laws_for(r['links']); r['links']=[[t,fix(u)] for t,u in r['links']]
deep=lambda o: {k:(v if k in('to','id','letter','office','k','watch') else deep(v)) for k,v in o.items()} if isinstance(o,dict) else [deep(x) for x in o] if isinstance(o,list) else o if o.startswith(('/','http')) else curl(o)
PR=deep(PR)
R=PR['results']; PR['letters']={l['id']:curl(l['name']) for l in data.LETTERS}; PR['watch']=W.oversight_data(); W.assets(AS,curl)
(AS/'problems.js').write_text('window.TPB_PROBLEMS='+J(PR)+';')
cj={}
for c in COUNTIES:
    nm=lambda k: next((quotes(h['name']) for h in [M.HOLD[c['id']].get(k) or (M.HOLD[c['id']].get('both-clerks') if k=='clerk' else None)] if h and h['basis']!='open'),'')
    d={'n':c['name'],'a':AIDOF[c['id']]['id'],'o':{o['kind']:[curl(o['title']),o['phone'],curl(o['address']),o['url'],nm(o['kind'])] for o in M.offs[c['id']]}}
    ct=[[x['city'],x['phone'],x['url']] for x in CITIES if x['county']==c['id']]
    if ct: d['c']=ct
    d['g']=[e['name'] for e in M.ents[c['id']] if e['type'] in('city','school','hospital','groundwater')]
    cj[c['id']]=d
(AS/'counties.js').write_text('window.TPB_CO='+J(cj)+';')
(AS/'data.js').write_text('window.TPB_PRESETS='+J(data.PRESETS)+';')
I=[]
add=lambda t,q,a,u,p='',b='',c='': I.append({k:v for k,v in dict(t=t,q=curl(q),a=curl(a),u=u,p=curl(p),b=curl(b),c=c).items() if v})
def leaves(t): return [(t,R[t])] if t in R else [x for o in PR['steps'][t]['o'] for x in leaves(o['to'])]
for p in PR['problems']: add('Next step',p['l'],'Answer a question or two to find the right office and your first step.',f'/get-help/find/#{p["id"]}','Problem finder',p['k']+' '+' '.join(r['t']+' '+r['x'] for _,r in leaves(p['to'])))
for p in P:
    add('Guide',p['nav'],plain(p['dek']),gurl(p['slug']),SEC[HOME[p['slug']]][0],plain(p['title']))
    for q in p['qs']: add('Answer',plain(q['q']),plain(q['short']),f"{gurl(p['slug'])}#{q['id']}",p['nav'],plain(' '.join(re.sub(r'^[$!~\-] ','',l) for l in q['lines'] if 'taxbars' not in l)),'; '.join(c['label'] for c in q['cites']))
for l in data.LETTERS: add('Letter',l['name'],data.META[l['id']][0],f'/letters/{l["id"]}/','Letters',l['subject']+' '+l['tip'])
for k,(n,d) in TOOLS.items(): add('Tool',n,d,turl(k),'Tools')
add('Guide','Free legal help','Find the legal aid office for your county and other free legal help in Texas.','/get-help/legal-help/','Get help','lawyer attorney legal aid TRLA free lawyer cannot afford a lawyer pro bono Lone Star Legal Aid Legal Aid of NorthWest Texas')
for g_ in W.AG: add('Office',g_['name'],plain(g_['for']),W.OV+'#'+g_['id'],'Who can make them fix it',plain(g_['file']+' '+' '.join(g_['cannot'])))
for r_ in W.BEN: add('Program',r_[2],r_[3],'/tools/benefits-finder/','Benefits finder',r_[4])
add('Page','Other sites worth using','Outside sites for legal forms, benefits, records, elections and public money.','/get-help/other-sites/','Get help','211 TexasLawHelp MuckRock FOIA Ballotpedia Texas Tribune Open States OpenTheBooks USA.gov Texas.gov')
for h in [h for x in M.HOLD.values() for h in x.values() if h['name'] and h['basis'] in('canvass','county')]: add('Person',quotes(h['name']),h['title']+', '+CO[h['county']]['name']+' County, from January 1, 2027.',M.curlc(h['county'])+('' if '#' in M.curlc(h['county']) else '#precincts' if '-' in h['office'] and h['office'][-1].isdigit() else '#'+{'both-clerks':'clerk'}.get(h['office'],h['office'])),'County offices')
add('Tool','Problem finder','Answer a question or two and find the right office.','/get-help/find/','Tools')
for c in M.COURSES: add('Course',c['title'],c['sum'],f'/learn/{c["slug"]}/','Courses',c['goal'])
for t,d,s in X.GLOSS: add('Glossary',t,d,f'/glossary/#{slugify(t)}')
for c in COUNTIES: add('County',c['name']+' County','Offices, phone numbers and governments in '+c['name']+' County.',M.curlc(c['id']),M.COV[c['coverage']])
for e in ENT:
    if e['type'] in('city','school','groundwater','hospital','river','college') or any(c in M.PRI for c in e['counties']):
        if e['type']!='county': add('Place',e['name'],'In '+', '.join(CO[c]['name'] for c in e['counties'][:4])+(' County.' if len(e['counties'])==1 else ' counties.'),M.curlc(e['counties'][0])+('' if '#' in M.curlc(e['counties'][0]) else '#governments'),dict(M.TY)[e['type']])
for d in DOCS: add('Document',d['title'],f"{d['entity']}. {d['type']}.",d['url'],d['entity'])
for p in PAGES:
    if p['kind'] in('Policy','Form') : add('Page',p['title'],p['desc'],p['path'],'About')
(AS/'search-index.js').write_text('window.TPB_INDEX='+J(I)+';')
if core.OPT['lite']: (AS/'site.js').write_text('window.TPB_LITE='+J(M.PRI)+';\n'+(AS/'site.js').read_text())
# calendar file
def ics():
    L=['BEGIN:VCALENDAR','VERSION:2.0',f'PRODID:-//{NAME}//Civic dates//EN','CALSCALE:GREGORIAN']
    for a_,b_,c_,d_,e_,u_ in M.DATES:
        nx=(datetime.date.fromisoformat(b_)+datetime.timedelta(1)).strftime('%Y%m%d')
        L+=['BEGIN:VEVENT',f'UID:{a_}-{slugify(d_)[:30]}@the-peoples-business','DTSTAMP:20261223T000000Z',f'DTSTART;VALUE=DATE:{a_.replace("-","")}',f'DTEND;VALUE=DATE:{nx}',f'SUMMARY:{d_}','DESCRIPTION:'+e_.replace(',','\\,'),f'URL:{CFG["site_url"].rstrip("/")}{fix(u_)}','BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+d_,'TRIGGER:-P7D','END:VALARM','END:VEVENT']
    return '\r\n'.join(L+['END:VCALENDAR',''])
(AS/'civic-dates.ics').write_text(ics(),newline='')
base=CFG['site_url'].rstrip('/')
(OUTDIR/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{base}{p["path"]}</loc><lastmod>{CFG["data_checked"]}</lastmod></url>' for p in PAGES if not p['noindex'])+'</urlset>\n')
(OUTDIR/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n'); (OUTDIR/'.nojekyll').write_text('')
json.dump(dict(pages=PAGES,redirects=MAP,hashes=HASH,laws=nlaw,answers=sum(len(p['qs']) for p in P)),open(ROOT/'data/.build.json','w'),indent=1)
k=collections.Counter(p['kind'] for p in PAGES); print(len(PAGES),'pages:',dict(k)); print(sum(len(p['qs']) for p in P),'answers,',nlaw,'sources,',len(I),'search entries,',len(MAP),'redirects ->',OUTDIR)

# Small pages for the old web address. Each one sends the reader to the same page on the new site.
if '--old-site' in a:
    O=ROOT/'old-site'; shutil.rmtree(O,ignore_errors=True); O.mkdir(); N=CFG['site_url'].rstrip('/')
    for f in ['index.html','404.html']+sorted(MAP):
        t='' if f in('index.html','404.html') else f
        (O/f).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>We moved</title><meta name="robots" content="noindex"><link rel="canonical" href="{N}/{t}"><script>location.replace("{N}/{t}"+location.hash)</script><meta http-equiv="refresh" content="1;url={N}/{t}"></head><body><p>This site is now {E(NAME)}. <a href="{N}/{t}">Go to the new page</a></p></body></html>',encoding='utf-8')
    print(len(MAP)+2,'forwarding pages -> old-site/')
