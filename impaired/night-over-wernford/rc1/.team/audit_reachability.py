#!/usr/bin/env python3
"""RC1.0 content-reachability audit: holdings, faction musters, escalation budgets, rewards, decks."""
import re, pathlib, sys
text = pathlib.Path('manual.md').read_text(); lines = text.split('\n')

# --- holdings table ---
rows=[]; in_tbl=False
for l in lines:
    if l.startswith('| Holding | Side | Faction | Hire | Creates |'): in_tbl=True; continue
    if in_tbl:
        if not l.startswith('|'): break
        c=[x.strip() for x in l.strip('|').split('|')]
        if len(c)>=5 and c[1] in ('World','Troupe'): rows.append((c[0].replace('**',''),c[1]))
routes={n:set() for n,_ in rows}
routes["Greybank's Gatehouse"].add('starting')
for m in re.finditer(r"its muster point, \*([^*]+)\*", text): routes.get(m.group(1).strip(),set()).add('muster arrival')
for m in re.finditer(r"Reward: if (?:Secured|World-concluded), the (?:Troupe|World) gains \*([^*]+)\*", text): routes.get(m.group(1).strip(),set()).add('reward')
m=re.search(r"Create one permanent World holding there, choosing (.+?)\. Create no grog", text)
for n in re.findall(r"\*\*([^*]+)\*\*", m.group(1)): routes.get(n.strip(),set()).add('Establish a Holding')
m=re.search(r"Choose (.+?)\. Gain one token", text)
for n in re.findall(r"\*([^*]+)\*", m.group(1)): routes.get(n.strip(),set()).add('Invitations')
for m in re.finditer(r"Create: If you control no holding named \*([^*]+)\*", text): routes.get(m.group(1).strip(),set()).add('named card')
missing=[n for n,s in routes.items() if not s]
print(f'holdings: {len(rows)} (World {sum(1 for _,s in rows if s=="World")}, Troupe {sum(1 for _,s in rows if s=="Troupe")})')
print('unreachable holdings:', missing if missing else 'none')

# --- faction muster coverage ---
factions=['The Lord\'s Writ','The River','Common Opinion','The Unquiet Dead','The New Mills','The Fae Queen\'s Hunt','The Failing Market','The Commission']
coverage={f:[] for f in factions}; cur=None
for l in lines:
    h=re.match(r'^### (.+)$',l)
    if h: cur=h.group(1)
    if l.startswith('**District.**'):
        for f in factions:
            if f'Faction: **{f}**' in l: coverage[f].append((cur,'its muster point' in l))
print('\nfaction muster coverage:')
bad=0
for f in factions:
    must=[n for n,has in coverage[f] if has]
    if not must: bad+=1
    print(f'  {f}: {must}  (situations: {len(coverage[f])})')
print('factions with no muster arrival:', bad)
# --- budgets, rewards, decks ---
issues=[]; total=0; tier=None
for l in lines:
    h=re.match(r'^### (.+)$',l)
    if h: cur=h.group(1); tier=None
    if l.strip().startswith('**Minor.**'): tier='Minor'
    if l.strip().startswith('**Major.**'): tier='Major'
    if l.startswith('**District.**') and 'Escalation:' in l:
        esc=re.search(r'Escalation: (.+?)(?:\. Reward:|$)',l).group(1)
        entries=re.findall(r'(?:^|; )([IV]+): ([^;]+)',esc); n=len(entries); total+=n
        power=sum(1 for _,e in entries if re.search(r'power token|a power',e))
        if tier=='Minor' and (n>2 or power>0): issues.append((cur,tier,n,power))
        if tier=='Major' and (n>3 or power>1): issues.append((cur,tier,n,power))
rew=re.findall(r'Reward: if (Secured|World-concluded), the (Troupe|World) gains \*([^*]+)\*',text)
print(f'\narrival entries: {total}; budget violations: {issues if issues else "none"}')
print(f'rewards: {len(rew)} (Secured {sum(1 for r in rew if r[0]=="Secured")}, World {sum(1 for r in rew if r[0]=="World-concluded")}); missing holdings: {[n for _,_,n in rew if n not in dict(rows)]}')
# decks
for name in ('Troupe deck','World deck'):
    s=next(i for i,l in enumerate(lines) if l.startswith(f'| {name}'))
    e=next(i for i in range(s,len(lines)) if lines[i].startswith('| **Total**'))
    rr=[[c.strip() for c in lines[i].strip('|').split('|')] for i in range(s+1,e) if lines[i].startswith('|')]
    print(f'{name} copies: {sum(int(c[3]) for c in rr if len(c)>=4 and c[3].isdigit())}')
sys.exit(1 if (missing or bad or issues) else 0)
