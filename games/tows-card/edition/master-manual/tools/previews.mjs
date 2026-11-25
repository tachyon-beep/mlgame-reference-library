// Write components/<Comp>/preview.html for every component.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = `${path.dirname(path.dirname(fileURLToPath(import.meta.url)))}/design-system/components`;

const page = (name, marker, script, extra = '') => `<!-- @dsCard ${marker} -->
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>${name} — preview</title>${extra}</head>
<body>
<div id="root"></div>
<script>
  var T = window.TOWS, h = React.createElement;
  ReactDOM.createRoot(document.getElementById('root')).render(
${script.trim().split('\n').map((l) => '    ' + l).join('\n')}
  );
</script>
</body>
</html>
`;

const P = {};

P.Glyph = ['group="Marks" height=250 width=840', `
h('div', { className: 'tows-stage tows-stage--col' },
  [['Capabilities', ['wiring', 'privacy', 'voice', 'hands', 'memory', 'signal']],
   ['Seats', ['crew', 'world']],
   ['Table', ['hard', 'tight', 'seal', 'supply', 'intel', 'effort', 'fatigue', 'stun', 'used']],
   ['Phases', ['dawn', 'day', 'dusk', 'night', 'aftermath']]].map(function (g) {
    return h('div', { key: g[0], style: { display: 'flex', alignItems: 'center', gap: 'var(--space-4)' } },
      h('span', { className: 'slug', style: { width: 96, textTransform: 'uppercase', color: 'var(--ink-soft)' } }, g[0]),
      g[1].map(function (n) {
        return h('span', { key: n, style: { display: 'inline-flex', flexDirection: 'column', alignItems: 'center', gap: 'var(--space-1)', width: 56 } },
          h(T.Glyph, { name: n, size: 24, title: n }),
          h('span', { className: 'slug', style: { color: 'var(--ink-soft)' } }, n));
      }));
  }))
`];

P.Capability = ['group="Marks" height=150 width=760', `
h('div', { className: 'tows-stage tows-stage--col' },
  h('div', { style: { display: 'flex', gap: 'var(--space-2)', alignItems: 'center' } },
    ['Wi3', 'Pr1', 'Vo2', 'Ha3', 'Me1', 'Si2'].map(function (c) { var p = T.util.parseClause(c); return h(T.Capability, { key: c, kind: p.kind, level: p.level }); })),
  h('div', { style: { display: 'flex', gap: 'var(--space-2)', alignItems: 'center' } },
    h(T.Capability, { kind: 'wiring', level: 2, size: 'lg', name: true }),
    h(T.Capability, { kind: 'signal', level: 1, size: 'lg', name: true }),
    h(T.Capability, { kind: 'privacy', level: 1, size: 'lg' }),
    h(T.Capability, { kind: 'memory', level: 1, size: 'lg' })),
  h('div', { style: { display: 'flex', gap: 'var(--space-2)', alignItems: 'center' } },
    h(T.Capability, { kind: 'wiring', level: 3, state: 'met' }),
    h(T.Capability, { kind: 'privacy', level: 1, state: 'gap' }),
    h(T.Capability, { kind: 'hands', level: 2, state: 'suppressed' }),
    h('span', { className: 'slug', style: { color: 'var(--ink-soft)', textTransform: 'uppercase' } }, 'met · gap · suppressed')))
`];

P.Route = ['group="Marks" height=130 width=760', `
h('div', { className: 'tows-stage tows-stage--col' },
  h(T.Route, { notation: '★ A: Wi3 + Pr1' }),
  h(T.Route, { notation: 'B†: Ha3' }),
  h(T.Route, { notation: 'B†: Si2 + Ha2 + Pr1', closed: true }),
  h(T.Route, { notation: 'A: Me3', sealed: 'shut' }))
`];

P.Dial = ['group="Marks" height=120 width=820', `
h('div', { className: 'tows-stage', style: { alignItems: 'flex-start', gap: 'var(--space-12)' } },
  h(T.Dial, { hold: 3, final: 4, tightFrom: 3 }),
  h(T.Dial, { position: 4, hold: 4, final: 5, tightFrom: 2 }),
  h(T.Dial, { size: 'sm', position: 2, hold: 3, final: 4 }))
`];

