"""Shared parts: settings, links, the page frame and the building blocks."""
import re, json, html, math, pathlib, datetime, collections, sys
import parse, data
from parse import slugify
ROOT=pathlib.Path(__file__).resolve().parent.parent
CFG=json.load(open(ROOT/'config.json')); NAME=CFG['name']; MAIL=CFG['contact_email']
load=lambda n: json.load(open(ROOT/f'data/{n}.json'))
def nice(d):
    d=datetime.date.fromisoformat(d); return f'{d:%B} {d.day}, {d.year}'
CHECKED=nice(CFG['laws_checked']); READ=nice(CFG['data_checked'])
E=lambda s: html.escape(str(s),quote=True)
def quotes(s):
    """Turns straight quotes into printed ones. Plain text only."""
    s=re.sub(r'(^|(?<=[\s(\[/]))"(?=\S)','“',s); s=re.sub(r'^"(?=\w)','“',s); return s.replace('"','”').replace("'","’")
curl=quotes
def typeset(doc):
    """Printed quotes for every visible word in a page, leaving code, forms and tags alone."""
    out=[];skip=0
    for x in re.split(r'(<[^>]+>)',doc):
        if x.startswith('<'):
            t=re.match(r'<(/?)(script|style|textarea|title)\b',x)
            if t: skip+=-1 if t[1] else 1
            out.append(x)
        elif skip or not re.search('[\'"]|&#x27;|&quot;',x): out.append(x)
        else: out.append(quotes(x.replace('&#x27;',"'").replace('&quot;','"')))
    return ''.join(out)
OPT={'preview':False,'lite':False}; OUT=[None]; PAGES=[]
# ---- guides and where they live
P=parse.pages(); BY={p['slug']:p for p in P}
SHELF=[('get-help','Roads, water and city services',['work-orders','utilities','code-enforcement','permits-land','animals','emergencies']),
('get-help','Home, family and money problems',['housing','family','consumer','assistance','health-care']),
('get-help','Older residents and veterans',['seniors','veterans']),
('get-help','Land, business and records',['oilfield-environment','ranch-rural','small-business','vehicles','vital-records']),
('rights','Seeing what government does',['public-records','open-meetings','free-speech']),
('rights','Police and courts',['police-encounters','courts']),
('rights','School and work',['school-rights','work-rights']),
('rights','Equal access',['disability-rights','language-access']),
('government','How it works',['how-government-works','who-runs-what','check-a-claim']),
('government','How to take part',['voting','run-for-office','organize']),
('money','Your property taxes',['property-taxes','exemptions']),
('money','Where the money goes',['follow-the-money']),
('investigations','Holding officials accountable',['ethics-misconduct','escalate','investigate'])]
SEC={'get-help':('Get help','/get-help/'),'rights':('Know your rights','/rights/'),'government':('Understand government','/government/'),'texas':('Your community','/texas/'),'money':('Follow public money','/money/'),'investigations':('Investigations','/investigations/'),'about':('About','/about/')}
HOME={}
for sec,_,l in SHELF:
    for s in l: HOME[s]=sec
assert set(HOME)==set(BY),set(HOME)^set(BY)
gurl=lambda s: f'/{HOME[s]}/{s}/'
TOOLS={'records-request':('Records request builder','Write a public records request that names what you want.'),'deadline-calculator':('Deadline calculator','Count business days the way Texas law does.'),'exemption-screener':('Exemption screener','See which property tax exemptions to ask about.'),'tax-estimate':('Property tax estimator','Estimate a yearly bill and see what an exemption saves.'),'tax-rate-comparison':('Tax rate comparison','See if a new rate raises or lowers a bill.'),'spending-comparison':('Spending comparison','Compare two governments per resident.'),'fiscal-year':('Fiscal year finder','Find out which budget year a date falls in.'),'calendar':('Civic calendar','See the next deadlines and add them to your calendar.'),'comment-timer':('Comment timer','Practice what you plan to say at a meeting.'),'evidence-log':('Evidence log','Keep facts, dates and records in one table.'),'contact-finder':('Office finder','Look up a county office anywhere in Texas.'),'action-packet':('Action packet','Put your steps, letter, office and contact log in one document.'),'benefits-finder':('Benefits finder','See which programs to ask about and how to apply.'),'worksheets':('Printable worksheets','Checklists and logs to print and carry.')}
OLDTOOL={'letters':'/letters/','jurisdiction-finder':'/get-help/find/','exemption-screen':'/tools/exemption-screener/','candidate-calendar':'/tools/worksheets/#candidate-checklist'}
turl=lambda t: OLDTOOL.get(t) or f'/tools/{t}/'
tname=lambda t: {'letters':'Letters you can send','jurisdiction-finder':'Problem finder','exemption-screen':TOOLS['exemption-screener'][0],'candidate-calendar':'Candidate checklist'}.get(t) or TOOLS[t][0]
def fix(u):
    """Old-style links in the content (public-records.html#x) become new addresses."""
    if u.startswith(('http','mailto:','/','#','tel:')): return u
    f,_,h=u.partition('#'); h='#'+h if h else ''
    if f=='evidence-log': return turl(f)
    s=f[:-5] if f.endswith('.html') else f
    if s in BY: return gurl(s)+h
    if s=='tools': return turl(h[1:]) if h else '/tools/'
    if s=='worksheets': return '/tools/worksheets/'+h
    return {'directory':'/texas/karnes/','law-library':'/library/laws/','about':'/about/'+('#' if 0 else ''),'tip':'/report-a-concern/','questions':'/search/','investigations':'/investigations/'}[s]
