"""Oversight directory, action packet, benefits finder, outside resources and law watch."""
from core import *
from pages_main import *
from pages_more import fld,PRIV,NOJS,tool,law_for
CI=lambda s:[parse.cite(c) for c in parse.split_cites(s)]
SITE=lambda u: u if u.startswith('/') else u
AG=[]
for blk in (ROOT/'content/oversight.txt').read_text(encoding='utf-8').split('\n=====\n'):
    d=dict(l.split(': ',1) for l in blk.strip().splitlines()); d['cites']=CI(d['law']); d['cannot']=[x.strip() for x in d['cannot'].split(' | ')]; d['yes'],d['how']=[x.strip() for x in d['power'].split(' | ')]; AG.append(d)
OV='/get-help/oversight/'
WATCH={'r-newreq':['ag-records'],'r-noanswer':['ag-records','local-prosecutor'],'r-overcharge':['ag-records'],'r-agruling':['ag-records'],'r-clarify':['ag-records'],'r-badmeeting':['local-prosecutor'],'r-police':['tcole','doj'],'r-ada':['doj'],'r-retal':['local-prosecutor','doj'],'r-work':['twc'],'r-school':['tea'],'r-lang':['doj'],'r-snap':['hhs'],'r-denied':['hhs'],'r-state':['hhs'],'r-hosp':['tdi'],'r-conflict':['local-prosecutor'],'r-theft':['local-prosecutor','auditor'],'r-campaign':['ethics'],'r-whistle':['local-prosecutor','auditor'],'r-gas':['rrc'],'r-well':['rrc','tceq'],'r-air':['tceq'],'r-badwater':['tceq'],'r-sewage':['tceq'],'r-dump':['tceq'],'r-bill':['puc'],'r-shutoff':['puc'],'r-storm':['tdi','ag-consumer'],'r-code':[],'r-edc':['auditor'],'r-contract':['local-prosecutor']}
def oversight():
    T=list(dict.fromkeys(a['topic'] for a in AG))
    rows=''.join(f'<tr data-topic="{E(a["topic"])}"><td><a href="#{a["id"]}">{E(a["name"])}</a></td><td data-h="Go here for">{inline(a["for"])}</td><td data-h="Force a fix">{E(a["yes"])}</td></tr>' for a in AG)
    def one(a):
        s=a['site']; off=f'<a href="{s}">Find your county page</a>' if s.startswith('/') else f'<a href="{s}">Official page</a>'
        more=f'<li>{off}</li><li><a href="{fix(a["guide"])}">Read our guide</a></li>'+(f'<li><a href="/letters/{a["letter"]}/">Letter: {E(LET[a["letter"]]["name"])}</a></li>' if a.get('letter') else '')
        can=f'<p>{inline(a["cannot"][0])}</p>' if len(a['cannot'])==1 else '<ul>'+''.join(f'<li>{inline(x)}</li>' for x in a['cannot'])+'</ul>'
        return f'''<section class="qa" id="{a['id']}" data-topic="{E(a['topic'])}"><h2>{E(a['name'])}</h2><div class="body"><p class="short">{inline(a['for'])}</p>
<h3 class="q3">Can it force a fix?</h3><p><strong>{E(a['yes'])}.</strong> {inline(a['how'])}</p><h3 class="q3">What it cannot do</h3>{can}<h3 class="q3">How to file</h3><p>{inline(a['file'])}</p><p>{inline(a['contact'])}</p><h3 class="q3">Will they know it was you?</h3><p>{inline(a['private'])}</p><h3 class="q3">If that does not work</h3><p>{inline(a['next'])}</p><ul class="plain row" style="gap:4px 22px">{more}</ul></div>{law(a['cites'],about=a['name'])}</section>'''
    b=head('Find out who can make them fix it.','Every complaint office has limits. This page says what each one can do, what it cannot do and where to go next.',[('Get help','/get-help/')],f'Laws and agency pages read on {nice(CFG["oversight_checked"])}.')+f'''<div class="wrap pad" style="padding-top:0">{NOTLAW}
<div class="row" id="ov-pick" hidden style="margin:0 0 18px"><label for="ov-topic"><strong>What is it about?</strong></label><select id="ov-topic"><option value="">Everything</option>{''.join(f'<option>{E(t)}</option>' for t in T)}</select></div>
<div class="tbl"><table class="stack"><tr><th scope="col">Office</th><th scope="col">Go here for</th><th scope="col">Can it force a fix?</th></tr>{rows}</table></div>
<div class="two" style="margin:34px 0 44px"><div><h2 class="sec-h">Start with the office that caused the problem.</h2><p>Many of these agencies will ask if you did. Write to the office, then to the person in charge. Keep a copy and write down the date. The <a href="/tools/action-packet/">action packet</a> sets this up for you.</p></div>
<div><h2 class="sec-h">Sometimes no agency is in charge.</h2><p>No state agency can overrule most choices a city council or commissioners court makes within the law. You can still <a href="/rights/open-meetings/#do-i-have-a-right-to-speak">speak at a meeting</a>, <a href="/rights/public-records/">ask for the records</a>, <a href="/government/organize/">organize your neighbors</a> and vote. Some problems need a judge, and <a href="/get-help/legal-help/">legal aid</a> can tell you if yours does.</p></div></div>
{''.join(one(a) for a in AG)}</div>'''
    page(OV,'Who can make them fix it','Seventeen offices that take complaints in Texas. See what each one can do, what it cannot do and where to go next.',b,'get-help',('oversight.js',),[('Get help','/get-help/')],kind='Reference')