P.Stamp = ['group="Marks" height=110 width=760', `
h('div', { className: 'tows-stage tows-stage--col' },
  h('div', { style: { display: 'flex', gap: 'var(--space-2)', alignItems: 'center' } },
    h(T.Stamp, { tone: 'crew' }, 'Secured'),
    h(T.Stamp, { dashed: true }, 'Salvaged'),
    h(T.Stamp, { tone: 'world' }, 'Concluded'),
    h(T.Stamp, { tone: 'live' }, 'Due')),
  h('div', { style: { display: 'flex', gap: 'var(--space-2)', alignItems: 'center' } },
    h(T.Stamp, { variant: 'tag' }, 'Broadcast'),
    h(T.Stamp, { variant: 'tag' }, 'Fleeting'),
    h(T.Stamp, { variant: 'tag' }, 'Potent 2'),
    h(T.Stamp, { variant: 'tag', dashed: true }, 'Temporary'),
    h(T.Stamp, { variant: 'tag', glyph: 'used' }, 'Used'),
    h(T.Stamp, { variant: 'tag', tone: 'world', glyph: 'world' }, 'World first')))
`];

P.Token = ['group="Marks" height=130 width=1040', `
h('div', { className: 'tows-stage tows-stage--tight', style: { alignItems: 'center' } },
  h(T.Token, { kind: 'supply', count: 5 }),
  h(T.Token, { kind: 'intel', seat: 'crew', count: 2 }),
  h(T.Token, { kind: 'signal', seat: 'crew', count: 2 }),
  h(T.Token, { kind: 'fatigue', seat: 'crew', label: 'New' }),
  h(T.Token, { kind: 'stun' }),
  h(T.Token, { kind: 'seal', seat: 'world' }),
  h(T.Token, { kind: 'strain', count: 3, tone: 'live', label: 'Broken' }),
  h(T.Token, { kind: 'number', count: 1, seat: 'world' }),
  h(T.Token, { kind: 'effort', seat: 'crew', size: 'sm' }),
  h(T.Token, { kind: 'used', size: 'sm' }))
`];

P.Track = ['group="Marks" height=160 width=760', `
h('div', { className: 'tows-stage tows-stage--col' },
  h(T.Track, { label: 'Cues', min: 1, max: 6, value: 3, mode: 'fill' }),
  h(T.Track, { label: 'Crew', min: 0, max: 10, value: 8, seat: 'crew', alertFrom: 10 }),
  h(T.Track, { label: 'World', min: 0, max: 10, value: 7, seat: 'world', alertFrom: 10 }),
  h(T.Track, { label: 'Strain', min: 0, max: 3, value: 2, alertFrom: 3 }))
`];

P.Card = ['group="Cards" height=370 width=1080', `
h('div', { className: 'tows-stage' },
  h(T.Card, { seat: 'crew', id: 'C03', title: 'Isolated Recorder', cost: 2, type: 'Tool', gives: 'Pr2', copies: 1, revision: 'r10', art: '/_blob/f5873768b2edb5f4e75ac844a634e171', artAlt: 'Two tape reels on a library desk',
    flavour: 'Eli pulls the return lead and runs the recorder on its battery. Someone in the next room can watch the studio meter sit still.' }),
  h(T.Card, { seat: 'crew', id: 'C10', title: 'Stay Through the Credits', cost: 2, type: 'Reply', window: 'Securing', keywords: ['Broadcast'], gives: 'Si2 / Me2', copies: 2, revision: 'r10',
    flavour: 'A caller stays on air through the closing music. They can listen for the last cue or catch a name just before the picture fades.' },
    'During Securing only: Reply on the stage or an anchor. External {Si2} or {Me2}.'),
  h(T.Card, { seat: 'world', id: 'W01', title: 'The Red Tally Light', cost: 2, type: 'Power', copies: 1, revision: 'r10',
    rows: [{ label: 'Intervention', text: 'Add {Si1}.' }, { label: 'Drive', text: 'Crew transmits.' }, { label: 'Anchor', clauses: 'Wi2 + Me1' }],
    flavour: 'The red light comes on and somebody at the desk wants proof of what’s going out.' }),
  h(T.Card, { seat: 'world', faceDown: true, marker: 1 }))
`];

P.FriendCard = ['group="Cards" height=370 width=1080', `
h('div', { className: 'tows-stage' },
  h(T.FriendCard, { name: 'Tessa', capabilities: 'Wi2 + Si1', line: 'She labels every lead at both ends.', revision: 'r10' }),
  h(T.FriendCard, { name: 'Mara', capabilities: 'Si2 + Me1', tags: ['Tuner'], effort: 1, committed: true, line: 'The Host still answers when she dials the old number.', revision: 'r10' }),
  h(T.FriendCard, { name: 'Devon', capabilities: 'Me2 + Ha1', effort: 0, fatigue: 'new', line: 'He knows which episode had the paper window.', revision: 'r10' }),
  h(T.Card, { seat: 'crew', faceDown: true }))
`];

