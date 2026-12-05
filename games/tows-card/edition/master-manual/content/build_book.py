"""Stage 3. blocks.json -> manual/book.json: the manual as chapters of typed blocks, with anchors and page references marked.
Editorial decisions live here: which plate goes where (EXTRA_LORE, EXTRA_PROG), captions (BIBLE_CAPS), which sections
open a page, which programmes take two pages, the plates table and colophon added to the credits."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import json, re, html, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'playtest'))
from edition_id import SERIAL, ID, ISSUED

B = json.load(open(paths.BLOCKS))
def txt(h): return html.unescape(re.sub(r'<[^>]+>', '', h))
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

# ---------- plates
art_lines = [l for l in open(paths.ART_TXT).read().split('\n') if l.strip()]
PLATES = {}
for i in range(0, len(art_lines), 2):
    title = re.split(r'\s{2,}', art_lines[i].strip())[0]
    parts = re.split(r'\s{2,}', art_lines[i + 1].strip())
    n = i // 2 + 1
    PLATES[n] = {'n': n, 'title': title, 'source': parts[0], 'by': parts[1], 'licence': parts[2], 'file': 'plates/plate-%02d.jpg' % n}
# captions the project has already written (the rules give 13; the concept bible gives three more)
BIBLE_CAPS = {16: 'You know who has missed the bus before you know their name.',
              17: 'A whole season of the detective show comes in one crate. There’s room on the rack for a local tape.',
              23: 'The early shift gets another morning out of the same closing credits.',
              25: 'There is already a fourth person she would love to ask.'}
# plates the rules do not place yet, and where their subject appears in the rules text
EXTRA_LORE = {16: 'On the Saturday bus you know who usually sits where.', 15: 'turns it upside down in the kitchen', 17: 'Crates of tapes come in'}
EXTRA_PROG = {'P03': 18, 'P16': 19, 'P21': 20, 'P23': 21, 'P28': 22, 'P19': 23, 'P26': 24, 'P24': 25}
used_plates = []
def plate_block(n, caption, size):
    used_plates.append(n)
    cap = caption or BIBLE_CAPS.get(n, '')
    title = PLATES[n]['title']
    if cap.startswith(title + '. '): cap = cap[len(title) + 2:]
    return {'t': 'plate', 'plate': {'n': n, 'title': title, 'caption': cap, 'size': size, 'file': PLATES[n]['file']}}

# ---------- page references
anchors = set()
REF = [(r'RD-(\d+)', lambda m, ctx: 'RD-' + m.group(1)), (r'setup', lambda m, c: 'RP-0'), (r'Dawn', lambda m, c: 'RP-1'), (r'Day', lambda m, c: 'RP-2'),
       (r'Night', lambda m, c: 'RP-4'), (r'Sign-Off', lambda m, c: 'RP-5'), (r'Concessions', lambda m, c: 'concessions'),
       (r'Zones', lambda m, c: 'zones'), (r'Recovery\s+procedure', lambda m, c: 'recovery-procedure'), (r'calls on', lambda m, c: 'cycle-6'),
       (r'glossary', lambda m, c: 'glossary'), (r'name index', lambda m, c: 'name-index'),
       (r'Terms', lambda m, ctx: {'Drive': 'terms-drives', 'Called Away': 'terms-stun'}.get(ctx, 'terms-keywords')),
       (r'(P\d\d)', lambda m, c: m.group(1)), (r'worked Secure \(', lambda m, c: 'what-reaches-the-desk'), (r'Cal’s evening, see', lambda m, c: 'the-first-evening-home'),
       (r'Years later', lambda m, c: 'years-later')]
refs_made = collections.Counter(); refs_missed = []
def link_refs(h, ctx=None):
    def one(m):
        label = m.group(1)
        for pat, fn in REF:
            mm = re.fullmatch(pat, label.strip().rstrip(','))
            if mm:
                a = fn(mm, ctx); refs_made[a] += 1
                return '%s<a class="pref" href="#%s">p.&nbsp;<span class="pn" data-a="%s">%s</span></a>' % (m.group(1) + m.group(2), a, a, m.group(3))
        refs_missed.append(m.group(0)); return m.group(0)
    return re.sub(r'(RD-\d+|setup|Dawn|Day|Night|Sign-Off|Concessions|Zones|Recovery\s+procedure|calls on|glossary|name index|Terms|P\d\d|worked Secure \(|Cal’s evening, see|Years later)(,?\s*)p\.\s+(\d+)', one, h)

# ---------- chapters
chapters = []; cur = None
def chapter(id, title, layout, running=None):
    global cur
    cur = {'id': id, 'title': title, 'layout': layout, 'running': running or title, 'blocks': []}
    chapters.append(cur); anchors.add(id); return cur
def push(b): cur['blocks'].append(b); return b

cards = {'crew': [], 'world': [], 'friends': [], 'powers': [], 'specialists': [], 'holdings': []}
programmes = []; prog = None
index_entries = []
list_open = None
CAPS = 'Wiring|Privacy|Voice|Hands|Memory|Signal'
CODE = {'Wiring': 'Wi', 'Privacy': 'Pr', 'Voice': 'Vo', 'Hands': 'Ha', 'Memory': 'Me', 'Signal': 'Si'}

def card_props(c):
    kind, _, copies = c['typeline'].partition(' · ')
    copies = int(re.search(r'\d+', copies).group(0)) if copies else None
    seat = 'crew' if c['deck'] == 'CREW DECK' else 'world'
    cost = int(re.search(r'\d+', c['cost_text']).group(0))
    text = c['text']
    p = {'seat': seat, 'id': c['id'], 'title': c['title'], 'cost': cost, 'copies': copies, 'revision': SERIAL, 'flavour': c['flavour'] or None, 'src': c['page']}
    kw = []
    # the type the card is played as: its first sentence says so (Tool. / Fixture. / Attachment. / Broadcast. …), else its window
    if kind == 'BROADCAST':
        kw.append('Broadcast'); p['keywords'] = kw
        assert text.startswith('Broadcast. '), text
        p['type'] = 'Reply' if seat == 'crew' else 'Plan'; p['text'] = text[len('Broadcast. '):]
    elif kind == 'TOOL':
        p['type'] = 'Tool'; rest = text[len('Tool. '):]
        m = re.fullmatch(r'((?:%s) \d(?: or (?:%s) \d)*)\.(?: (.*))?' % (CAPS, CAPS), rest)
        assert text.startswith('Tool. ') and m, text
        p['gives'] = ' / '.join(CODE[x.split()[0]] + x.split()[1] for x in m.group(1).split(' or '))
        p['text'] = m.group(2) or None
    elif kind == 'FIXTURE':
        p['type'] = 'Fixture'
        m = re.fullmatch(r'Fixture\. Intervention: (.*?) Drive: (.*?) Anchor: ((?:%s) \d(?: \+ (?:%s) \d)*)\.' % (CAPS, CAPS), text)
        assert m, text
        p['rows'] = [{'label': 'Intervention', 'text': m.group(1)}, {'label': 'Drive', 'text': m.group(2)}, {'label': 'Anchor', 'clauses': ' + '.join(CODE[x.split()[0]] + x.split()[1] for x in m.group(3).split(' + '))}]
    elif kind == 'DAY':
        assert text.startswith('Day. '), text; p['type'] = 'Day'; p['text'] = text[len('Day. '):]
    else:
        p['type'] = {'REPLY': 'Reply', 'PLAN': 'Plan', 'ATTACHMENT': 'Attachment'}[kind]; p['text'] = text
    p['source_text'] = text
    return p

def field(c, label): return next((f['text'].strip() for f in c['fields'] if f['label'] == label), None)
def piece_props(c):
    kind = c['typeline'].lower()
    if kind == 'fixture': kind = 'power'  # engine name; the printed word is Fixture
    if kind == 'friend':
        caps = field(c, 'Capabilities')
        return {'kind': 'friend', 'name': c['title'], 'capabilities': ' + '.join(CODE[x.split()[0]] + x.split()[1] for x in caps.split(', ')), 'caps_text': caps, 'line': field(c, 'At the table'), 'src': c['page']}
    p = {'kind': kind, 'id': c['id'], 'name': c['title'], 'flavour': c['flavour'] or None, 'src': c['page']}
    fac = field(c, 'Desk') or field(c, 'Faction') or field(c, 'Owner/faction')
    p['seat'] = 'crew' if fac == 'Crew' else 'world'
    p['faction'] = fac
    if kind == 'power':
        p['intervention'] = field(c, 'Intervention'); p['drive'] = field(c, 'Drive')
    if kind == 'specialist':
        p['move'] = int(field(c, 'Move')); p['pay'] = int(field(c, 'Pay')); p['effect'] = field(c, 'Stage and effect')
    if kind == 'holding':
        p['hire'] = int(field(c, 'Ask')); p['helper'] = field(c, 'Helper and profile')
    an = field(c, 'Anchor')
    if an:
        assert re.fullmatch(r'(?:%s) \d(?: \+ (?:%s) \d)*' % (CAPS, CAPS), an), an
        p['anchor'] = ' + '.join(CODE[x.split()[0]] + x.split()[1] for x in an.split(' + ')); p['anchor_text'] = an
    assert not c['text'], c
    return p

ROM = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5}
section = None           # current h2 inside the card reference
after_h2_figure = False
i = 0
while i < len(B):
    b = B[i]; k = b['kind']; pg = b['page']
    if k == 'h1':
        title = b['text']
        if title.startswith('The One Who Stayed — '): title = title.split(' — ', 1)[1]
        lay = 'lore' if title in ('Using this book', 'Bellweather') else 'reference' if title == 'Card reference' else 'rules'
        if title == 'Night and sign-off' and chapters[-1]['title'] == 'Setup and table reference':
            push({'t': 'h2', 'id': 'night-and-aftermath', 'text': title, 'major': True}); anchors.add('night-and-aftermath')
        else:
            chapter({'Glossary and table index': 'glossary'}.get(title, slug(title)), title, lay)
        section = None; i += 1; continue
    if cur is None: i += 1; continue
    # the programme reference begins with its "Reading the endings" paragraph
    if cur['id'] == 'card-reference' and k == 'p' and b['html'].startswith('<strong>Reading the endings.</strong>'):
        chapter('programme-reference', 'Program reference', 'programmes'); section = None
    if cur['id'] == 'programme-reference':
        if k == 'h2' and re.match(r'P\d\d — ', b['text']):
            pid, title = b['text'].split(' — ', 1)
            prog = {'t': 'programme', 'id': pid, 'title': title, 'intro': [], 'effects': {}, 'endings': [], 'notes': [], 'plates': [], 'src': pg}
            # a figure placed just before this heading on the same page belongs to it
            if cur['blocks'] and cur['blocks'][-1].get('t') == 'pending-figure': prog['plates'].append(cur['blocks'].pop()['fig'])
            push(prog); anchors.add(pid); programmes.append(prog); mode = 'intro'; i += 1; continue
        if k == 'h2':     # "After a particularly hard game", "Years later"
            prog = None; push({'t': 'h2', 'id': slug(b['text']), 'text': b['text']}); anchors.add(slug(b['text'])); i += 1; continue
        if k == 'figure':
            push({'t': 'pending-figure', 'fig': plate_block(b['plate'], b['caption'], 'side')}); i += 1; continue
        if prog is not None:
            if k == 'h3': mode = {'Panel effects': 'effects', 'Possible endings': 'endings'}[b['text']]; i += 1; continue
            if k == 'table': prog['routes'] = {'t': 'table', 'head': b['head'], 'rows': b['rows'], 'wide': True, 'src': pg}; i += 1; continue
            if k == 'progtable': prog['rows'] = [{'approach': r['cells'][0], 'undertaking': r['cells'][1], 'securing': r['cells'][2]} for r in b['rows']]; assert [r['n'] for r in b['rows']] == list(range(1, len(b['rows']) + 1)); i += 1; continue
            if k == 'p':
                t = txt(b['html'])
                if mode == 'intro':
                    m = re.match(r'(Minor|Major)\. (Finale\. )?Final position (\w+) · (Ratings at (\w+)|Ratings: none) · tight from (\w+) · (?:Familiar from (\w+) · )?Secured (\d) points? · Airs (\d) points? · hard routes: (.*)\.$', t)
                    if m:
                        prog.update(tier=m.group(1) + (' · Finale' if m.group(2) else ''), finale=bool(m.group(2)), final=ROM[m.group(3)], hold=ROM[m.group(5)] if m.group(5) else None, tightFrom=ROM[m.group(6)], familiarFrom=ROM[m.group(7)] if m.group(7) else None, secure=int(m.group(8)), conclusion=int(m.group(9)), meta=t)
                    elif t.startswith('Desk: '):
                        m = re.fullmatch(r'Desk: (.*) · (F\d)\.', t); prog['faction'] = m.group(1) + ' · ' + m.group(2); prog['faction_text'] = t
                    elif t.startswith('Routes: '):
                        names = {}
                        for part in t[len('Routes: '):].rstrip('.').split('. '):
                            stage, _, rest = part.partition(' ')
                            names[stage.lower()] = dict(one.split(': ', 1) for one in rest.split('; '))
                        assert list(names) == ['approach', 'undertaking', 'securing'], (pid, t)
                        prog['routeNames'] = names
                    elif t.startswith('Arrivals: '):
                        m = re.fullmatch(r'Arrivals: (.*?)\. Reward: (.*?)\.?', t); prog['arrivals'] = m.group(1); prog['reward'] = m.group(2); prog['arrivals_text'] = t
                    else: prog['intro'].append(b['html'])
                elif mode == 'effects':
                    m = re.match(r'(I|II|III|IV|V)\. (.*)$', t); assert m, t
                    prog['effects'][ROM[m.group(1)]] = m.group(2)
                elif mode == 'endings':
                    if t.startswith('Program key.'): prog['key'] = t
                    else:
                        m = re.match(r'(Secure|Salvage(?: · [^.]*)?|Airs)\. (.*)$', t, re.S)
                        if m: prog['endings'].append({'kind': {'Se': 'secure', 'Sa': 'salvage', 'Ai': 'conclusion'}[m.group(1)[:2]], 'label': m.group(1), 'text': m.group(2)})
                        else: prog['notes'].append(link_refs(b['html']))
                i += 1; continue
        # prose inside the programme reference, outside a programme (the lead paragraph; the hard-game coda)
    if cur['id'] == 'card-reference':
        if k == 'h2':
            section = b['text']; hid = {'Name index': 'name-index'}.get(section, slug(section))
            push({'t': 'h2', 'id': hid, 'text': section}); anchors.add(hid); i += 1; continue
        if k == 'card':
            tl = b['typeline']
            if b['deck'] in ('CREW DECK', 'WORLD DECK'):
                p = card_props(b); cards['crew' if p['seat'] == 'crew' else 'world'].append(p)
                if not (cur['blocks'] and cur['blocks'][-1]['t'] == 'cards' and cur['blocks'][-1]['seat'] == p['seat']): push({'t': 'cards', 'seat': p['seat'], 'items': []})
                cur['blocks'][-1]['items'].append(p); anchors.add(p['id'])
            else:
                p = piece_props(b)
                grp = {'friend': 'friends', 'power': 'powers', 'specialist': 'specialists', 'holding': 'holdings'}[p['kind']]
                cards[grp].append(p)
                if not (cur['blocks'] and cur['blocks'][-1]['t'] == grp): push({'t': grp, 'items': []})
                cur['blocks'][-1]['items'].append(p)
                p['anchor_id'] = ('friend-' + slug(p['name'])) if p['kind'] == 'friend' else ('dir-' + p['id'] if p['kind'] == 'power' else p['id']); anchors.add(p['anchor_id'])
            i += 1; continue
        if k == 'p' and section == 'Name index':
            m = re.fullmatch(r'(.*?)(?: · ([A-Z]\d\d))?\s*\.{3,}\s*(\d+)', txt(b['html']))
            if m:
                if not index_entries: push({'t': 'index'})
                index_entries.append({'label': m.group(1).strip(), 'code': m.group(2), 'src': int(m.group(3))}); i += 1; continue
    # ---------- generic prose
    if k in ('h2', 'h3'):
        t = b['text']; m = re.match(r'^(R[PD]-\d+) · (.*)$', t)
        blk = {'t': k, 'text': m.group(2) if m else t}
        if m: blk['code'] = m.group(1); blk['id'] = m.group(1)
        else: blk['id'] = slug(t)
        if t == 'Objects, places and memory': blk['id'] = 'zones'
        if 'Cycle 6, The Last Clean Copy' in t: blk['id'] = 'cycle-6'
        if k == 'h3' and ' • ' in t: blk['kicker'] = t.split(' • ', 1)[1]; blk['text'] = t.split(' • ', 1)[0]; blk['full'] = t
        anchors.add(blk['id']); push(blk); list_open = None
    elif k == 'p':
        h = link_refs(b['html'])
        if b.get('indent') and cur['id'] == 'reading-the-board-from-either-side': push({'t': 'annot', 'html': h})        # the two notes under the card-and-panel figure
        elif b.get('indent'): push({'t': 'quote', 'html': h})
        else:
            blk = push({'t': 'p', 'html': h})
            if h.startswith('<strong>Recovery.</strong>') and cur['id'] == 'rules-desk': blk['id'] = 'recovery-procedure'; anchors.add('recovery-procedure')
        list_open = None
    elif k == 'li':
        if not (list_open and list_open['t'] == b['list'] and cur['blocks'][-1] is list_open and (b['list'] == 'ul' or b['n'] == list_open['items'][-1]['n'] + 1)):
            list_open = push({'t': b['list'], 'items': []})
        it = {'html': link_refs(b['html'])}
        if b['list'] == 'ol': it['n'] = b['n']
        t = txt(b['html'])
        for key, a in (('Check. Compare the current route', 'concessions'), ('Drives and breaking.', 'terms-drives'), ('Keywords.', 'terms-keywords'), ('Called Away. Name a nonleader', 'terms-stun')):
            if t.startswith(key) and a not in anchors: it['id'] = a; anchors.add(a)
        list_open['items'].append(it)
    elif k == 'table':
        head = b['head']; rows = b['rows']
        blk = {'t': 'table', 'head': head, 'src': pg}
        if head[0] == 'Term':
            blk['rows'] = [[r[0], link_refs(r[1]), link_refs(r[2], ctx=txt(r[0]))] for r in rows]; blk['wide'] = True; blk['glossary'] = True
        else:
            blk['rows'] = [[link_refs(c) for c in r] for r in rows]
            if len(head) >= 3: blk['wide'] = True
            if head[-1] == 'World' and head[-2] == 'Crew': blk['figures'] = True; blk['wide'] = False
        push(blk); list_open = None
    elif k == 'figure':
        size = 'tall' if b['plate'] in (12, 6, 8) else 'side'
        push(plate_block(b['plate'], b['caption'], size)); list_open = None
    elif k == 'diagram':
        which = {('W01',): 'card-and-panel', ('Public',): 'table-plan', ('1.',): 'cue-sheet'}[(b['text'][0].split()[0].rstrip(':'),)]
        d = push({'t': 'diagram', 'which': which, 'text': b['text']}); list_open = None
        if which == 'cue-sheet':
            joined = []
            for line in b['text']:
                if re.match(r'^\d\. |^(Prevent|Cut Off):', line): joined.append(line)
                elif joined[-1].endswith('-'): joined[-1] = joined[-1][:-1] + line
                else: joined[-1] += ' ' + line
            steps = [{'text': re.sub(r'^\d\. ', '', s)} for s in joined if re.match(r'^\d\. ', s)]
            exits = [s.split(': ', 1) for s in joined if not re.match(r'^\d\. ', s)]
            assert len(steps) == 7 and [e[0] for e in exits] == ['Prevent', 'Cut Off'], joined
            steps[3]['exit'] = exits[0]; steps[4]['exit'] = exits[1]; d['steps'] = steps
    i += 1

# ---------- place the plates the rules have not placed yet
bell = next(c for c in chapters if c['id'] == 'bellweather')
for n, needle in EXTRA_LORE.items():
    for j, blk in enumerate(bell['blocks']):
        if blk['t'] == 'p' and needle in txt(blk['html']):
            bell['blocks'].insert(0 if n == 16 else j + 1, plate_block(n, '', 'wide' if n == 16 else 'side')); break
    else: raise SystemExit('no home for plate %d' % n)
heading = next(j for j, b in enumerate(bell['blocks']) if b.get('id') == 'tonight-s-broadcast')
bell['blocks'].insert(heading + 1, plate_block(9, 'The clinic waiting room before the bus arrives.', 'side'))
for p in programmes:
    if p['id'] in EXTRA_PROG: p['plates'].append(plate_block(EXTRA_PROG[p['id']], '', 'side'))
progch = next(c for c in chapters if c['id'] == 'programme-reference')
assert not any(b['t'] == 'pending-figure' for b in progch['blocks'])

# ---------- name index: the project's own entries, pointed at this book's anchors
by_id = {}
for grp in ('crew', 'world'):
    for c in cards[grp]: by_id[c['id']] = c['id']
for grp in ('powers', 'specialists', 'holdings'):
    for c in cards[grp]: by_id.setdefault(c['id'], c['anchor_id']) if grp != 'powers' else None
dir_power = {c['id']: c['anchor_id'] for c in cards['powers']}
friend = {c['name']: c['anchor_id'] for c in cards['friends']}
for e in index_entries:
    code = e['code']
    if code is None: e['a'] = friend[e['label']]
    elif code.startswith('P'): e['a'] = code
    elif code.startswith('X'): e['a'] = dir_power[code]
    else: e['a'] = by_id[code]
    assert e['a'] in anchors, e

missing = sorted(a for a in refs_made if a not in anchors)
# the two notes printed under the card-and-panel figure travel with it
for ch in chapters:
    out = []
    for blk in ch['blocks']:
        if blk['t'] == 'annot':
            d = next(x for x in reversed(out) if x['t'] == 'diagram' and x['which'] == 'card-and-panel'); d.setdefault('notes', []).append(txt(blk['html']))
        else: out.append(blk)
    ch['blocks'] = out
# a section that holds only a plate gives it the full measure
for ch in chapters:
    bl = ch['blocks']
    for j, blk in enumerate(bl):
        if blk['t'] == 'plate' and j > 0 and bl[j - 1]['t'] == 'h2' and (j + 1 == len(bl) or bl[j + 1]['t'] == 'h2'): blk['plate']['size'] = 'wide'
keys = {p.pop('key') for p in programmes}; assert len(keys) == 1
# three programmes carry more than a page holds (a long opening, four endings, two plates): their endings open a second page
for p in programmes: p['spread'] = p['id'] in ('P05', 'P15', 'P24')
j = next(n for n, blk in enumerate(progch['blocks']) if blk['t'] == 'programme')
progch['blocks'][j:j] = [{'t': 'p', 'html': re.sub(r'^(Program key\.)', r'<strong>\1</strong>', html.escape(keys.pop(), quote=False))}, {'t': 'proglist'}]
for ch in chapters:
    for blk in ch['blocks']:
        if blk['t'] == 'h2' and blk['text'].split(' • ')[0] in ('Crew deck', 'World deck', 'Holdings and their helpers', 'After a particularly hard game', 'Years later'): blk['fresh'] = True
# credits: the project's own paragraphs, then the plates as the art library credits them
cred = next(c for c in chapters if c['id'] == 'credits-and-edition-record')
order = [1] + [n for n in used_plates]
cred['blocks'].append({'t': 'h2', 'id': 'plates', 'text': 'Plates', 'fresh': True})
cred['blocks'].append({'t': 'table', 'head': ['Plate', 'Title', 'Source', 'License', 'Page'], 'plates': True,
                       'rows': [['%02d' % n, html.escape(PLATES[n]['title'], quote=False), html.escape(PLATES[n]['source'], quote=False), PLATES[n]['licence'],
                                 '<a class="pref" href="#plate-%02d">' % n + ('Cover' if n == 1 else '<span class="pn" data-a="plate-%02d">00</span>' % n) + '</a>'] for n in sorted(set(order))]})
cred['blocks'].append({'t': 'p', 'html': 'Plates by ' + html.escape(PLATES[1]['by'], quote=False) + '. Set in Newsreader, Atkinson Hyperlegible Next and Atkinson Hyperlegible Mono, each under the SIL Open Font License 1.1.'})
book = {'cards': cards, 'programmes': programmes, 'meta': {'date': ISSUED, 'rev': ID, 'serial': SERIAL, 'title': 'The One Who Stayed', 'subtitle': 'Comprehensive Rulebook'},
        'chapters': chapters, 'plates': PLATES, 'used_plates': used_plates, 'index': index_entries}
assert not refs_missed and not missing, (refs_missed, missing)
assert sorted([1, *used_plates]) == sorted(PLATES)
assert len(programmes) == 30 and all(p['rows'] and len(p['endings']) >= 3 for p in programmes)
json.dump(book, open(paths.BOOK, 'w'), ensure_ascii=False)
print('chapters:', [(c['id'], len(c['blocks'])) for c in chapters])
print('cards:', {k: len(v) for k, v in cards.items()}, 'programmes:', len(programmes), 'index entries:', len(index_entries))
print('plates used:', sorted(used_plates), 'unused:', sorted(set(PLATES) - set(used_plates)))
print('page refs linked:', sum(refs_made.values()), dict(refs_made)); print('refs missed:', refs_missed, 'anchors missing:', missing)
print('programmes missing fields:', [p['id'] for p in programmes if not all(k in p for k in ('tier', 'faction', 'arrivals', 'rows')) or len(p['endings']) < 3 or not p['intro']])
print('notes:', {p['id']: len(p['notes']) for p in programmes if p['notes']}, 'endings>3:', {p['id']: [e['label'] for e in p['endings']] for p in programmes if len(p['endings']) != 3})
print('effects:', {p['id']: sorted(p['effects']) for p in programmes if p['effects']})
print('prog plates:', {p['id']: [x['plate']['n'] for x in p['plates']] for p in programmes if p['plates']})
