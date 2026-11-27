// Every mark in the system, on a 24 × 24 grid, as solid single-ink shapes.
// `rule` is the SVG fill-rule (holes are knocked out with evenodd). Strokes use currentColor.
// The same data is written out as the SVG files under assets/ (see build.mjs).

const star = (() => {
  const cx = 12, cy = 12.6, R = 10.2, r = 4.3, pts = [];
  for (let i = 0; i < 10; i++) {
    const a = (-90 + i * 36) * Math.PI / 180, q = i % 2 ? r : R;
    pts.push((cx + q * Math.cos(a)).toFixed(2) + ' ' + (cy + q * Math.sin(a)).toFixed(2));
  }
  return 'M' + pts.join('L') + 'z';
})();

const disc = (x, y, r) => `M${x} ${y - r}a${r} ${r} 0 1 0 0 ${2 * r}a${r} ${r} 0 1 0 0 ${-2 * r}z`;
const line = (d, w) => `<path d="${d}" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;

export const GLYPHS = {
  // ── Capabilities ─────────────────────────────────────────────────────────
  wiring: { group: 'Capabilities', label: 'Wiring', note: 'A mains plug and its lead.',
    body: `<path d="M8 2.2h2.3v5.6H8zM13.7 2.2H16v5.6h-2.3zM5.4 7.4h13.2v3.8a6.6 6.6 0 0 1-5.5 6.5v1.6a1 1 0 0 0 1 1h5.4v2.3h-5.4a3.3 3.3 0 0 1-3.3-3.3v-1.6a6.6 6.6 0 0 1-5.4-6.5z"/>` },
  privacy: { group: 'Capabilities', label: 'Privacy', note: 'A lock plate with its keyhole.',
    body: `<path d="M8 2h8a3 3 0 0 1 3 3v14a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3V5a3 3 0 0 1 3-3zM12 6.6a2.8 2.8 0 0 0-1.5 5.17L9.5 17.4h5l-1-5.63A2.8 2.8 0 0 0 12 6.6z"/>` },
  voice: { group: 'Capabilities', label: 'Voice', note: 'A speech balloon.',
    body: `<path d="M5 3.5h14a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3h-7.6L6.4 21.6v-4.1H5a3 3 0 0 1-3-3v-8a3 3 0 0 1 3-3z"/>` },
  hands: { group: 'Capabilities', label: 'Hands', note: 'A raised open hand.', rule: 'nonzero',
    body: `<path d="M8.3 4.4a1.3 1.3 0 0 1 2.6 0V12H8.3zM11.4 2.9a1.3 1.3 0 0 1 2.6 0V12h-2.6zM14.5 3.9a1.3 1.3 0 0 1 2.6 0V12h-2.6zM17.6 6.6a1.3 1.3 0 0 1 2.6 0V13h-2.6zM8.3 10.5h11.9V16a6 6 0 0 1-6 6h-.4a5.5 5.5 0 0 1-5.5-5.5z"/>${line('M9 16.6L5.2 12.4', 2.7)}` },
  memory: { group: 'Capabilities', label: 'Memory', note: 'A tape cassette.',
    body: `<path d="M4.5 5h15A2.5 2.5 0 0 1 22 7.5v9a2.5 2.5 0 0 1-2.5 2.5h-15A2.5 2.5 0 0 1 2 16.5v-9A2.5 2.5 0 0 1 4.5 5z${disc(8, 11, 2.4)}${disc(16, 11, 2.4)}M7.4 19l1.5-3h6.2l1.5 3z"/>` },
  signal: { group: 'Capabilities', label: 'Signal', note: 'A transmitter and its waves.',
    body: `<path d="${disc(12, 12, 2.3)}"/>${line('M15.6 7.7a5.6 5.6 0 0 1 0 8.6M8.4 7.7a5.6 5.6 0 0 0 0 8.6M18.5 4.6a9.8 9.8 0 0 1 0 14.8M5.5 4.6a9.8 9.8 0 0 0 0 14.8', 2.2)}` },

  // ── Seats ────────────────────────────────────────────────────────────────
  crew: { group: 'Seats', label: 'Crew', note: 'The tag: a paper label with a string hole. Anything the friends hold.',
    body: `<path d="M9.2 4.5h10.3a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H9.2a2 2 0 0 1-1.54-.72l-4.6-5.5a2 2 0 0 1 0-2.56l4.6-5.5A2 2 0 0 1 9.2 4.5z${disc(8.2, 12, 1.7)}M12.2 9.2h6.3v1.5h-6.3zM12.2 13.3h4.3v1.5h-4.3z"/>` },
  world: { group: 'Seats', label: 'World', note: 'The tube: a 4:3 screen with its tally lamp. Anything the station puts out.',
    body: `<path d="M6.5 5.5h11A4.5 4.5 0 0 1 22 10v6a4.5 4.5 0 0 1-4.5 4.5h-11A4.5 4.5 0 0 1 2 16v-6a4.5 4.5 0 0 1 4.5-4.5z${disc(17.6, 16.2, 1.5)}"/>${line('M12 5.2L8.4 1.9M12 5.2l3.6-3.3', 1.8)}` },

  // ── Route and table marks ────────────────────────────────────────────────
  hard: { group: 'Marks', label: 'Hard route', note: 'The star: the route that stays open when a panel is tight.', rule: 'nonzero',
    body: `<path d="${star}"/>` },
  tight: { group: 'Marks', label: 'Closed while tight', note: 'The dagger: the route that closes when a panel is tight, unless a seal keeps it open.', rule: 'nonzero',
    body: `<path d="M10.9 2h2.2v5h4.7v2.2h-4.7L12.6 22h-1.2L10.9 9.2H6.2V7h4.7z"/>` },
  seal: { group: 'Marks', label: 'Seal', note: 'No entry: the route a seal has shut.',
    body: `<path d="${disc(12, 12, 10)}M6 10.3h12v3.4H6z"/>` },
  supply: { group: 'Marks', label: 'Supply', note: 'The tin: one Supply.',
    body: `<path d="M7 3.5h10a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-13a2 2 0 0 1 2-2zM5 7.6h14v1.5H5zM5 14.9h14v1.5H5z"/>` },
  intel: { group: 'Marks', label: 'Notes', note: 'The eye: Notes, reveals, anything brought to light.',
    body: `<path d="M1.8 12C4.3 7.6 7.8 5.4 12 5.4S19.7 7.6 22.2 12c-2.5 4.4-6 6.6-10.2 6.6S4.3 16.4 1.8 12z${disc(12, 12, 3.6)}${disc(12, 12, 1.5)}"/>` },
  effort: { group: 'Marks', label: 'Effort', note: 'A full pip: one available effort.',
    body: `<path d="${disc(12, 12, 7)}"/>` },
  fatigue: { group: 'Marks', label: 'Fatigue', note: 'A half pip: Fatigue.',
    body: `<path d="${disc(12, 12, 8.2)}${disc(12, 12, 6.2)}M12 5.8a6.2 6.2 0 0 0 0 12.4z"/>` },
  stun: { group: 'Marks', label: 'Called Away', note: 'The bolt: Called Away.', rule: 'nonzero',
    body: `<path d="M13.6 2L5 13.6h5.3L9.4 22 19 10.2h-5.6z"/>` },
  used: { group: 'Marks', label: 'Used', note: 'The tick: used this Night, paid, done.', rule: 'nonzero',
    body: line('M4.8 12.8l4.7 4.7L19.4 6.6', 2.8) },

  // ── Phases ───────────────────────────────────────────────────────────────
  dawn: { group: 'Phases', label: 'Dawn', note: 'A full sun on the horizon, arrow up.', rule: 'nonzero',
    body: `<path d="M2 17.2h20V19H2zM6.6 15.6a5.4 5.4 0 0 1 10.8 0z"/>${line('M12 7.4V2.6M9.6 4.8L12 2.4l2.4 2.4', 1.8)}` },
  day: { group: 'Phases', label: 'Day', note: 'Sun overhead.', rule: 'nonzero',
    body: `<path d="${disc(12, 12, 4.4)}"/>${line('M12 2.2v2.6M12 19.2v2.6M2.2 12h2.6M19.2 12h2.6M5.1 5.1l1.8 1.8M17.1 17.1l1.8 1.8M5.1 18.9l1.8-1.8M17.1 6.9l1.8-1.8', 1.8)}` },
  dusk: { group: 'Phases', label: 'Dusk', note: 'A hollow sun on the horizon, arrow down.',
    body: `<path d="M2 17.2h20V19H2zM6.6 15.6a5.4 5.4 0 0 1 10.8 0zM8.5 15.6h7a3.5 3.5 0 0 0-7 0z"/>${line('M12 2.4v4.8M9.6 5L12 7.4 14.4 5', 1.8)}` },
  night: { group: 'Phases', label: 'Night', note: 'A crescent moon.', rule: 'nonzero',
    body: `<path d="M14.8 2.6A9.6 9.6 0 1 0 21.4 14.6 7.6 7.6 0 0 1 14.8 2.6z"/>` },
  aftermath: { group: 'Phases', label: 'Aftermath', note: 'Tally marks: both seats score together.', rule: 'nonzero',
    body: line('M5 5v14M9.5 5v14M14 5v14M18.5 5v14M2.6 15.4L21 8.6', 1.9) },
};

export const CAPS = {
  wiring: { code: 'Wi', name: 'Wiring' },
  privacy: { code: 'Pr', name: 'Privacy' },
  voice: { code: 'Vo', name: 'Voice' },
  hands: { code: 'Ha', name: 'Hands' },
  memory: { code: 'Me', name: 'Memory' },
  signal: { code: 'Si', name: 'Signal' },
};
