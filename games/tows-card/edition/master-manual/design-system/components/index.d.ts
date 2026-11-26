import type * as React from 'react';

/** The six capabilities. Codes are the two letters printed in routes. */
export type CapabilityKind = 'wiring' | 'privacy' | 'voice' | 'hands' | 'memory' | 'signal';
export type CapabilityCode = 'Wi' | 'Pr' | 'Vo' | 'Ha' | 'Me' | 'Si';
/** A requirement or a contribution: `'Wi3'`, or the parts. */
export type Clause = string | { kind: CapabilityKind | CapabilityCode; level?: 1 | 2 | 3 };
/** Several clauses: `'Wi3 + Pr1'`, or a list. */
export type Clauses = string | Clause[];
export type Seat = 'crew' | 'world';
/** Dial position I to V. Most programmes end at IV. */
export type DialPosition = 1 | 2 | 3 | 4 | 5;
export type Stage = 'approach' | 'undertaking' | 'securing';
export type GlyphName =
  | CapabilityKind | Seat
  | 'hard' | 'tight' | 'seal' | 'supply' | 'intel' | 'effort' | 'fatigue' | 'stun' | 'used'
  | 'dawn' | 'day' | 'dusk' | 'night' | 'aftermath';

export interface GlyphProps {
  /** Which mark. */
  name: GlyphName;
  /** Width and height in px. Default 16. */
  size?: number;
  /** Spoken name, when the mark stands alone. */
  title?: string;
  className?: string;
  style?: React.CSSProperties;
}
export declare function Glyph(props: GlyphProps): React.ReactElement | null;

export interface CapabilityProps {
  kind: CapabilityKind | CapabilityCode;
  level?: 1 | 2 | 3;
  /** `sm` in routes and rules text; `lg` for what a tool or friend gives. */
  size?: 'sm' | 'lg';
  /** For worked examples and digital play. `off` greys a chip on a closed route. */
  state?: 'plain' | 'met' | 'gap' | 'suppressed' | 'off';
  /** Spell the capability out instead of its code. */
  name?: boolean;
  className?: string;
}
export declare function Capability(props: CapabilityProps): React.ReactElement | null;

export interface RouteProps {
  /** The card reference's notation: `'★ A: Wi3 + Pr1'`, `'B†: Ha3'`. */
  notation?: string;
  label?: 'A' | 'B';
  clauses?: Clauses;
  /** The star: stays open when the panel is tight. */
  hard?: boolean;
  /** The dagger: closes when the panel is tight. */
  tight?: boolean;
  /** Shut at the current position. */
  closed?: boolean;
  sealed?: 'shut' | 'open';
  size?: 'sm' | 'lg';
  className?: string;
}
export declare function Route(props: RouteProps): React.ReactElement;

export interface DialProps {
  /** Current position. Leave off on anything printed. */
  position?: DialPosition;
  hold?: DialPosition;
  /** Last position, 3 to 5. Default 4. */
  final?: DialPosition;
  tightFrom?: DialPosition;
  /** `sm` drops the words. */
  size?: 'sm' | 'md';
  className?: string;
}
export declare function Dial(props: DialProps): React.ReactElement;

export interface StampProps {
  /** Whose it is, or that it is live. */
  tone?: 'plain' | 'crew' | 'world' | 'live';
  /** `tag` is a keyword on a card; `stamp` is an outcome or state. */
  variant?: 'tag' | 'stamp';
  dashed?: boolean;
  /** A mark before the word. */
  glyph?: GlyphName;
  children?: React.ReactNode;
  className?: string;
}
export declare function Stamp(props: StampProps): React.ReactElement;

export interface TokenProps {
  kind?: 'supply' | 'intel' | 'effort' | 'fatigue' | 'stun' | 'seal' | 'signal' | 'used' | 'strain' | 'number';
  /** A pile size, a Strain value, or a marker's number. */
  count?: number;
  /** Replaces the word under the glyph. */
  label?: string;
  seat?: Seat;
  tone?: 'live';
  size?: 'sm' | 'md';
  className?: string;
}
export declare function Token(props: TokenProps): React.ReactElement;

export interface TrackProps {
  label?: string;
  /** Default 0. */
  min?: number;
  max: number;
  value: number;
  /** `marker` marks one cell; `fill` fills up to the value. */
  mode?: 'marker' | 'fill';
  seat?: Seat;
  /** Cells from this number on take the tally keyline. */
  alertFrom?: number;
  className?: string;
}
export declare function Track(props: TrackProps): React.ReactElement;

