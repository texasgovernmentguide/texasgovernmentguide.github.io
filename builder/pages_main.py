"""Front page, section pages, guides, counties, search and the problem finder."""
from core import *
PROB=load('problems'); LET={x['id']:x for x in data.LETTERS}
DOMAINS={'A':'Government literacy','B':'Rights literacy','C':'Getting services','D':'Benefits','E':'Public money','F':'Taking part','G':'Accountability','H':'Checking evidence'}
def notes():
    N={};cur=None
    for l in (ROOT/'content/guide-notes.txt').read_text().splitlines():
        if not l or l[0]=='#': continue
        m=re.match(r'(goal|who|bring|due|stuck|domain): (.*)',l)
        if m: N[cur][m[1]]=[x.strip() for x in m[2].split('|')] if m[1] in('bring','due') else m[2]
        else: cur=l.strip(); N[cur]={}
    assert set(N)==set(BY),set(N)^set(BY); return N
NOTES=notes()
DATES=[("2027-01-13","2027-02-12","January 13 to February 12","File to run for local office","City council, school board and most special districts vote on May 1. Filing closes at 5 p.m. on February 12.","run-for-office.html"),
("2027-01-31","2027-02-01","February 1","Pay your property tax","The usual deadline is January 31. In 2027 that is a Sunday, so it moves to Monday.","property-taxes.html#i-cant-pay-the-bill"),
("2027-04-01","2027-04-01","April 1","Register to vote for May 1","The county must have your form by this date.","voting.html#how-do-i-register"),
("2027-04-19","2027-04-27","April 19 to 27","Vote early in person","Requests for a mail ballot must arrive by April 20.","voting.html#can-i-vote-by-mail"),
("2027-04-30","2027-04-30","April 30","File for a homestead exemption","This is also the deadline for farm and ranch land.","exemptions.html#how-do-i-file-and-when"),
("2027-05-01","2027-05-01","May 1","Vote in local elections","Polls are open from 7 a.m. to 7 p.m.","voting.html#when-are-the-next-elections"),
("2027-05-15","2027-05-17","May 17","Protest your property value","The usual deadline is May 15, which is a Saturday in 2027. If your notice came late, you have 30 days from the day you got it.","property-taxes.html#how-do-i-protest-my-value"),
("2027-08-01","2027-09-30","August and September","Speak on budgets and tax rates","Most cities, counties and schools hold hearings now.","open-meetings.html#what-extra-notice-do-i-get-before-a-budget-or-tax-vote")]
def dates_table(n=5,js=True): return '<table class="dates">'+''.join(f'<tr{f" data-until={b}" if js else ""}><td>{E(c)}</td><td><a href="{fix(u)}"><strong>{E(d)}</strong></a><br>{E(e)}</td></tr>' for a,b,c,d,e,u in DATES[:n if not js else None])+'</table>'
def qlink(s,i):
    q=next(q for q in BY[s]['qs'] if q['id']==i); return f'<a href="{gurl(s)}#{i}">{inline(q["q"])}</a>'