def packet():
    opt=''
    def leaves(t): return [t] if t in PROB['results'] else [x for o in PROB['steps'][t]['o'] for x in leaves(o['to'])]
    for p in PROB['problems']: opt+=f'<optgroup label="{E(curl(p["l"]))}">'+''.join(f'<option value="{i}">{E(curl(PROB["results"][i]["t"]))}</option>' for i in dict.fromkeys(leaves(p['to'])))+'</optgroup>'
    h=head('Put everything in one packet.','Pick what you need to do and fill in what you know. You get your steps, the office, the law, a letter, a contact log and a place to list your proof.',[('Tools','/tools/')])
    b=f'''<div class="no-print">{h}</div><div class="wrap pad" style="padding-top:0"><div class="no-print">{NOTLAW}{NOJS}<p>Not sure which one to pick? Use the <a href="/get-help/find/">problem finder</a> first. It will bring you back here with the right one picked.</p></div>
<div class="tool-grid"><form id="packet" class="no-print" onsubmit="return false">{fld('pk-r','What do you need to do?','select','<option value="">Choose one</option>'+opt)}<div class="f">{county_select('pk-county','County (optional)')}</div>
{fld('pk-agency','Which office is it?','input','placeholder="City of Example, Public Works" autocomplete="off"')}{fld('pk-facts','What happened?','area','','Stick to what you saw and what you can show. Put it in date order.')}{fld('pk-ask','What do you want them to do?','input','autocomplete="off"')}
<div class="pair">{fld('pk-date','Date it happened','date')}{fld('pk-due','Your next deadline, if you know it','date')}{fld('pk-name','Your name','input','autocomplete="off"')}{fld('pk-contact','How to reach you','input','autocomplete="off"')}</div>{PRIV}</form>
<div><p class="row no-print" id="pk-btns" hidden><button type="button" class="btn" id="pk-print">Print or save as PDF</button><button type="button" class="btn line" id="pk-word">Download for Word</button></p><article id="pk" class="packet" aria-live="off"><p class="no-print">Your packet will show up here.</p></article></div></div>
<div class="no-print">{law_for(['check-a-claim.html#what-do-meeting-minutes-prove','check-a-claim.html#how-should-i-save-what-i-find'],3)}<section class="prose" style="padding:0;margin-top:34px"><h2>How this works</h2><p>The steps come from the problem finder and the letter comes from our letter pages. The packet is made on your own device. We never send it to anyone, so you decide who gets it.</p><p>Read it before you use it. Check the deadline with the office or with <a href="/get-help/legal-help/">legal aid</a>, and do not put a Social Security number or a bank number in it.</p></section></div></div>'''
    page('/tools/action-packet/',*TOOLS['action-packet'],b,'',('problems.js','letters-data.js','counties.js','packet.js'),[('Tools','/tools/')],pid='packet',kind='Tool')