export interface CardRow {
  /** Intervention, Drive, Anchor … */
  label: string;
  /** Rules text; `{Si1}` sets a chip. */
  text?: string;
  /** For an anchor: `'Wi2 + Me1'`. */
  clauses?: Clauses;
}
export interface CardProps {
  seat?: Seat;
  /** `C14`, `W01`. */
  id?: string;
  title?: string;
  /** Supplies. */
  cost?: number;
  /** Tool, Reply, Day, Power, Attachment, Plan. */
  type?: string;
  /** When it is played. Worked out from `type` if left off. */
  when?: 'day' | 'night';
  /** When a Reply opens: `'any attempt'`, `'Securing'`. */
  window?: string;
  keywords?: string[];
  /** What it supplies: `'Pr2'`, or either-or as `'Si2 / Me2'`. */
  gives?: string | Clause[];
  rows?: CardRow[];
  /** Rules text; `{Si1}` sets a chip. */
  children?: React.ReactNode;
  flavour?: string;
  /** One 4:3 picture. */
  art?: string;
  artAlt?: string;
  /** Footer deck name. Defaults to the seat's deck. */
  deck?: string;
  copies?: number;
  revision?: string;
  faceDown?: boolean;
  /** Numbered marker on a face-down card. */
  marker?: number;
  /** Zoom factor; 1 is life size. */
  scale?: number;
  /** Screen-only shadow. */
  onTable?: boolean;
  /** In a reference: run taller than life size so no text is cut. */
  grow?: boolean;
  className?: string;
}
export declare function Card(props: CardProps): React.ReactElement;

export interface FriendCardProps {
  name: string;
  /** `'Wi2 + Si1'`. */
  capabilities: Clauses;
  /** Their sentence from the card reference. */
  line?: string;
  /** Printed tags, if the card carries any. */
  tags?: string[];
  /** Available effort. Default 2. */
  effort?: number;
  effortMax?: number;
  fatigue?: 'new' | 'old';
  stunned?: boolean;
  /** Out on tonight's job. */
  committed?: boolean;
  revision?: string;
  scale?: number;
  onTable?: boolean;
  grow?: boolean;
  className?: string;
}
export declare function FriendCard(props: FriendCardProps): React.ReactElement;

export interface PieceProps {
  kind?: 'power' | 'specialist' | 'holding' | 'helper';
  seat?: Seat;
  /** `X00`, `S10`, `H04`. */
  id?: string;
  name?: string;
  /** Code and name: `'F5 Night Shift'`. */
  faction?: string;
  pay?: number;
  move?: number;
  hire?: number;
  /** The helper a holding hires; `{Ha1}` sets a chip. */
  helper?: string;
  /** A power's Strain, 0 to 3. */
  strain?: number;
  /** Effect text; `{Si1}` sets a chip. */
  text?: string;
  /** `'Si2 + Me1'`. */
  anchor?: Clauses;
  keywords?: string[];
  temporary?: boolean;
  used?: boolean;
  flavour?: string;
  faceDown?: boolean;
  marker?: number;
  scale?: number;
  onTable?: boolean;
  /** In a reference: run taller than the slip so no text is cut. */
  grow?: boolean;
  className?: string;
}
export declare function Piece(props: PieceProps): React.ReactElement;

export interface ProgrammeRow {
  /** Routes in the card reference's notation, A then B. */
  approach: string[];
  undertaking: string[];
  securing: string[];
  /** An ongoing panel effect at this position: the rule alone; `{Si1}` sets a chip. */
  effect?: string;
}
export interface ProgrammePanelProps {
  /** `P02`. */
  id: string;
  title: string;
  tier?: 'Minor' | 'Major' | string;
  /** Code and name: `'F1 Tape Library'`. */
  faction?: string;
  hold?: DialPosition;
  final?: DialPosition;
  tightFrom?: DialPosition;
  /** Crew points for a Secure. */
  secure?: number;
  /** World points for a conclusion. */
  conclusion?: number;
  arrivals?: string;
  reward?: string;
  /** One row per dial position, I first. */
  rows?: ProgrammeRow[];
  /** Current position. Leave off on anything printed. */
  position?: DialPosition;
  /** Which route a seal has shut, by stage. */
  seals?: Partial<Record<Stage, 'A' | 'B'>>;
  /** `slip` is the small draw slip. */
  variant?: 'panel' | 'slip';
  scale?: number;
  onTable?: boolean;
  className?: string;
}
export declare function ProgrammePanel(props: ProgrammePanelProps): React.ReactElement;

export interface PhaseStripProps {
  phase?: 'dawn' | 'day' | 'dusk' | 'night' | 'aftermath';
  cycle?: number;
  /** Cycles in a match. Default 10. */
  of?: number;
  /** Who acts first. Worked out from `cycle` if left off. */
  first?: Seat;
  className?: string;
}
export declare function PhaseStrip(props: PhaseStripProps): React.ReactElement;