def home():
    prob=''.join(f'<li><a href="/get-help/find/#{p["id"]}">{E(curl(p["l"]))}</a></li>' for p in PROB['problems'])
    pop=[('public-records','do-they-get-ten-days-to-hand-over-the-records'),('police-encounters','what-should-i-do-when-i-am-pulled-over'),('housing','can-my-landlord-lock-me-out-or-shut-off-my-utilities'),('open-meetings','can-they-stop-me-because-i-criticize-them'),('free-speech','can-i-record-the-police'),('work-rights','i-wasnt-paid-what-do-i-do'),('disability-rights','how-do-i-ask-for-an-accommodation'),('code-enforcement','can-an-inspector-come-into-my-yard-or-house')]
    idx=[('rights','Know your rights','/rights/','Records, meetings, police, courts, schools and work.',['public-records','open-meetings','free-speech','police-encounters','courts','disability-rights']),('get-help','Get help','/get-help/','City services, housing, bills, health care and land.',['work-orders','utilities','housing','assistance','veterans','emergencies']),('government','Understand government','/government/','Who does what, and how to vote or run.',['how-government-works','who-runs-what','voting','run-for-office','organize','check-a-claim']),('money','Follow public money','/money/','Taxes, budgets, contracts and audits.',['property-taxes','exemptions','follow-the-money'])]
    ix=''.join(f'<div><h3><a href="{u}">{n}</a></h3><p>{d}</p><ul>'+''.join(f'<li><a href="{gurl(s)}">{E(BY[s]["nav"])}</a></li>' for s in l)+(f'<li><a href="/library/">Budgets and audits by county</a></li><li><a href="/tools/tax-estimate/">Property tax estimator</a></li><li><a href="/learn/read-a-budget/">Course: reading a budget</a></li>' if k=='money' else '')+'</ul></div>' for k,n,u,d,l in idx)
    near=''.join(f'<li><a href="{curlc(c)}">{E(CO[c]["name"])} County</a></li>' for c in PRI)
    nq=sum(len(p['qs']) for p in P)
    b=f'''<div class="wrap ask"><div><h1>What do you need help with?</h1>
<form class="big" role="search" data-search action="/search/"><label class="vh" for="hq">Search the site</label><input id="hq" type="search" placeholder="Try: fix a pothole" autocomplete="off"><button>Search</button></form>
<p class="hint">Use your own words. We cannot see what you search for.</p>
<ul class="problems">{prob}</ul></div>
<div class="creed"><blockquote><p>The people insist on remaining informed so that they may retain control over the instruments they have created.</p></blockquote>
<cite>Texas Government Code, <a href="https://statutes.capitol.texas.gov/?tab=1&amp;code=GV&amp;chapter=GV.552&amp;artSec=552.001">Section 552.001</a></cite>
<p class="after">That sentence is state law. It opens the act that lets you see public records. This site turns laws like it into plain answers, letters you can send and offices you can call.</p>
<h2>Deadlines are coming up.</h2>{dates_table(4)}<p class="after" style="margin-top:4px"><a href="/tools/calendar/">Add these to your calendar</a></p></div></div>
<section class="band"><div class="wrap three"><div><h3><a href="/tools/action-packet/">Make an action packet</a></h3><p>Get your steps, the right office, the law, a letter and a contact log in one document you can print.</p></div><div><h3><a href="/tools/benefits-finder/">See what help you may qualify for</a></h3><p>Check what fits you. We list programs for food, bills, health care, taxes and veterans, and tell you how to apply.</p></div><div><h3><a href="/get-help/oversight/">Find who can make them fix it</a></h3><p>See what each complaint office can do, what it cannot do and where to go if it says no.</p></div></div></section>
<section class="band tint"><div class="wrap mapband"><div><h2 class="big-h">Find the offices that serve your county.</h2><p class="lede">All 254 Texas counties have a page with key offices, addresses and the governments that can tax you there. We have checked seven South Texas counties more closely so far.</p>
<div class="county" style="margin-bottom:22px">{county_select('hc','County')}</div>
<ul class="key"><li class="k1">Full local coverage: Karnes</li><li class="k2">Partial coverage: Bee, Atascosa, Wilson, Goliad, Live Oak and DeWitt</li><li>Key offices and taxing governments only</li></ul><p style="margin-top:16px"><a href="/texas/">See the list of counties</a></p></div><div>{texas_map()}</div></div></section>
<section class="band"><div class="wrap"><h2 class="big-h">Read a guide before you make the call.</h2><p class="lede">We answer {nq} common questions in plain language. Each answer links to the law behind it.</p><div class="index">{ix}</div></div></section>
<section class="band"><div class="wrap two"><div><h2 class="sec-h">Many people do not know they have these rights.</h2><ul class="list">{''.join(f"<li>{qlink(*x)}</li>" for x in pop)}</ul></div>
<div><h2 class="sec-h">You can read a county budget tonight.</h2><p>We keep a list of budgets, audits, tax notices and meeting pages that counties have posted. Each one links to the official copy. If yours is missing, we show you how to ask for it.</p><p><a class="btn" href="/library/">Open the document library</a></p>
<h2 class="sec-h" style="margin-top:44px">Eight short courses teach the basics.</h2><p>Each course takes about an hour and ends with something you can use, such as a finished records request or a three-minute comment. You do not need an account.</p><p><a class="btn" href="/learn/">See the courses</a></p></div></div></section>
<section class="band"><div class="wrap two"><div><h2 class="sec-h">We check records before we report.</h2><p>We also look into concerns about how local government is run. We ask the people involved for their side, and we publish what the records show. We have not published an investigation yet.</p><p class="row"><a class="btn line" href="/investigations/">How we investigate</a> <a class="btn line" href="/report-a-concern/">Report a concern</a></p></div>
<div><h2 class="sec-h">Anyone can hold us to our own rules.</h2><p>We are independent and do not back candidates or parties. We post our standards, our corrections and a list of what we have not checked yet.</p><p class="row"><a class="btn line" href="/about/standards/">Our standards</a> <a class="btn line" href="/about/verification/">What we have checked</a></p></div></div></section>'''
    page('/',NAME,'Plain answers about government in Texas. Find the right office, know your rights, follow public money and use free letters and tools.',b,pid='home',kind='Front page')