P.Piece = ['group="Cards" height=280 width=1080', `
h('div', { className: 'tows-stage' },
  h(T.Piece, { kind: 'power', seat: 'world', id: 'X00', name: 'The Archivist', faction: 'F1 Tape Library', strain: 1,
    text: 'Intervention: add {Pr1}. Drive: commit Hands.', anchor: 'Si2 + Me1' }),
  h(T.Piece, { kind: 'specialist', seat: 'world', id: 'S10', name: 'Overnight Projectionist', faction: 'F5 Night Shift', pay: 1, move: 1,
    text: 'Securing: add {Si1}.', anchor: 'Vo1 + Me1' }),
  h(T.Piece, { kind: 'holding', seat: 'world', id: 'H04', name: 'Overnight Phone Room', faction: 'F5 Night Shift', hire: 1, temporary: true,
    helper: 'Night Operator', flavour: 'The Overnight Phone Room keeps a log for the morning shift.' }),
  h(T.Piece, { kind: 'holding', seat: 'crew', id: 'H14', name: 'Loading-Door Rota', hire: 1, helper: 'Porter: {Ha1}',
    flavour: 'Nadia knows who still has a key to the loading door.' }),
  h(T.Piece, { seat: 'world', faceDown: true, marker: 1 }))
`];

const P02 = `{ id: 'P02', title: 'The Last Clean Copy', tier: 'Minor', faction: 'F1 Tape Library', hold: 3, final: 4, tightFrom: 3, secure: 2, conclusion: 2,
    arrivals: 'II: F1 helper', reward: 'H16 if Secured',
    rows: [
      { approach: ['★ A: Wi2 + Pr1', 'B†: Ha3'], undertaking: ['★ A: Me3', 'B†: Si2 + Wi1'], securing: ['★ A: Ha2 + Me1', 'B†: Pr2 + Si1'] },
      { approach: ['★ A: Wi3 + Pr1', 'B†: Ha3'], undertaking: ['★ A: Me3', 'B†: Si2 + Wi1'], securing: ['★ A: Ha2 + Me1', 'B†: Pr2 + Si1'] },
      { approach: ['★ A: Wi3 + Pr1', 'B†: Ha3'], undertaking: ['★ A: Me3', 'B†: Si2 + Wi1'], securing: ['★ A: Ha3 + Me1', 'B†: Pr2 + Si1'] },
      { approach: ['★ A: Wi3 + Pr1', 'B†: Ha3'], undertaking: ['★ A: Me3', 'B†: Si2 + Wi1'], securing: ['★ A: Ha3 + Me1', 'B†: Pr2 + Si1'] }
    ] }`;

P.ProgrammePanel = ['group="Cards" height=430 width=800', `
h('div', { className: 'tows-stage' },
  h(T.ProgrammePanel, Object.assign(${P02}, { position: 3 })),
  h(T.ProgrammePanel, { variant: 'slip', id: 'P19', title: 'The Endless Playout', tier: 'Major', faction: 'F3 Engineering', hold: 3, final: 4, tightFrom: 2, secure: 2, conclusion: 2 }))
`];

P.PhaseStrip = ['group="Table" height=80 width=760', `
h('div', { className: 'tows-stage' },
  h(T.PhaseStrip, { phase: 'night', cycle: 5 }))
`];

P.Wordmark = ['group="Book" height=200 width=760', `
h('div', { className: 'tows-stage', style: { alignItems: 'flex-end', gap: 'var(--space-12)' } },
  h(T.Wordmark, { size: 72 }),
  h(T.Wordmark, { size: 28, layout: 'line' }))
`];

P.Slugline = ['group="Book" height=110 width=760', `
h('div', { className: 'tows-stage tows-stage--col', style: { alignItems: 'stretch', gap: 'var(--space-6)' } },
  h(T.Slugline, { right: 'Rules of play' }),
  h(T.Slugline, { position: 'foot', left: '25 November 2026 / r10', right: '6' }))
`];

P.Callout = ['group="Book" height=330 width=760', `
h('div', { className: 'tows-stage tows-stage--col', style: { gap: 'var(--space-6)' } },
  h(T.Callout, { kind: 'example', title: 'The Last Clean Copy at III', reference: 'Night, p. 9' },
    h('p', null, 'Tessa leads with Wiring 2. She pushes for Wiring 3 and uses the Isolated Recorder’s Privacy 2 to meet Privacy 1. That clears Approach.')),
  h(T.Callout, { kind: 'variant', title: 'Face-up station personnel' },
    h('p', null, 'Agree before setup. Place all World powers and specialists face up, including free specialists and later deployments.')))
`];

