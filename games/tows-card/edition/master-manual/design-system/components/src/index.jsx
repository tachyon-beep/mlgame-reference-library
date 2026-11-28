import { Glyph, Capability, Route, Dial, Stamp, Token, Track, parseClause, parseClauses, parseRoute } from './marks.jsx';
import { Card, FriendCard, Piece, ProgrammePanel } from './cards.jsx';
import { PhaseStrip } from './table.jsx';
import { Wordmark, Slugline, Callout, HostLine, Plate, Chapter, Prose, Endings, IndexList } from './book.jsx';
import { GLYPHS, CAPS } from './glyphs.js';

const api = {
  Glyph, Capability, Route, Dial, Stamp, Token, Track,
  Card, FriendCard, Piece, ProgrammePanel,
  PhaseStrip,
  Wordmark, Slugline, Callout, HostLine, Plate, Chapter, Prose, Endings, IndexList,
  util: { parseClause, parseClauses, parseRoute, glyphNames: Object.keys(GLYPHS), capabilities: CAPS },
};

window.TOWS = Object.assign(window.TOWS || {}, api);