def inline(s):
    t=parse.inline(s); return re.sub(r'<a href="([^"]+)"',lambda m:f'<a href="{fix(html.unescape(m[1]))}"',t).replace("'","’")
plain=lambda s: re.sub(r'\s+',' ',re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',s).replace('*','').replace('|',' ')).strip()
A=lambda n,u: f'[{n}]({u})' if u else n
# ---- counties
COUNTIES=load('counties'); CO={c['id']:c for c in COUNTIES}; ENT=load('entities'); OFF=load('offices'); DOCS=load('documents'); CITIES=load('cities')
# links that no longer work are left out; the phone number and address stay
DEAD=set(load('dead-links')['links'])
for _x in OFF: _x['url']='' if _x['url'] in DEAD else _x['url']
for _x in COUNTIES: _x['website']='' if _x['website'] in DEAD else _x['website']
def curlc(c): return f'/texas/all-counties/#{c}' if OPT['lite'] and CO[c]['coverage']=='directory' else f'/texas/{c}/'
GEO={slugify(g['name']):g for g in json.load(open(ROOT/'data/raw/county-shapes.json'))}
PRI=['karnes','bee','atascosa','wilson','goliad','live-oak','dewitt']
def ring(r,f,every=1):
    pts=r[::every] if len(r)>30 else r
    return 'M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in (f(p) for p in pts))+'Z'
allp=[p for g in GEO.values() for r in g['rings'] for p in r]; X0=min(p[0] for p in allp);X1=max(p[0] for p in allp);Y0=min(p[1] for p in allp);Y1=max(p[1] for p in allp)
def simplify(pts,tol):
    if len(pts)<3: return pts
    a,b=pts[0],pts[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); mi,md=0,0
    for i in range(1,len(pts)-1):
        p=pts[i]; d=abs(dy*(p[0]-a[0])-dx*(p[1]-a[1]))/L if L else math.hypot(p[0]-a[0],p[1]-a[1])
        if d>md: mi,md=i,d
    return simplify(pts[:mi+1],tol)[:-1]+simplify(pts[mi:],tol) if md>tol else [a,b]
def srng(r,tol):
    h=len(r)//2; return simplify(r[:h+1],tol)[:-1]+simplify(r[h:],tol)
def texas_map():
    W=760; k=W/(X1-X0); f=lambda p:((p[0]-X0)*k,(p[1]-Y0)*k); H=(Y1-Y0)*k; o=[]
    for c in COUNTIES:
        cl={'comprehensive':'p1','partial':'p2'}.get(c['coverage'],'')
        d=''.join(ring(srng(r,.9),f) for r in GEO[c['id']]['rings'])
        o.append(f'<a href="{curlc(c["id"])}" aria-label="{E(c["name"])} County" tabindex="{0 if cl else -1}"><path class="{cl}" d="{d}"><title>{E(c["name"])} County</title></path></a>')
    return f'<svg class="tx" viewBox="-4 -4 {W+8} {H+8:.0f}" role="group" aria-label="Map of Texas counties. Each county links to its page. A full list follows.">{"".join(o)}</svg>'
def inset(cid):
    me=GEO[cid]; pts=[p for r in me['rings'] for p in r]; a,b,c,d=min(p[0] for p in pts),max(p[0] for p in pts),min(p[1] for p in pts),max(p[1] for p in pts)
    m=max(b-a,d-c)*.62; k=380/((b-a)+2*m); f=lambda p:((p[0]-a+m)*k,(p[1]-c+m)*k); W=380; H=((d-c)+2*m)*k; o='';t=''
    def mid(g):
        r=max(g['rings'],key=len); xs=[f(p) for p in r]; ar=cx=cy=0
        for (x0,y0),(x1,y1) in zip(xs,xs[1:]): z=x0*y1-x1*y0; ar+=z; cx+=(x0+x1)*z; cy+=(y0+y1)*z
        return cx/(3*ar),cy/(3*ar)
    for n in CO[cid]['neighbors']:
        o+=f'<a href="{curlc(n)}" tabindex="-1"><path d="{"".join(ring(srng(r,.35),f) for r in GEO[n]["rings"])}"/></a>'; x,y=mid(GEO[n]); x=min(max(x,34),W-34); y=min(max(y,16),H-8); t+=f'<text x="{x:.0f}" y="{y:.0f}">{E(CO[n]["name"])}</text>'
    x,y=mid(me); return f'<svg class="inset" viewBox="0 0 {W} {H:.0f}" aria-hidden="true">{o}<path class="me" d="{"".join(ring(srng(r,.2),f) for r in me["rings"])}"/>{t}<text class="mt" x="{x:.0f}" y="{y+5:.0f}">{E(CO[cid]["name"])}</text></svg>'
def county_select(id_,label='Your county'):
    return f'<label for="{id_}">{label}</label><select id="{id_}" data-county-select><option value="">Choose a county</option>'+''.join(f'<option value="{c["id"]}">{E(c["name"])}</option>' for c in COUNTIES)+'</select>'
# ---- page frame
def crumbs(tr):
    if not tr: return ''
    return '<nav class="crumb" aria-label="Breadcrumb"><ol>'+''.join(f'<li><a href="{u}">{E(n)}</a></li>' for n,u in tr)+'</ol></nav>'
def head(h,dek='',trail=(),meta=''): return f'<div class="head"><div class="wrap">{crumbs(trail)}<h1>{curl(h)}</h1>'+(f'<p class="dek">{curl(dek)}</p>' if dek else '')+(f'<p class="meta">{meta}</p>' if meta else '')+'</div></div>'
PLATE=curl(NAME)
def page(path,title,desc,body,sec='',scripts=(),trail=(),noindex=False,ld=None,pid='',kind='Page'):
    """path is like /rights/public-records/ . Links in body start with / and are made relative on write."""
    home=path=='/'; nav=''.join(f'<li><a href="{u}"{" aria-current=page" if k==sec else ""}>{n}</a></li>' for k,(n,u) in SEC.items())
    full=NAME if home else f'{title} | {NAME}'; canon=CFG['site_url'].rstrip('/')+path
    j=[{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':CFG['site_url'].rstrip('/')+u} for i,(n,u) in enumerate([('Home','/')]+list(trail)+[(title,path)])]}] if not home else [{'@context':'https://schema.org','@type':'WebSite','name':NAME,'url':canon,'description':desc}]
    if ld: j.append(ld)
    srch=lambda i: f'<form class="find" role="search" data-search action="/search/"><label class="vh" for="{i}">Search the site</label><input id="{i}" type="search" placeholder="Search in plain words" autocomplete="off"><button>Search</button></form>'
    top=f'<div class="wrap name"><p class="plate">{PLATE}</p><div class="tag"><p>{CFG["tagline"]}</p><div class="county">{county_select("mc")}</div></div></div>' if home else f'<div class="wrap top"><a class="plate" href="/">{PLATE}</a>{srch("mq")}</div>'
    doc=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(full)}</title>
<meta name="description" content="{E(desc)}">
<meta name="referrer" content="no-referrer">{'<meta name="robots" content="noindex">' if noindex else ''}
<link rel="canonical" href="{E(canon)}">
<meta property="og:site_name" content="{E(NAME)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{E(canon)}"><meta property="og:image" content="{CFG['site_url'].rstrip('/')}/assets/share.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/libre-caslon-condensed-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<script>document.documentElement.className="js"</script>
{''.join(f'<script defer src="/assets/{s}"></script>' for s in ('site.js',)+tuple(scripts))}
<script type="application/ld+json">{json.dumps(j,ensure_ascii=False).replace('</','<\\/')}</script>
</head>
<body class="{'home' if home else ''}" data-page="{pid}" data-root="@ROOT@"{' data-index="index.html"' if OPT['preview'] else ''}>
<a class="skip" href="#main">Skip to content</a>
<header class="mast">
<div class="util"><div class="wrap"><p>{CFG['descriptor']}</p><ul><li><a href="/tools/">Tools</a></li><li><a href="/letters/">Letters</a></li><li><a href="/get-help/legal-help/">Free legal help</a></li><li><a href="/learn/">Courses</a></li><li><a href="/library/">Documents</a></li><li><a href="/report-a-concern/">Report a concern</a></li></ul></div></div>
{top}
<nav class="nav" aria-label="Main"><div class="wrap"><button class="menu" type="button" aria-expanded="false" aria-controls="mainnav">Menu</button><ul id="mainnav">{nav}</ul></div></nav>
</header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<div class="cols"><div><a class="plate" href="/">{PLATE}</a><p style="max-width:36ch">We help people in Texas understand their government, get public services and use their rights.</p><p class="county" data-county-tools hidden><span data-county-name></span> <button type="button" class="btn line small" data-county-clear>Clear my county</button></p></div>
<div><h2>Use it</h2><ul><li><a href="/get-help/find/">Problem finder</a></li><li><a href="/search/">All questions</a></li><li><a href="/tools/benefits-finder/">Benefits finder</a></li><li><a href="/get-help/oversight/">Who can make them fix it</a></li><li><a href="/tools/">Tools</a></li><li><a href="/letters/">Letters</a></li><li><a href="/get-help/legal-help/">Free legal help</a></li><li><a href="/learn/">Courses</a></li><li><a href="/glossary/">Glossary</a></li></ul></div>
<div><h2>Check it</h2><ul><li><a href="/library/laws/">Every law we cite</a></li><li><a href="/library/">Public documents</a></li><li><a href="/about/verification/">What we have checked</a></li><li><a href="/about/law-watch/">Law watch 2027</a></li><li><a href="/about/corrections/">Corrections</a></li><li><a href="/get-help/other-sites/">Other sites worth using</a></li><li><a href="/research/">Research</a></li></ul></div>
<div><h2>About us</h2><ul><li><a href="/about/">Who we are</a></li><li><a href="/about/standards/">Our standards</a></li><li><a href="/about/privacy/">Privacy</a></li><li><a href="/about/accessibility/">Accessibility</a></li><li><a href="/about/terms/">Terms</a></li><li><a href="/report-a-concern/">Report a concern</a></li></ul></div></div>
<div class="fine"><p><strong>This site is not a substitute for the advice of an attorney.</strong> We are not attorneys, and we cannot tell you what a law means for your case. We link each answer to the law so you can read it yourself. Laws, deadlines and phone numbers can change. <a href="/get-help/legal-help/">Find free legal help</a>.</p><p>{PLATE} is not a government agency, a law firm or an emergency service. In an emergency, call 911. {PLATE} is run by {E(CFG["run_by"])}. Questions and corrections: <a href="mailto:{MAIL}">{MAIL}</a></p></div>
</div></footer>
</body></html>'''
    assert '—' not in doc,(path,doc[doc.index('—')-80:doc.index('—')+40])
    write(path,doc); PAGES.append(dict(path=path,title=title,desc=desc,noindex=noindex,kind=kind))
def write(path,doc):
    depth=path.strip('/').count('/')+1 if path.strip('/') else 0; up='../'*depth or './'
    isfile=path.endswith('.html')
    if isfile: up='../'*(path.count('/')-1) or './'
    if path=='/404.html' and not OPT['preview']: up=CFG['site_url'].split('//')[1].partition('/')[2].strip('/'); up='/'+(up+'/' if up else '')
    def rel(m):
        u=m[2]; p,s,h=u.partition('#')
        if OPT['preview'] and p.endswith('/'): p+='index.html'
        q=up+p.lstrip('/'); return f'{m[1]}="{q}{s}{h}"'
    doc=re.sub(r'\b(href|src|action)="(/[^"/][^"]*|/)"',rel,doc).replace('@ROOT@',up)
    f=OUT[0]/(path.lstrip('/') if isfile else path.strip('/')+'/index.html' if path!='/' else 'index.html'); f.parent.mkdir(parents=True,exist_ok=True); a,b,c=doc.partition('<body'); f.write_text(a+typeset(b+c),encoding='utf-8')
# ---- blocks used in guides
def bars():
    m=max(r[1] for r in data.RATES); tot=sum(r[1] for r in data.RATES)
    rows=''.join(f'<tr><th scope="row">{E(n)}</th><td class="b"><i style="width:{v/m*100:.1f}%"></i></td><td class="n">${v:.4f}</td></tr>' for n,v,_ in data.RATES)
    return f'<figure><table class="bars"><caption class="vh">Tax rates that can apply to a home in Kenedy, in dollars per $100 of taxable value</caption><tbody>{rows}</tbody><tfoot><tr><th scope="row">All together</th><td></td><td class="n">${tot:.4f}</td></tr></tfoot></table><figcaption>Dollars per $100 of taxable value for a home inside the City of Kenedy and Kenedy ISD. Operating and debt rates are added together. Source: rates listed on the <a href="https://karnescad.org/">Karnes County Appraisal District</a> home page, read {CHECKED}. Your bill shows which districts you are in.</figcaption></figure>'
def table(rows,cls='stack',cap=''):
    h=rows[0]; b=''.join('<tr>'+''.join(f'<td data-h="{E(plain(h[i]))}">{inline(c)}</td>' for i,c in enumerate(r))+'</tr>' for r in rows[1:])
    return f'<div class="tbl" role="group" aria-label="Table" tabindex="0"><table class="{cls}">'+(f'<caption>{cap}</caption>' if cap else '')+'<tr>'+''.join(f'<th scope="col">{inline(c)}</th>' for c in h)+f'</tr>{b}</table></div>'
def blocks(lines):
    out=[];i=0
    while i<len(lines):
        l=lines[i].rstrip()
        if not l: i+=1; continue
        def run(pat,strip):
            nonlocal i; r=[]
            while i<len(lines) and re.match(pat,lines[i]): r.append(strip(lines[i])); i+=1
            return r
        if l[0]=='|': r=run(r'\|',lambda x:[c.strip() for c in x.strip().strip('|').split('|')]); out.append(table(r)); continue
        if re.match(r'\d+\. ',l): out.append('<ol class="steps">'+''.join(f'<li>{inline(x)}</li>' for x in run(r'\d+\. ',lambda x:re.sub(r'^\d+\. ','',x)))+'</ol>'); continue
        if l.startswith('- '): out.append('<ul>'+''.join(f'<li>{inline(x)}</li>' for x in run('- ',lambda x:x[2:]))+'</ul>'); continue
        if l.startswith('$ '): out.append('<div class="local" data-local="karnes"><b class="t">In Karnes County</b>'+(bars() if '{{taxbars}}' in l else f'<p>{inline(l[2:])}</p>')+'</div>')
        elif l.startswith('! '): out.append(f'<div class="warn"><b class="t">Watch out</b><p>{inline(l[2:])}</p></div>')
        elif l.startswith('~ '): out.append(f'<div class="words"><b class="t">Words you can use</b><p>{inline(l[2:])}</p><button type="button" class="btn line small" data-copy>Copy</button></div>')
        else: out.append(f'<p>{inline(l)}</p>')
        i+=1
    return '\n'.join(out)
def law(cites,h='h3',about=''):
    return f'<aside class="law" aria-label="{E(curl("Law behind: "+about if about else "Legal sources"))}"><{h}>The law</{h}><ul>'+''.join(f'<li><a href="{E(fix(c["url"]))}">{E(curl(c["label"]))}</a>'+(f'<span>{E(curl(c["gloss"]))}</span>' if c['gloss'] else '')+'</li>' for c in cites)+'</ul></aside>'
J=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')

NOTLAW='<p class="notlaw">We are not attorneys, and this page is not a substitute for the advice of an attorney. The law is linked here so you can read it yourself. <a href="/get-help/legal-help/">Free legal help</a> can explain what it means for you.</p>'
CITEOF={f'/{HOME[s]}/{s}/#{q["id"]}':q['cites'] for s in BY for q in BY[s]['qs']}
def laws_for(links,n=5):
    """The laws behind a problem finder answer, taken from the guide answers it links to."""
    seen=collections.OrderedDict()
    for _,u in links:
        for c in CITEOF.get(fix(u),[]): seen.setdefault(c['label'],[c['label'],c['url'],c['gloss']])
    return list(seen.values())[:n]
AID=json.load(open(ROOT/'data/legal-aid.json')); AIDOF={c:a for a in AID for c in a['counties']}