HUB={'get-help':('Find out who can fix it and what to do first.','These guides cover the problems people bring to a city hall or a county office. If you do not know where to start, use the problem finder.'),
'rights':('You have rights when you deal with the government.','Each guide says what an official has to do, what you can refuse and what to do if they go too far.'),
'government':('Learn who makes each decision and how to take part.','Most people in Texas live under five or more governments. These guides explain what each one does and how to have a say.'),
'money':('You can see how your government raises and spends money.','Start with your own tax bill. Then look at the budget, the audit and the payments.')}
def shelf(sec): return ''.join(f'<h2 class="sec-h" style="margin:34px 0 16px">{t}</h2>'+''.join(f'''<section class="shelf"><div><h2><a href="{gurl(s)}">{E(BY[s]['nav'])}</a></h2></div><div><p style="margin:0;max-width:66ch">{inline(BY[s]['dek'])}</p><ul>'''+''.join(f'<li><a href="{gurl(s)}#{q["id"]}">{inline(q["q"])}</a></li>' for q in BY[s]['qs'][:8])+(f'<li><a href="{gurl(s)}"><strong>All {len(BY[s]["qs"])} answers</strong></a></li>' if len(BY[s]['qs'])>8 else '')+'</ul></div></section>' for s in l) for k,t,l in SHELF if k==sec)
def hubs():
    for k,(h,d) in HUB.items():
        n,u=SEC[k]; ex=''
        if k=='get-help': ex='<p class="row" style="margin:0"><a class="btn" href="/get-help/find/">Open the problem finder</a> <a class="btn line" href="/tools/benefits-finder/">See what help you may qualify for</a> <a class="btn line" href="/get-help/oversight/">Find who can make them fix it</a> <a class="btn line" href="/letters/">Find a letter</a></p>'
        if k=='money':
            c=collections.Counter(x['county'] for x in DOCS)
            ex='<div class="two" style="margin-bottom:10px"><div><h2 class="sec-h">Read the papers.</h2><p>We list official budgets, audits, tax notices and bid results for these counties.</p><ul class="list">'+''.join(f'<li><a href="/library/#{x}">{E(CO[x]["name"])} County</a> <span class="tag2">{c[x]} documents</span></li>' for x in PRI)+'</ul></div><div><h2 class="sec-h">Do the math.</h2><ul class="list">'+''.join(f'<li><a href="{turl(t)}">{TOOLS[t][0]}</a><p>{TOOLS[t][1]}</p></li>' for t in('tax-estimate','tax-rate-comparison','exemption-screener','spending-comparison','fiscal-year'))+'</ul><p style="margin-top:14px"><a href="https://texas.gov/PropertyTaxes">Look up every proposed rate for your address</a> on the state property tax site.</p></div></div>'
        page(u,n,d,head(h,d)+f'<div class="wrap pad" style="padding-top:0">{ex}{shelf(k)}</div>',k,kind='Section')
def facts(s):
    n=NOTES[s]; li=lambda a:'<ul>'+''.join(f'<li>{E(curl(x))}</li>' for x in a)+'</ul>'
    d=lambda t,b:f'<div><h2>{t}</h2>{b}</div>'
    return f'<div class="facts"><div class="goal"><p>{E(curl(n["goal"]))}</p></div>'+d('Who decides',f'<p>{E(curl(n["who"]))}</p>')+d('What to have ready',li(n['bring']))+(d('Deadlines to know',li(n['due'])) if n['due']!=['None'] else '')+d('If you get stuck',f'<p>{E(curl(n["stuck"]))}</p>')+'</div>'
