"""Generate editable, self-contained print layouts from the November 24 Markdown cut."""
from pathlib import Path
from html import escape
from collections import Counter
import re, subprocess, sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
rule = (ROOT / 'variants/night-over-wernford-playtest-2026-11-24.md').read_text()
quick = (ROOT / 'variants/wernford-quick-reference-2026-11-24.md').read_text()
def section(name, end):
    return rule.split('\n'+name+'\n',1)[1].split('\n'+end+'\n',1)[0]

def fmt(t):
    t=escape(t).replace('&lt;br&gt;','<br>')
    t=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',t)
    for pattern,tag in [(r'\*\*(.+?)\*\*','b'),(r'\*(.+?)\*','i'),(r'~~(.+?)~~','del')]:
        t=re.sub(pattern,rf'<{tag}>\1</{tag}>',t)
    return t

def rows(t):
    return [[c.strip() for c in line.strip('|').split('|')] for line in t.splitlines() if line.startswith('|')]

def markdown(t):
    return subprocess.run(['pandoc','-f','gfm','-t','html5','--wrap=none'],input=t,text=True,capture_output=True,check=True).stdout

def card(group,name,meta,body):
    return f'<article class="card"><div class="fit"><header>{escape(group)}</header><h2>{fmt(name)}</h2><aside>{fmt(meta)}</aside>{body}</div></article>'

def sheets(objs,n,kind):
    return ''.join('<section class="sheet '+kind+'">'+''.join(objs[i:i+n])+'</section>' for i in range(0,len(objs),n))

def output(name,body):
    (OUT/(name+'.html')).write_text('<!doctype html><meta charset=utf-8><title>Night Over Wernford</title><style>'+Path(__file__).with_name('print.css').read_text()+'</style>'+body)

defs={}
reference=section('## Troupe tools','## Situations')
for part in re.split(r'(?m)(?=^\*\*[^\n]+?\*\* · \*)',reference)[1:]:
    head,body=part.split('\n',1)
    m=re.fullmatch(r'\*\*(.+)\*\* · \*(.+)\*',head)
    body=re.split(r'(?m)^---$|^#{1,3} ',body)[0].strip()
    if m:
        defs[m[1]]=(m[2],''.join('<p>'+fmt(x.lstrip('> '))+'</p>' for x in body.splitlines() if x.strip()))
for name,cost,effect in rows(section('## Troupe tools','## Troupe Plans'))[2:]:
    defs[name.strip('*')]=('Tool, cost '+cost,'<p>'+fmt(effect)+'</p>')
# Compact table wording for the two longest Plans. The complete rulings travel in the rulebook.
for name, body in {
    "The Bailiff's New Posting": """<p><b>Day action from hand.</b> Pay this Plan’s cost and discard it. Move a power from a live Situation to a different live Situation with a legal empty power slot.</p><p>It keeps its controller, Strain, broken state, used and Drive markers, and attachments. “Here” now means its destination. Earlier events there do not fire its Drive.</p><p>Cannot move a power from reserve. No intervention, invocation, Cast or extra Day action.</p>""",
    "Shelter on Their Terms": """<p><b>Intervention.</b> Stage Challenge with a current Influence clause of 1 or 2. At invocation, name another live Situation below final position. Pay and resolve invocation Drives and breaks.</p><p>Before its Reply, the Troupe publicly chooses:</p><p><b>Accept</b> · Reduce Influence by 1 (minimum 1) and advance that Situation one position.</p><p><b>Refuse</b> · Raise Influence by 1 (maximum 3).</p><p>At step 4 apply the surviving choice together. If the named Situation is gone or final, apply nothing. Resolve arrivals and summoning immediately; read changed panels. Movement grants no points or Cast and uses no Steer. Cancellation leaves costs and recorded events in place.</p>"""
}.items():
    defs[name]=(defs[name][0],body)
decklist=section('## The decks','## Starting Troupe crew')
for side in ['Troupe','World']:
    table=decklist.split('| '+side+' deck:')[1].split('| **Total**')[0]
    pieces=[]
    for name,kind,cost,count in rows(table)[1:]:
        meta,body=defs[name]
        assert kind in meta and ('cost '+cost in meta)
        pieces += [card(side+' deck',name,meta,body)]*int(count)
    assert len(pieces)==40
    output('01-Troupe-deck' if side=='Troupe' else '02-World-deck',sheets(pieces,9,'cards'))

profiles=[]
for name,kind,caps,key,effort,anchor in rows(section('## Starting Troupe crew','## Troupe tools'))[2:]:
    profiles.append(card('Starting crew',name,kind,f'<p>{fmt(caps)}</p><p>Effort {effort} · {fmt(key)}</p><p>Anchor {anchor}</p>'))