P.HostLine = ['group="Book" height=300 width=760', `
h('div', { className: 'tows-stage tows-stage--col', style: { gap: 'var(--space-6)' } },
  h(T.HostLine, { variant: 'air', attribution: 'The invitation' }, '“Hello, Mara. We left the kitchen light on for you. You don’t have to tell us where you’ve been.”'),
  h(T.HostLine, { attribution: 'Sam, in the booth' }, '“She gets to finish.”'))
`];

P.Plate = ['group="Book" height=330 width=760', `
h('div', { className: 'tows-stage', style: { alignItems: 'flex-start' } },
  h('div', { style: { width: 380 } }, h(T.Plate, { src: '/_blob/fd173d07df03f746d72ac0e0f56b0f3c', number: 16, title: 'The usual seats', caption: 'You know who has missed the bus before you know their name.', size: 'full' })),
  h('div', { style: { width: 170 } }, h(T.Plate, { src: '/_blob/6103d484f373463d7688a940df5fceb6', number: 12, title: 'Behind the dryers', caption: 'Bellweather’s old cable counter is a laundromat now.', size: 'full' })))
`];

P.Chapter = ['group="Book" height=110 width=760', `
h('div', { className: 'tows-stage tows-stage--col', style: { alignItems: 'stretch' } },
  h(T.Chapter, { title: 'Rules of play' }))
`];

P.Prose = ['group="Book" height=330 width=760', `
h('div', { className: 'tows-stage tows-stage--col', style: { alignItems: 'stretch' } },
  h(T.Prose, { columns: 2, blocks: [
    { t: 'h2', code: 'RP-3', text: 'Dusk' },
    { t: 'p', html: 'Each player with more than seven cards secretly chooses enough cards to discard down to seven. Discard together. The crew may now spend Intel, then either decline the Night or commit to a job.' },
    { t: 'p', html: 'To commit, name one live programme and one to three friends with available effort. Choose up to two carried items in any mix of deployed tools and waiting helpers.' },
    { t: 'h3', text: 'Resets and income' },
    { t: 'ul', items: [{ html: 'Reset once-per-Night uses, each power’s Drive and the World’s daily Steer. Clear Stun.' }, { html: 'Turn all Fatigue old. Raise each friend’s effort to 2, or to 1 if fatigued.' }] },
    { t: 'table', head: ['Crew', 'Spend one Day action to…'], rows: [['Tune', 'Pay 2 Supplies and 1 effort from a friend with Signal. Gain 1 signal reserve.'], ['Rest', 'Pay 1 Supply, remove a friend’s Fatigue and restore 1 effort up to 2.']] },
    { t: 'p', html: '<strong>Hidden and shown.</strong> A World figure whose identity is unknown may enter hidden. A named public arrival enters face up.' }
  ] }))
`];

P.Endings = ['group="Book" height=180 width=760', `
h('div', { className: 'tows-stage tows-stage--col', style: { alignItems: 'stretch' } },
  h(T.Endings, {
    secure: 'The guests get to say hello on air. As the applause dies the chair reads the name she has kept under her thumb.',
    salvage: 'The chair gets the microphone back and the speaker gets her turn. Half the room is pulling on coats.',
    conclusion: 'The viewers finally see the old guests together. When the chair looks for her next speaker, the woman’s seat is empty.' }))
`];

P.IndexList = ['group="Book" height=140 width=760', `
h('div', { className: 'tows-stage tows-stage--col', style: { alignItems: 'stretch' } },
  h(T.IndexList, { columns: 2, entries: [
    { label: 'Rules of play', page: 9, level: 0 }, { label: 'RP-1 · Dawn', page: 9, level: 2 }, { label: 'RP-4 · Night', page: 12, level: 2 },
    { label: 'A Note in the Switchboard Book', code: 'C15', page: 41 }, { label: 'The Last Clean Copy', code: 'P02', page: 58 }, { label: 'The Red Tally Light', code: 'W01', page: 43 }, { label: 'Devon', page: 47 }
  ] }))
`];

for (const [name, [marker, script]] of Object.entries(P)) {
  fs.mkdirSync(`${root}/${name}`, { recursive: true });
  fs.writeFileSync(`${root}/${name}/preview.html`, page(name, marker, script));
}
console.log(Object.keys(P).length, 'previews written');