def guides():
    for p in P:
        s=p['slug']; sec=HOME[s]; n,u=SEC[sec]
        qs=''.join(f'''<section class="qa" id="{q['id']}"><h2>{inline(q['q'])}</h2><div class="body"><p class="short">{inline(q['short'])}</p>
{blocks(q['lines'])}
<p class="share"><a href="#{q['id']}">Copy a link to this answer</a></p></div>{law(q['cites'],about=q['q'])}</section>''' for q in p['qs'])
        toc=''.join(f'<li><a href="#{q["id"]}">{inline(q["q"])}</a></li>' for q in p['qs'])
        rel=[x['id'] for x in data.LETTERS if data.META[x['id']][3].startswith(s+'.html')]
        tl=''.join(f'<li><a href="{turl(t)}">{E(tname(t))}</a></li>' for t in dict.fromkeys(p['tools']) if t!='letters')+''.join(f'<li><a href="/letters/{i}/">Letter: {E(LET[i]["name"])}</a></li>' for i in rel)
        co=[c for c in COURSES if f'{s}.html' in c['raw']]
        see=''.join(f'<li><a href="{gurl(x)}">{E(BY[x]["nav"])}</a></li>' for x in p['seealso'])+''.join(f'<li><a href="/learn/{c["slug"]}/">Course: {E(c["title"])}</a></li>' for c in co[:2])
        nxt='<section class="next">'+(f'<div><h2>Use these</h2><ul>{tl}</ul></div>' if tl else '')+f'<div><h2>Read next</h2><ul>{see}</ul></div><div><h2>Did we get something wrong?</h2><p>Write to <a href="mailto:{MAIL}">{MAIL}</a> and tell us which answer. We post corrections with a date.</p></div></section>'
        meta=f'Texas laws checked {CHECKED}. Next check due by {nice(CFG["next_review"])}. Covers Texas. Some may change when the <a href="/about/law-watch/">Legislature meets in 2027</a>. <a href="#" data-print class="no-print">Print this page</a>'
        ld={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':plain(q['q']),'acceptedAnswer':{'@type':'Answer','text':plain(q['short'])}} for q in p['qs']]}
        b=head(inline(p['title']),inline(p['dek']),[(n,u)],meta)+f'<div class="wrap">{facts(s)}{NOTLAW}</div><div class="wrap guide"><details class="toc" open><summary>On this page</summary><ol>{toc}</ol></details><div>{qs}{nxt}</div></div>'
        page(gurl(s),p['nav'],plain(p['dek']),b,sec,trail=[(n,u)],ld=ld,kind='Guide')
# ---- counties
KIND={'appraisal':'Property values, exemptions and protests','tax':'Tax bills, vehicle titles and registration','voter':'Voter registration','early-voting':'Early voting and ballots by mail','clerk':'Deeds, marriage licenses and county records','judge':'Leads commissioners court and emergencies','sheriff':'Law enforcement outside cities, and the jail','treasurer':'County money and monthly reports','auditor':'Checks county bills and spending','district-clerk':'District court files and juries','county-attorney':'Lower-level crimes and some open government complaints','district-attorney':'Felonies','roads':'County roads','emergency':'Alerts, storms and disaster help','permits':'Septic, flood zones and addresses','veterans':'Free help with VA claims','assistance':'Help for people with low income','animals':'Strays and bites','records':'Requests for county records'}
ORDER=list(KIND); COV={'comprehensive':'Full local coverage','partial':'Partial local coverage','directory':'Key offices only'}
SRC={'comptroller-directory':'Texas Comptroller','sos-officials':'Texas Secretary of State','county-site':'County website'}
TY=[('county','County'),('city','Cities and towns'),('school','School districts'),('college','College districts'),('hospital','Hospital and health districts'),('esd','Emergency services districts'),('fire','Fire districts'),('groundwater','Groundwater districts'),('river','River authorities'),('watershed','Watershed districts'),('drainage','Drainage districts'),('levee','Levee districts'),('navigation','Ports and navigation districts'),('road','Road districts'),('management','Management and improvement districts'),('water','Water districts'),('utility','Water and utility districts'),('other','Other districts')]
offs=collections.defaultdict(list)
for o in OFF: offs[o['county']].append(o)
ents=collections.defaultdict(list)
for e in ENT:
    for c in e['counties']: ents[c].append(e)
HOLD=collections.defaultdict(dict)
for h in json.load(open(ROOT/'data/officeholders.json')): HOLD[h['county']][h['office']]=h
KIND.update({'both-clerks':'Deeds, marriage licenses, county records and court files'})
def who(c,kind):
    H=HOLD[c]; h=H.get(kind) or (H.get('both-clerks') if kind in('clerk','district-clerk') else None)
    if not h: return ''
    if h['basis']=='open': return '<span class="who none">More than one person ran. We have not confirmed who won.</span>'
    if h['basis']=='reported': return f'<span class="who">{E(quotes(h["name"]))}<sup><a href="{E(h["source"])}" title="{E(h["outlet"])}">news report</a></sup></span>'
    return f'<span class="who">{E(quotes(h["name"]))}</span>'
def office_table(c,short=False):
    r=sorted(offs[c],key=lambda o:ORDER.index(o['kind'])); have={o['kind'] for o in r}; o_=''
    row=lambda k,t,use,w: f'<tr id="{k}"><td>{t}{who(c,k)}</td><td data-h="Go here for">{use}</td><td data-h="Contact">{w}</td></tr>'
    for o in r:
        t=curl(o['title']); t='District and county clerk' if o['kind']=='clerk' and 'both-clerks' in HOLD[c] else t; t=E(t); t=f'<a href="{E(o["url"])}">{t}</a>' if o['url'] else t
        w='<br>'.join(filter(None,[E(o['phone']),E(curl(o['address']))])) or E(o.get('flag') or 'Not confirmed yet')
        o_+=row(o['kind'],t,KIND[o['kind']],w)
    site=CO[c]['website']; no=f'We have not confirmed a phone number. Try the <a href="{E(site)}">county website</a>.' if site else 'We have not confirmed a phone number.'
    for k in('judge','treasurer','tax','sheriff','district-clerk','county-attorney','district-attorney'):
        if k in HOLD[c] and k not in have: o_+=row(k,E(HOLD[c][k]['title']),KIND[k],no)
    return f'<div class="tbl"><table class="stack"><tr><th scope="col">Office, and who holds it</th><th scope="col">Go here for</th><th scope="col">Contact</th></tr>{o_}</table></div>'
def court_table(c):
    """Commissioners and justices of the peace, for the closer counties."""
    H=HOLD[c]; g=lambda p:[H[f'{p}-{i}'] for i in range(1,5) if f'{p}-{i}' in H]
    if not g('commissioner'): return ''
    n=max(len(g('commissioner')),len(g('jp')))
    f=lambda p,i: E(quotes(H[f'{p}-{i}']['name'])) if f'{p}-{i}' in H else ''
    return '<h3 id="precincts" style="margin:34px 0 8px">Who serves your precinct</h3><p>Your voter card lists a precinct for each one, and the two numbers can be different. The commissioner votes on the county budget, and many also look after county roads. The justice of the peace hears evictions, small claims and traffic cases.</p><div class="tbl"><table class="stack"><tr><th scope="col">Precinct</th><th scope="col">Commissioner</th><th scope="col">Justice of the peace</th></tr>'+''.join(f'<tr><td>Precinct {i}</td><td data-h="Commissioner">{f("commissioner",i)}</td><td data-h="Justice of the peace">{f("jp",i) or "None"}</td></tr>' for i in range(1,n+1))+'</table></div>'
def names_note(c):
    H=HOLD[c]; v=[h for h in H.values() if h['basis']=='canvass']; law_='<a href="https://statutes.capitol.texas.gov/?tab=1&amp;code=GV&amp;chapter=GV.601&amp;artSec=601.003">Section 601.003</a>'
    a=f'These are the people who hold each office from January 1, 2027. State law starts new county terms that day ({law_}).'
    if v:
        ro=next((h['source'] for h in H.values() if h['basis']=='county'),'')
        return f'<p class="tag2">{a} Names come from the <a href="{E(v[0]["source"])}">county’s official election results</a> for November 2026'+(f' and the <a href="{E(ro)}">county’s own website</a>' if ro else '')+f' for offices filled in 2024. Checked {nice(CFG["names_checked"])}.'
    return f'<p class="tag2">{a} Each person was the only name on the state’s certified ballot in <a href="https://www.sos.texas.gov/sites/default/files/form-library/documents/2026-ballot-cert.pdf">2026</a>, or in <a href="https://www.sos.texas.gov/sites/default/files/form-library/documents/2024-ballot-certification.pdf">2024</a> for offices that were not up for election in 2026. A write-in win, a resignation or an appointment could change a name, so ask if it matters. Checked {nice(CFG["names_checked"])}.'
def aid_block(c):
    a=AIDOF[c]
    return f'<h2 class="sec-h" style="margin-top:38px" id="legal-aid">Free legal help in {E(CO[c]["name"])} County</h2><p><a href="{a["url"]}">{a["name"]}</a> serves this county. Call {a["phone"]} or <a href="{a["apply"]}">see how to apply</a>. It is free if your income is low enough. <a href="/get-help/legal-help/">More ways to get legal help</a></p>'
def gov_list(c):
    g=collections.defaultdict(list)
    for e in ents[c]: g[e['type']].append(e)
    def one(e):
        o=[x for x in e['counties'] if x!=c]
        return E(e['name'])+(f' <span class="tag2">(also in {", ".join(CO[x]["name"] for x in o[:3])}{" and more" if len(o)>3 else ""})</span>' if o else '')
    r=''
    for k,n in TY:
        if k=='county' or not g[k]: continue
        L=sorted(g[k],key=lambda e:re.sub('^(City|Town|Village) of ','',e['name'])); ul='<ul class="az" style="columns:2">'+''.join(f'<li>{one(e)}</li>' for e in L)+'</ul>'
        r+=(f'<details><summary><strong>{n}</strong> ({len(L)})</summary>{ul}</details>' if len(L)>24 else f'<h3 style="font-size:1.35rem;margin:18px 0 8px">{n}</h3>{ul}')
    return r
def local_notes():
    r=[]
    for p in P:
        for q in p['qs']:
            for l in q['lines']:
                if l.startswith('$ ') and '{{' not in l: r.append((p,q,l[2:]))
    return r
def county(c):
    k=CO[c]; n=k['name']; full=k['coverage']!='directory'; docs=[d for d in DOCS if d['county']==c]; ct=[x for x in CITIES if x['county']==c]
    b=head(f'{n} County',f'Find an office in {n} County and see which governments can tax property there.',[('Your community','/texas/')],f'{COV[k["coverage"]]}. Read from official sources on {READ}. FIPS code {k["fips"]}.'+(f' <a href="{E(k["website"])}">County website</a>' if k['website'] else ' We have not confirmed the county’s website.'))
    b+=f'<div class="wrap side pad" style="padding-top:0"><div><h2 class="sec-h">County offices</h2>{office_table(c)}{names_note(c)} The state’s lists of phone numbers can be out of date. If a name or number is wrong, <a href="mailto:{MAIL}">tell us</a>.</p>'
    b+=court_table(c)+aid_block(c)
    if ct: b+='<h2 class="sec-h" style="margin-top:38px">City halls</h2><div class="tbl"><table class="stack"><tr><th scope="col">City</th><th scope="col">Phone</th><th scope="col">Address</th></tr>'+''.join(f'<tr><td>{f"<a href={chr(34)}{E(x["url"])}{chr(34)}>" if x["url"] else ""}{E(x["city"])}{"</a>" if x["url"] else ""}</td><td data-h="Phone">{x["phone"]}</td><td data-h="Address">{E(x["address"]) or "Not confirmed yet"}{"" if x["verified"] else " <span class=tag2>(from a public directory)</span>"}</td></tr>' for x in ct)+'</table></div>'
    if docs: b+=f'<h2 class="sec-h" style="margin-top:38px" id="documents">County papers you can read now</h2><ul class="list">'+''.join(f'<li><a href="{E(d["url"])}">{E(d["title"])}</a> <span class="tag2">{E(d["type"])}{", "+d["year"] if d["year"] and d["year"] not in d["title"] else ""}</span></li>' for d in docs)+'</ul><p><a href="/money/follow-the-money/#where-do-i-start">How to read these</a></p>'
    b+=f'<h2 class="sec-h" style="margin-top:38px" id="governments">Governments that can tax property here</h2><p>The {len(ents[c])-1 if any(e["type"]=="county" for e in ents[c]) else len(ents[c])} listed below are in addition to the county. No single home is in all of them. Your tax bill shows which ones apply to you.</p>{gov_list(c)}'
    if c=='karnes':
        b+=f'<h2 class="sec-h" style="margin-top:38px" id="rates">What a Kenedy homeowner pays, by government</h2>{bars()}<h2 class="sec-h" style="margin-top:38px" id="local">What we know about Karnes County</h2><ul class="list">'+''.join(f'<li><a href="{gurl(p["slug"])}#{q["id"]}">{inline(q["q"])}</a><p>{inline(t)}</p></li>' for p,q,t in local_notes())+'</ul>'
    if full and c!='karnes':
        have={o['kind'] for o in offs[c]}; miss=[KIND[x].lower() for x in('auditor','district-clerk','county-attorney','district-attorney','roads','emergency','permits','veterans') if x not in have]; have_c={x['city'] for x in ct}; mc=[re.sub('^City of ','',e['name']) for e in ents[c] if e['type']=='city' and re.sub('^City of ','',e['name']) not in have_c]
        b+='<h2 class="sec-h" style="margin-top:38px" id="gaps">What we have not confirmed yet</h2><ul>'+(f'<li>An office for: {"; ".join(miss)}</li>' if miss else '')+(f'<li>City hall contacts for {", ".join(mc)}</li>' if mc else '')+'<li>The address each government lists for public records requests</li><li>This year’s tax rates. Use the <a href="https://texas.gov/PropertyTaxes">state property tax site</a> for your address.</li></ul>'
    b+=f'</div><aside><div>{inset(c)}</div><div><h2>Next to {E(n)} County</h2><ul class="plain">'+''.join(f'<li><a href="{curlc(x)}">{E(CO[x]["name"])}</a></li>' for x in k['neighbors'])+f'</ul></div><div><h2>Do it here</h2><ul class="plain"><li><a href="https://texas.gov/PropertyTaxes">Look up proposed tax rates</a></li>'+(f'<li><a href="{E(k["tax_notices"])}">County tax notices</a></li>' if k['tax_notices'] else '')+f'<li><a href="/tools/records-request/">Write a records request</a></li><li><a href="/get-help/find/">Find who handles a problem</a></li><li><a href="/money/property-taxes/#how-do-i-protest-my-value">Protest a property value</a></li></ul></div><div><h2>Where this comes from</h2><ul class="plain"><li><a href="https://comptroller.texas.gov/taxes/property-tax/county-directory/">Comptroller’s county directory</a></li><li><a href="https://www.sos.texas.gov/elections/election-officials-and-officeholders">Secretary of State’s list of county officials</a></li>'+(f'<li><a href="{E(k["website"])}">{E(n)} County’s own site</a></li>' if full else '')+'</ul></div></aside></div>'
    return b
def texas():
    az=''.join(f'<li><a href="{curlc(c["id"])}">{E(c["name"])}</a></li>' for c in COUNTIES)
    b=head('Find your county.','Pick your county on the map or in the list. Every page shows the main offices and the governments that can tax property there.')+f'<div class="wrap pad" style="padding-top:0"><div class="mapband"><div><div class="county" style="margin-bottom:22px">{county_select("tc","County")}</div><ul class="key"><li class="k1"><strong>Full local coverage.</strong> Karnes County has local notes, city halls, tax rates and documents.</li><li class="k2"><strong>Partial coverage.</strong> We read these counties’ own websites for offices and documents. Each page lists what is still missing.</li><li><strong>Key offices only.</strong> These pages come from two state directories.</li></ul><h2 style="font-size:1.6rem;margin:26px 0 8px">Checked more closely</h2><ul class="plain">'+''.join(f'<li><a href="{curlc(c)}">{E(CO[c]["name"])} County</a></li>' for c in PRI)+f'</ul></div><div>{texas_map()}</div></div><h2 class="sec-h" style="margin-top:44px">All 254 counties</h2><ul class="az">{az}</ul></div>'
    page('/texas/','Your community','Find your Texas county, its offices and the governments that tax property there.',b,'texas',kind='Section')
    if OPT['lite']:
        b=head('Counties with key offices only.','This preview puts these counties on one page. The full site gives each one its own page.',[('Your community','/texas/')])+'<div class="wrap pad" style="padding-top:0">'+''.join(f'<section id="{c["id"]}" style="margin-bottom:40px"><h2 class="sec-h">{E(c["name"])} County</h2>{office_table(c["id"]).replace(" id=",f" data-id=")}<p class="tag2">{len(ents[c["id"]])} governments can tax property here.</p></section>' for c in COUNTIES if c['coverage']=='directory')+'</div>'
        page('/texas/all-counties/','All counties','Key offices in every Texas county.',b,'texas',trail=[('Your community','/texas/')])
    for c in COUNTIES:
        if OPT['lite'] and c['coverage']=='directory': continue
        page(f'/texas/{c["id"]}/',f'{c["name"]} County, Texas',f'Offices, phone numbers and taxing governments in {c["name"]} County, Texas.',county(c['id']),'texas',trail=[('Your community','/texas/')],kind='County')
# ---- problem finder
def finder():
    R=PROB['results'];S=PROB['steps']
    def res(i):
        r=R[i]; ln=''.join(f'<li><a href="{fix(u)}">{E(curl(t))}</a></li>' for t,u in r['links'])+(f'<li><a href="/letters/{r["letter"]}/">Letter: {E(LET[r["letter"]]["name"])}</a></li>' if r['letter'] else '')
        return f'<p>{E(curl(r["x"]))}</p><p><strong>Who handles it:</strong> {E(curl(r["who"]))}</p><p><strong>Do this first:</strong> {E(curl(r["first"]))}</p><p><strong>Deadline:</strong> {E(curl(r["due"]))}</p><p><strong>The law:</strong> '+'; '.join(f'<a href="{E(u)}">{E(curl(l))}</a>' for l,u,_ in laws_for(r['links']))+f'</p><ul>{ln}</ul>'
    done=set()
    def walk(t):
        if t in R: return res(t)
        return ''.join(f'<h4 style="font:700 1rem var(--sans);margin:18px 0 4px">{E(curl(o["l"]))}</h4>'+walk(o['to']) for o in S[t]['o'])
    st=''.join(f'<details id="list-{p["id"]}"><summary><strong>{E(curl(p["l"]))}</strong></summary>{walk(p["to"])}</details>' for p in PROB['problems'])
    b=head('Tell us the problem. We will point you to the right office.','Answer one or two questions. You can change an answer at any time. What you choose stays on your device.',[('Get help','/get-help/')])+f'<div class="wrap pad" style="padding-top:0"><div class="county" style="margin:0 0 26px">{county_select("fc","County (optional)")}</div>{NOTLAW}<div class="nav-engine" id="engine" hidden aria-live="polite"></div><section style="margin-top:50px;max-width:760px"><h2 class="sec-h">Every problem and answer in one list</h2><p>This list has the same answers as the finder above.</p>{st}</section><p class="tag2" style="margin-top:26px">These answers come from our guides. No AI is used here.</p></div>'
    page('/get-help/find/','Problem finder','Answer a question or two and find out which office handles your problem, what to do first and what to do if it fails.',b,'get-help',('problems.js','counties.js','find.js'),[('Get help','/get-help/')],kind='Tool')
def search():
    n=sum(len(p['qs']) for p in P)
    s=''.join(f'<section class="shelf"><div><h2><a href="{gurl(p["slug"])}">{E(p["nav"])}</a></h2></div><ul>'+''.join(f'<li><a href="{gurl(p["slug"])}#{q["id"]}">{inline(q["q"])}</a></li>' for q in p['qs'])+'</ul></section>' for l in SHELF for p in[BY[x] for x in l[2]])
    b=head('Search the whole site.')+f'<div class="wrap pad" style="padding-top:0"><form class="big" role="search" aria-label="Main search" data-search action="/search/"><label class="vh" for="q">Search</label><input id="q" type="search" placeholder="Try: junk car, late records, ambulance bill" autocomplete="off"><button>Search</button></form><p class="hint">Your search stays on your device. We cannot see it.</p><div class="filters" id="filters" role="group" aria-label="Show only" hidden></div><p class="status" id="count" aria-live="polite">{n} questions answered</p><div id="results"></div><div id="all-questions">{s}</div></div>'
    page('/search/','Search','Search every answer, letter, tool, county and document on the site.',b,'',('search-index.js','search.js'),pid='search',kind='Search')
COURSES=[]
for blk in (ROOT/'content/paths.txt').read_text().split('\n=====\n'):
    c={'raw':blk,'lessons':[],'qs':[]}
    for l in blk.strip().splitlines():
        k,_,v=l.partition(': '); v=v.strip()
        if k=='lesson': c['lessons'].append([x.strip() for x in v.split('|')])
        elif k=='q': c['qs'].append([x.strip() for x in v.split('|')])
        elif k=='do': c['do']=[x.strip() for x in v.split('|')]
        else: c[k]=v
    COURSES.append(c)