Q=[('About you',[('age60','I am 60 to 64'),('age65','I am 65 or older'),('dis','I have a disability'),('home','I need help at home to bathe, dress or eat'),('vet','I served in the military'),('spouse','I am the surviving spouse of a veteran')]),
('Your family',[('baby','I am pregnant or have a child under five'),('school','I have a child in public school'),('care','I need child care so I can work or go to school')]),
('Work and money',[('low','I have trouble paying for basics'),('lostjob','I lost my job or my hours'),('worked','I worked this year and did not earn much'),('power','I am behind on a power, gas or water bill')]),
('Your home',[('own','I own the home I live in'),('heir','I live in a home I inherited, and the deed is not in my name'),('rent','I rent'),('taxes','I cannot pay my property taxes'),('damage','A storm, fire or flood damaged my home or land'),('land','I farm, ranch or raise animals')]),
('Health',[('noins','I have no health insurance'),('medicare','I have Medicare'),('medbill','I have a medical bill I cannot pay')])]
BEN=[]
for l in (ROOT/'content/benefits.txt').read_text(encoding='utf-8').splitlines():
    if l and l[0]!='#': BEN.append([x.strip() for x in l.split(' | ')])
_k={k for _,q in Q for k,_ in q}
for r in BEN:
    assert len(r)==7,r
    for t in re.split('[,&]',r[0]): assert t in _k or t=='*',r
    assert fix(r[6]) in CITEOF,r
def benefits():
    qs=''.join(f'<fieldset class="f checks"><legend>{g}</legend>'+''.join(f'<label><input type="checkbox" id="bf-{k}" value="{k}"> {l}</label>' for k,l in q)+'</fieldset>' for g,q in Q)
    out='';last=''
    for show,g,t,what,how,ready,u in BEN:
        if g!=last: out+=('</section>' if last else '')+f'<section class="bgroup"><h2 class="sec-h">{g}</h2>'; last=g
        L=laws_for([('',u)],2)
        out+=f'<div class="ben" data-show="{E(show)}"><h3>{E(curl(t))}</h3><p>{E(curl(what))}</p><p><strong>How to apply:</strong> {E(curl(how))}</p><p><strong>Have ready:</strong> {E(curl(ready))}.</p><p class="tag2"><a href="{fix(u)}">Read more about {E(curl(t if t[:3].isupper() or t[:3].isdigit() or t.startswith(("Medicare","Social","Texas","Hazle","Aid","Earned","Disaster help")) else t[0].lower()+t[1:]))}</a>. The law: '+', '.join(f'<a href="{E(a)}">{E(curl(n))}</a>' for n,a,_ in L)+'</p></div>'
    out+='</section>'
    b=f'''<div class="tool-grid" id="benefits"><form class="no-print" onsubmit="return false"><p id="bf-hint" hidden>Check every line that is true for you. The list changes as you go.</p><noscript><p>This is the full list. With JavaScript turned on, you can check boxes to make it shorter.</p></noscript><div id="bf-q" hidden>{qs}</div></form><div><p class="status" id="bf-count" aria-live="polite"></p><p class="row no-print" id="bf-btns" hidden><button type="button" class="btn" data-print>Print my list</button><button type="button" class="btn line" id="bf-clear">Clear my answers</button></p>{out}</div></div>'''
    p=head('See what help you may qualify for.','Check what fits you. We list programs to ask about, how to apply and what to bring.',[('Tools','/tools/')])
    page('/tools/benefits-finder/',*TOOLS['benefits-finder'],p+f'<div class="wrap pad" style="padding-top:0">{NOTLAW}<div class="warn"><b class="t">This is a list of things to ask about</b><p>Only the agency that runs a program can decide if you qualify. Rules and income limits change, so apply even if you are not sure. Applying for these is free.</p></div>{b}{PRIV}<section class="prose" style="padding:0;margin-top:34px"><h2>If they say no</h2><p>You can appeal most decisions. The letter you get must say how and by when. <a href="/get-help/assistance/#they-denied-me-or-cut-me-off">Read how to ask for a fair hearing</a>, or get <a href="/get-help/legal-help/">free legal help</a>.</p></section></div>','get-help',('benefits.js',),[('Tools','/tools/')],kind='Tool')
