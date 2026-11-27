"""Split the World Guide export into a player book + designer appendix (markdown)."""
import re, sys
src, out = sys.argv[1], sys.argv[2]
L = open(src, encoding='utf8').read().splitlines()

# --- split into sections by ### / ## headings
blocks = []  # (heading_line or None, [lines])
cur = [None, []]
for l in L:
    if l.startswith('## ') or l.startswith('### '):
        blocks.append(cur); cur = [l, []]
    else:
        cur[1].append(l)
blocks.append(cur)

APPX_SECTIONS = ['Tone calibration', 'How program endings carry weight', 'Deliberately left open', 'Design idea: the first three nights', 'The opening: Before the Schedule', 'Desks, card factions and World powers', "Editor's notes on this edition"]
appx = []
main = []
for h, body in blocks:
    name = re.sub(r'^#+\s*', '', h or '').replace(' (draft)', '')
    if any(name.startswith(a) for a in APPX_SECTIONS):
        appx.append((h, body)); continue
    main.append([h, body])

def split_row(r): return [c.strip() for c in r.strip().strip('|').split('|')]
def join_row(c): return '| ' + ' | '.join(c) + ' |'

faction_table = []; readings = None
STRIP = re.compile(r' ?\((?:John|draft|v2\.1|restored from v2\.1|approved by John)[^()]*\)')
for blk in main:
    h, body = blk
    nb = []; i = 0
    while i < len(body):
        l = body[i]
        if l.startswith('|'):
            tbl = []
            while i < len(body) and body[i].startswith('|'):
                tbl.append(body[i]); i += 1
            head = split_row(tbl[0])
            if head[:2] == ['Reading', 'What the friends achieve']:
                readings = tbl; continue
            drop = [k for k, c in enumerate(head) if c in ('Status', 'r13 card factions')]
            if 'r13 card factions' in head:
                fi = head.index('r13 card factions')
                faction_table = ['| Desk | r13 card factions |', '| --- | --- |'] + \
                    [join_row([split_row(r)[0], split_row(r)[fi]]) for r in tbl[2:]]
            if drop:
                tbl = [join_row([c for k, c in enumerate(split_row(r)) if k not in drop]) for r in tbl]
            nb += [re.sub(r'^(\| [^|]*?) \(F\d\) \|', r'\1 |', STRIP.sub('', r)) for r in tbl]
            continue
        l = STRIP.sub('', l)
        l = l.replace('Anything marked *draft* is a proposal still waiting on a decision. ', '')
        l = l.replace('These notes are proposals: they give', 'They give')
        l = l.replace(' The other readings below remain candidates and can be combined with it.', '')
        l = l.replace('*Proposed catalyst:*', '*Where it came from:*')
        l = re.sub(r' \(What makes this land:[^)]*\)', '', l)
        l = l.replace('The leading reading is the bargain, and it is dark.', 'The Crew win is a bargain, and it is dark.')
        l = l.replace(' This table is a proposal for John to react to.', '')
        l = l.replace('in section 8', 'in the designer appendix')
        l = l.replace('Section 8 is reference: who\'s who, places, rules words, deliberate mysteries and what this edition changed.', 'Section 8 is reference: who\'s who and the rules words. A short appendix for designers closes the book.')
        l = l.replace(' The r13 cards still print the old faction names (F1 to F8); the Desk column shows where each now belongs.', '')
        l = l.replace('The Host has one card, X01, which used to belong to the Reunion Committee. Otherwise', 'The Host has one card of its own, X01. Otherwise')
        l = l.replace(' (P02 in r13)', '')
        nb.append(l); i += 1
    blk[0] = STRIP.sub('', h) if h else h
    blk[1] = nb

# heading tidy
for blk in main:
    if blk[0]:
        blk[0] = blk[0].replace(' (World powers in r13)', '')

res = []
for h, body in main:
    if h and h.startswith('### Credits'):
        credits = (h, body); continue
    if h: res.append(h)
    res += body
res += ['', '## Appendix: notes for designers', '',
        'This appendix is for writers and designers. It records decisions, open questions and design ideas that sit behind the setting. Players can skip it.', '']
if faction_table: res += ['### Desks and r13 card factions', '', 'The r13 cards still print eight factions. Each now belongs to one of the station\'s desks.', ''] + faction_table + ['']
if readings:
    res += ['### Other readings of a Crew win', '', 'The bargain is the reading the setting uses. These others were considered and can be combined with it.', ''] + readings + ['']
for h, body in appx:
    res.append(h); res += body
res.append(credits[0]); res += credits[1]
open(out, 'w', encoding='utf8').write('\n'.join(res) + '\n')
print('ok', len(res))