profiles.append(card('Seed power','Custodian Under Water',*defs['Custodian Under Water']))
assert len(profiles)==7
for name,(meta,body) in defs.items():
    if meta.startswith(('Specialist','Power token only')):
        profiles.append(card('World reference',name,meta,body))
for name,side,faction,hire,grog in rows(section('## Holdings','### Token-only World powers'))[2:]:
    profiles.append(card(side+' holding',name,'Hire '+hire+(' · '+faction if faction!='—' else ''),'<p>'+fmt(grog)+'</p>'))
assert len(profiles)==55
# Token arrivals must be readable without looking through a hidden draw pile.
for name in ["The Watching Bell","Custodian Under Water","The Exacting Bailiff","The Council of Neighbours","The Choir of Unsettled Dead"]:
    profiles.append(card('Public power reference',name,*defs[name]))
output('04-Crew-seed-and-reference',sheets(profiles,9,'cards'))

situations=section('## Situations','# Timing and edge cases')
panels=[]
for block in re.split(r'(?m)^### ',situations)[1:]:
    name,body=block.split('\n',1)
    body=body.split('**District.**')[0]+'**District.**'+body.split('**District.**')[1].split('\n')[0]
    body=body.strip()
    intro,table=body.split('\n|',1)
    grid=rows('|'+table)
    assert all(len(r)==5 for r in grid)
    html='<table><colgroup>'+''.join(f'<col style="width:{w}%">' for w in [9,21,21,21,28])+'</colgroup><thead><tr>'+''.join('<th>'+fmt(c)+'</th>' for c in grid[0])+'</tr></thead><tbody>'
    for r in grid[2:]:
        html+='<tr>'+''.join('<td>'+fmt(c)+'</td>' for c in r)+'</tr>'
    html+='</tbody></table><p>'+fmt('District. '+body.split('**District.**')[1].strip())+'</p>'
    panels.append('<article class="panel"><div class="fit"><header>District · Situation</header><h2>'+fmt(name)+'</h2>'+''.join('<p>'+fmt(x)+'</p>' for x in intro.splitlines() if x)+html+'</div></article>')
assert len(panels)==30
output('03-Situation-panels',sheets(panels,2,'panels'))

# Same-sized, unmarked backs allow the district to be shuffled without handling the panels.
names=re.findall(r'^### (.+)\n\n\*[^\n]+\*\n\n\*\*(Minor|Major)\.',situations,re.M)
assert len(names)==30
output('03a-Situation-draw-cards',sheets([card('District draw',n,k,'<p>Use the matching panel when this Situation enters play.</p>') for n,k in names],9,'cards'))

quickbody=quick[quick.index('**Win:'):].split('Game design, rules and cards')[0].strip()
a,b=quickbody.split('**NIGHT:**')
output('06-Quick-reference',''.join('<section class="guide"><header>Night Over Wernford · Quick reference</header><h1>'+title+'</h1>'+markdown(t)+'</section>' for title,t in [('Setup through Dusk',a),('Night and Aftermath','**NIGHT:**'+b)]))
output('07-Rulebook','<main>'+markdown(rule)+'</main>')

def token(label,sub=''):
    return '<div class="token"><b>'+fmt(label)+'</b><small>'+fmt(sub)+'</small></div>'
def tokenpage(title,parts):
    return '<section class="guide tokens"><header>Night Over Wernford · Counters</header><h1>'+title+'</h1><div class="tray">'+''.join(parts)+'</div></section>'
stock=[]
for label,count,sub in [('Supply',24,'1'),('Vis',3,'1'),('Intel',12,'1'),('Effort',12,'1'),('Strain',18,'1'),('Day action',8,'1'),('Response',3,'World'),('Hold paid',7,''),('Drive fired',7,''),('Steer used',1,'World'),('Funding used',1,''),('Stun',4,''),('Stranger paid',1,''),('New fatigue',6,'swap at Dawn'),('Old fatigue',6,''),('Used',10,'')]:
    stock += [token(label,sub)]*count
pages=''.join(tokenpage('Resource and status counters',stock[i:i+56]) for i in range(0,len(stock),56))
markers=[token('Piece '+str(i),'identity on slip') for i in range(1,37)]+[token(side+' '+str(i),'Plan') for side in ['Troupe','World'] for i in range(1,4)]
pages+=tokenpage('Pieces and prepared Plans',markers)
pages+=tokenpage('District markers',[token('Position','current row')]*8+[token('Seal '+s,r) for s in ['Approach','Undertaking','Securing'] for r in ['A','B'] for _ in range(4)]+[token('Beat'),token('Cycle'),token('Troupe score'),token('World score')])
def track(name,values):
    return '<h3>'+name+'</h3><div class="track">'+''.join('<b>'+str(i)+'</b>' for i in values)+'</div>'