def outside():
    S=[('When you need help',[
('[211 Texas](https://www.211texas.org/)','Food, rent, bills and shelter near you. You can also dial 211.','It sends you to other groups and does not hand out the money itself.','[Our benefits finder](/tools/benefits-finder/)'),
('[TexasLawHelp](https://texaslawhelp.org/)','Free legal forms and plain guides on divorce, wills, evictions and debt.','A form does not replace advice about your own case.','[Free legal help](/get-help/legal-help/)'),
('[Texas.gov](https://www.texas.gov/)','Official state services, such as a driver’s license, a vehicle registration or a birth certificate.','It does not cover most city and county services.','[Office finder](/tools/contact-finder/)'),
('[USA.gov](https://www.usa.gov/)','Federal benefits and agencies, sorted by what you need.','It covers the federal government. Texas programs are run by the state.','[Federal problems](/get-help/find/)')]),
('When you want records',[
('[Freedom of Information Foundation of Texas](https://foift.org/)','Training on Texas records and meetings law, and a hotline with volunteer lawyers.','The hotline gives general information. It is not legal advice.','[Records request builder](/tools/records-request/)'),
('[MuckRock](https://www.muckrock.com/)','A news site that posts records requests and the answers. Read what others asked for before you write yours.','It charges a fee to send requests for you, and requests may be public. You can send your own for free.','[Public records guide](/rights/public-records/)'),
('[FOIA.gov](https://www.foia.gov/)','How to ask a federal agency for records.','It is only for federal agencies. A Texas city, county or school falls under a different law.','[Public records guide](/rights/public-records/)')]),
('When you follow money and votes',[
('[Comptroller transparency pages](https://comptroller.texas.gov/transparency/)','State spending, and data on local taxes and debt.','Local governments report some of this themselves, so compare it with their own audit.','[Follow the money](/money/follow-the-money/)'),
('[Texas Legislature Online](https://capitol.texas.gov/)','The official text, votes and hearings for every bill in Texas.','A bill is not a law until it passes and takes effect.','[Law watch](/about/law-watch/)'),
('[Open States](https://openstates.org/)','Find your state lawmakers by address and follow a bill.','It copies from official sites and can run behind. Your address goes to that site.','[How government works](/government/how-government-works/)'),
('[Ballotpedia](https://ballotpedia.org/)','Background on elections, offices and ballot measures.','Check dates and rules with your county elections office.','[Voting](/government/voting/)'),
('[OpenTheBooks](https://www.openthebooks.com/)','A private group that collects government pay and spending records.','It argues for lower spending. Check a number against the official record before you use it.','[Spending comparison](/tools/spending-comparison/)'),
('[The Texas Tribune](https://www.texastribune.org/)','News about state government, with public databases on schools, pay and prisons.','It is a news site. Look for the record behind a story.','[Check a claim](/government/check-a-claim/)')])]
    b=head('Other sites that do this work well.','We do not try to copy everything. Here is what each one is good for, where it stops and what to use on this site along with it.',[('Get help','/get-help/')])+f'<div class="wrap pad" style="padding-top:0">'+''.join(f'<h2 class="sec-h" style="margin-top:34px">{t}</h2>'+table([['Site','Good for','Keep in mind','Use it with']]+[list(r) for r in rows]) for t,rows in S)+f'<p class="prose" style="padding:0;margin-top:26px">These groups do not run this site, and we do not run theirs. A link here means we think the site is useful. When you leave this site, the other site’s privacy rules apply. If one of these links breaks, <a href="mailto:{MAIL}">tell us</a>.</p>'+'<div class="lawrow">'+law(CI("GV 552.002 = Texas records law covers state and local records; USC 5 552 = federal records law covers federal agencies; GV 526.0004 = the state’s 211 network"),'h2')+'</div></div>'
    page('/get-help/other-sites/','Other sites worth using','Thirteen outside sites for legal forms, benefits, public records, elections and public money, with what each is good for and where it stops.',b,'get-help',trail=[('Get help','/get-help/')],kind='Reference')