export interface WordmarkProps {
  /** Type size in px. Default 72. */
  size?: number;
  /** `pair` is two lines, `stack` three, `line` one. */
  layout?: 'pair' | 'stack' | 'line';
  /** The lantern impression on "Stayed". Off for single-ink printing only. */
  ghost?: boolean;
  /** `glow` for a night block. */
  tone?: 'ink' | 'glow';
  as?: keyof JSX.IntrinsicElements;
  className?: string;
}
export declare function Wordmark(props: WordmarkProps): React.ReactElement;

export interface SluglineProps {
  /** Defaults to the station line. */
  left?: React.ReactNode;
  /** Section for a head, folio for a foot. */
  right?: React.ReactNode;
  position?: 'head' | 'foot';
  className?: string;
}
export declare function Slugline(props: SluglineProps): React.ReactElement;

export interface CalloutProps {
  kind?: 'example' | 'ruling' | 'variant' | 'note';
  title?: string;
  /** The rule it points back to: `'Night, p. 9'`. */
  reference?: string;
  children?: React.ReactNode;
  className?: string;
}
export declare function Callout(props: CalloutProps): React.ReactElement;

export interface HostLineProps {
  /** The words, quotation marks included. */
  children?: React.ReactNode;
  attribution?: string;
  /** `air` sets the words in a tube. */
  variant?: 'page' | 'air';
  className?: string;
}
export declare function HostLine(props: HostLineProps): React.ReactElement;

export interface PlateProps {
  /** The plate's file under Plates. */
  src: string;
  alt?: string;
  /** Its number in the art library. */
  number?: number;
  title?: string;
  /** The caption the project wrote, if any. */
  caption?: string;
  /** `wide` the full measure, `side` about half, `tall` a narrow upright, `full` fills its container. */
  size?: 'wide' | 'side' | 'tall' | 'half' | 'full';
  id?: string;
  className?: string;
}
export declare function Plate(props: PlateProps): React.ReactElement;

export interface ChapterProps {
  title: string;
  /** A line above the title. */
  kicker?: string;
  id?: string;
  className?: string;
}
export declare function Chapter(props: ChapterProps): React.ReactElement;

export type ProseBlock =
  | { t: 'h2'; text: string; code?: string; id?: string }
  | { t: 'h3'; text: string; id?: string }
  | { t: 'p'; html: string; id?: string }
  | { t: 'quote'; html: string }
  | { t: 'ul' | 'ol'; items: Array<{ html: string; n?: number; id?: string }> }
  | { t: 'table'; head?: string[]; rows: string[][]; wide?: boolean; figures?: boolean }
  | { t: 'plate'; plate: PlateProps }
  | { t: 'node'; node: React.ReactNode };
export interface ProseProps {
  blocks: ProseBlock[];
  /** `rules` sets text in `body`; `lore` in `lore-book`. */
  variant?: 'rules' | 'lore';
  columns?: 1 | 2;
  className?: string;
}
export declare function Prose(props: ProseProps): React.ReactElement;

/** `label` replaces the stamp's word; text after ' · ' is set beside the stamp as a qualifier. */
export interface Ending { kind: 'secure' | 'salvage' | 'conclusion'; label?: string; text: string }
export interface EndingsProps {
  secure?: string;
  salvage?: string;
  conclusion?: string;
  /** For a programme with more than three endings. */
  endings?: Ending[];
  /** Set the text in `cell`. */
  compact?: boolean;
  className?: string;
}
export declare function Endings(props: EndingsProps): React.ReactElement;

export interface IndexEntry { label: string; page: number | string; code?: string; href?: string; level?: 0 | 2 }
export interface IndexListProps {
  entries: IndexEntry[];
  columns?: 1 | 2 | 3;
  className?: string;
}
export declare function IndexList(props: IndexListProps): React.ReactElement;

declare global {
  interface Window {
    TOWS: {
      Glyph: typeof Glyph; Capability: typeof Capability; Route: typeof Route; Dial: typeof Dial; Stamp: typeof Stamp; Token: typeof Token; Track: typeof Track;
      Card: typeof Card; FriendCard: typeof FriendCard; Piece: typeof Piece; ProgrammePanel: typeof ProgrammePanel;
      PhaseStrip: typeof PhaseStrip;
      Wordmark: typeof Wordmark; Slugline: typeof Slugline; Callout: typeof Callout; HostLine: typeof HostLine;
      Plate: typeof Plate; Chapter: typeof Chapter; Prose: typeof Prose; Endings: typeof Endings; IndexList: typeof IndexList;
      util: {
        parseClause(c: Clause): { kind: CapabilityKind; level?: number } | null;
        parseClauses(c: Clauses): Array<{ kind: CapabilityKind; level?: number }>;
        parseRoute(notation: string): { label: string; hard: boolean; tight: boolean; clauses: Array<{ kind: CapabilityKind; level?: number }> };
        glyphNames: GlyphName[];
        capabilities: Record<CapabilityKind, { code: CapabilityCode; name: string }>;
      };
    };
  }
}
