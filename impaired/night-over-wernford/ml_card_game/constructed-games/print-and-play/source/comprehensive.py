"""Emit the A4 comprehensive edition as semantic HTML for the print renderer."""
import re
import subprocess
import sys
from html import escape
from pathlib import Path
from bs4 import BeautifulSoup

here = Path(__file__).resolve().parent
source = here.parents[1] / 'variants/night-over-wernford-playtest-2026-11-24.md'
html = subprocess.check_output(['pandoc', '-f', 'gfm', '-t', 'html5', '--wrap=none'], input=source.read_text(), text=True)
doc = BeautifulSoup(html, 'html.parser')
heads = list(doc.find_all(['h1','h2','h3']))
def named(s):
    return next(h for h in heads if h.get_text()==s)
def links(items):
    return ''.join(f'<a class="entry" href="#{h["id"]}"><span>{escape(h.get_text())}</span><b>00</b></a>' for h in items)
def group(first, stop):
    block=doc.new_tag('section', attrs={'class':'unit'})
    first.insert_before(block)
    node=first
    while node and not stop(node):
        nxt=node.find_next_sibling()
        block.append(node.extract())
        node=nxt
cards=[]
for h in heads:
    nxt=h.find_next_sibling('p')
    if h.name=='h3' and nxt and nxt.find_next_sibling('p') and re.match(r'(Minor|Major)\.',nxt.find_next_sibling('p').get_text()):
        cards.append(h)
        group(h,lambda n:n is not h and n.name in ['h1','h2','h3','hr'])
assert len(cards)==30
for p in list(doc.find_all('p')):
    if not p.strong or not re.match(r'^.+? · ',p.get_text()):continue
    if p.get_text().startswith(p.strong.get_text()+' · '):
        p['class']='profile'
        p.strong['class']='profile-name'
for a in doc.find_all('a',href=True):
    if 'wernford-quick-reference' in a['href']:a['href']='#'+named('Setup + Quick Reference')['id']
chapters=[h for h in heads if re.match(r'^\d+\. ',h.get_text()) and h.name=='h2']
assert len(chapters)==13
references=[named(t) for t in ['Setup','Components','Part Two: Worked Examples','The decks','Starting Troupe crew','Troupe tools','Troupe Plans','World powers','World Plans','Attached permanent cards','World specialists','Holdings','Token-only World powers','Timing and edge cases','Glossary','Setup + Quick Reference','Credits and licence']]
front='<section class="front"><p class="edition">25 November 2026 · Playtest r6</p><h1>Night Over Wernford</h1><p class="subtitle">Comprehensive rules</p><div class="columns"><div><h2>Rules of play</h2>'+links(chapters)+'</div><div><h2>Table references</h2>'+links(references)+'</div></div></section>'
ordered=sorted(cards,key=lambda h:re.sub(r'^(The |A |An )','',h.get_text()))
index='<section class="front"><h1>Situation index</h1><div class="columns"><div>'+links(ordered[:15])+'</div><div>'+links(ordered[15:])+'</div></div></section>'
# Use the width of empty panel-effect columns for the three stage routes.
for card in cards:
    table=card.parent.table
    if all(row.find_all('td')[-1].get_text(strip=True) in ('—','–','-') for row in table.tbody.find_all('tr')):
        for row in table.find_all('tr'):
            row.find_all(['td','th'])[-1].decompose()
        table['class']='routes-only'
    for node in list(table.find_all(string=True)):
        node.replace_with(re.sub(r'\b(Force|Lore|Stealth|Influence|Lockwork|Magic) ([1-3])\b', r'\1 \2', str(node)))
def fragment(markup):
    return BeautifulSoup(markup,'html.parser')
placement=named('The table at a glance')
layout=fragment('<figure class="board"><figcaption>Playing area seen from the Troupe’s seat</figcaption><div class="worldrow"><b>World reserve</b><span>Public queue · next two at the head</span></div><div class="district">'+''.join(f'<span>Situation {i}</span>' for i in range(1,6))+'</div><div class="home"><b>Covenant</b>　Crew · equipment · holdings · waiting grogs</div></figure>')
placement.find_next_sibling('p').insert_after(layout)
hunt=named('The Hunt Crosses Our Bounds')
hunt.parent.append(fragment('<p class="reading"><b>Reading the Hunt at III.</b> The position marker is on the tight row. Read across it for the three stages of tonight’s job. The diamond marks each hard route; check seals before declaring. The District line tells you when the Sadistic Fey entered play.</p>'))
for h in [named('Setup')]+[named('Glossary')]:
    for n in h.find_next_siblings():
        if n.name=='h1': break
        n['class']='setup-block' if h.get_text()=='Setup' else 'glossary-block'
for label in doc.find_all('p'):
    if label.find_next_sibling() and label.find_next_sibling().name=='table':
        label['class']=list(label.get('class',[])) + ['pretable'] if not isinstance(label.get('class'),str) else label['class']+' pretable'
quick=named('Setup + Quick Reference')
quick.insert_after(fragment('<h2>Setup and preparation</h2>'))
night=next(n for n in quick.find_next_siblings('p') if n.get_text().startswith('NIGHT:'))
night.insert_before(fragment('<h2 class="quick-night">Night, Challenges and Aftermath</h2>'))
for h in doc.find_all(re.compile(r'^h[1-6]$')):
    h['aria-label']=h.get_text(' ',strip=True)
front=front.replace('<div class="columns">','<p class="reader">Start with Setup and chapters 1–13 for the rules of play. Use the worked examples to rehearse a Night, and keep the card reference and glossary for lookups during a game.</p><div class="columns">',1)
index=index.replace('<h1>', '<h1 aria-label="Situation index">',1)
css=(here/'comprehensive.css').read_text()
Path(sys.argv[1]).write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Night Over Wernford · Comprehensive rules</title><style>'+css+'</style>'+front+index+'<main>'+str(doc)+'</main></html>')