def lawwatch():
    n=0;G=''
    for sec,_,l in SHELF:
        for s in l:
            hit=[q for q in BY[s]['qs'] if any(c['kind'] in('tx','tac') for c in q['cites']) and re.search(r'\$[\d,]+|\b\d+ (business |calendar |school |class )?days|\b\d+ percent|\b(January|February|March|April|May|June|July|August|September|October|November|December) \d',q['short']+' '+' '.join(x for x in q['lines'] if not x.startswith('$ ')))]
            if not hit: continue
            n+=len(hit); G+=f'<details><summary><strong>{E(BY[s]["nav"])}</strong> ({len(hit)})</summary><ul>'+''.join(f'<li><a href="{gurl(s)}#{q["id"]}">{inline(q["q"])}</a></li>' for q in hit)+'</ul></details>'
    c=CI('GV 301.001 = when the session starts; CN 3 24 = a regular session lasts up to 140 days; CN 3 39 = when a new law takes effect; TX 23.231 = the 20 percent cap')
    b=head('Some of these laws may change in 2027.','The Texas Legislature meets every other year. This page shows which of our answers to double-check while it is in session.',[('About','/about/')])+f'''<div class="wrap side pad" style="padding-top:0"><div class="prose"><h2>Dates to know</h2>{table([['Date','What happens'],['December 31, 2026','The 20 percent cap on yearly value increases ends for property that is not a homestead, unless lawmakers renew it. [Read about the cap](/money/property-taxes/#is-there-a-cap-on-property-that-is-not-my-homestead)'],['January 12, 2027','The regular session starts. It is the second Tuesday in January.'],['May 31, 2027','The 140th day, and the last day a regular session can run. The governor can call a special session after that.'],['Late August 2027','A new law can take effect 90 days after the session ends. Many bills name September 1 as the start date. A few start right away.']])}
<h2>What we do about it</h2><p>We read the Texas laws on this site on {CHECKED}. We plan to read them again by {nice(CFG["next_review"])}, after the session ends. If a law changes before then and we learn about it, we will fix the answer and post it on the <a href="/about/corrections/#changes">list of changes</a>.</p><p>You can check a law yourself. Open the link under "The law" and read the note at the end of the section. It shows when the section last changed.</p>
<h2>Check these {n} answers first</h2><p>Each one has a date, a deadline, a dollar amount or a percent that comes from Texas law. Those are the parts lawmakers change most easily.</p>{G}</div><div>{law(c,'h2')}</div></div>'''
    page('/about/law-watch/','Law watch 2027','The answers on this site that could change when the Texas Legislature meets in January 2027.',b,'about',trail=[('About','/about/')],kind='Policy'); return n
def assets(AS,curlf):
    (AS/'letters-data.js').write_text('window.TPB_LETTERS='+J({l['id']:{k:curlf(l[k]) for k in('name','to','subject','facts','ask','body','tip')} for l in data.LETTERS})+';')
def oversight_data():
    return {a['id']:dict(n=curl(a['name']),y=curl(a['yes']),h=curl(plain(a['how'])),c=[curl(plain(x)) for x in a['cannot']],f=curl(plain(a['file'])),t=curl(plain(a['contact']))) for a in AG}