pages+='<section class="guide"><header>Night Over Wernford · Table aid</header><h1>District ledger</h1>'+track('Cycle',range(1,11))+track('Night beat',range(1,7))+track('Troupe points',range(0,16))+track('World points',range(0,16))+'<p>Record higher totals in the margin. Award recorded points together at Aftermath step 7.</p><h3>Pending awards</h3>'+('<p>Cycle ______　 Troupe ______　 World ______　 Situation income ______</p>'*5)+'<h3>Covenant holdings and waiting grogs</h3>'+('<p>Holding / marker __________________　 Waiting grog __________________</p>'*4)+'</section>'
pages+='<section class="guide"><header>Night Over Wernford · Private records</header><h1>Hidden identities</h1><p>Write the public marker number and its chosen identity. Fold writing inward and keep the slip with the piece. Use a fresh slip when a marker is reused.</p><div class="slips">'+('<div>Marker ______　 Type ______________<hr>Rules name _______________________</div>'*20)+'</div></section>'
output('05-Tokens-and-ledger',pages)

guide="""<section class="guide"><header>Wern District · Two-player playtest · 25 November 2026 · r6</header>
<h1>Night Over Wernford</h1><p>One player takes the covenant’s six-person Troupe. The other plays the World. Tonight the crew can tackle one job; the rest of the district keeps moving.</p>
<h3>Print and cut</h3><p>Print files 01–06 once on this folder’s paper size, single-sided at <b>Actual size / 100%</b>. They total 45 sheets. The rulebook (07) can stay on screen; the quick reference covers the sequence at the table. Cut along the fine borders. A deck card should measure <b>63.5 × 88.9 mm</b>. Print one deck page first and measure it.</p>
<p>You’ll need scissors or a paper cutter and a pencil. Use opaque stock with identical blank backs, or put paper fronts over spare playing cards in identical opaque sleeves. Keep all backs within each shuffled pile indistinguishable. The panels and public profiles can use ordinary paper.</p>
<h3>Sort the pieces</h3><table>
<tr><th>File</th><th>At the table</th></tr>
<tr><td>01 · Troupe deck<br>02 · World deck</td><td>Two separate 40-card decks. All required duplicates are printed. Shuffle each deck separately.</td></tr>
<tr><td>03 · Situation panels<br>03a · Draw cards</td><td>Cut the 30 large panels and keep them in a lookup stack. Shuffle and deal the 30 small draw cards using Setup. When a job enters play, put out its matching panel and place a marker on its current row. Each pair represents one Situation. ◆ marks a hard route; struck routes close at the tight threshold, subject to seals.</td></tr>
<tr><td>04 · Crew, seed and reference</td><td>Start with the six crew, Greybank’s Gatehouse and the seed Custodian as Setup directs. File the 16 specialist, 28 holding and four token-only power profiles by type. The last five public power references let you look up escalation copies without searching a deck. Use numbered pieces for extra instances.</td></tr>
<tr><td>05 · Tokens and ledger</td><td>Cut counters and markers. Keep the ledger whole. Fold identity slips writing inward. Announce the public type and entry details; only the identity stays hidden. Swap new Fatigue for old at Dawn. Record each waiting grog and any Willing Hand choice on the ledger. Print extra marker and slip pages whenever needed; their printed quantity imposes no game limit.</td></tr>
<tr><td>06 · Quick reference<br>07 · Full rulebook</td><td>Place the two quick-reference pages within reach. The A4 kit includes 00a Learn to Play for a guided first game. Use the full book for ordinary setup and disputed calls. The two longest World Plans use condensed wording on their card faces.</td></tr></table>
<h3>First deal</h3><p>Separate the 19 minor draw cards, shuffle them and deal five to I, II, III, I, II. Shuffle the remaining 25 together, lay out thirteen face up in queue order, and set twelve aside unseen. Follow Setup in the quick reference for the seed, arrivals, hidden placements, opening hands and first Dawn.</p>
<p>Game design, rules and cards by the project contributors. Independent Ars Magica fan work. This kit adapts the 24 November 2026 playtest manuscript. CC BY-SA 4.0. Full attribution and licence appear in the rulebook.</p></section>"""
output('00-Start-here',guide)
