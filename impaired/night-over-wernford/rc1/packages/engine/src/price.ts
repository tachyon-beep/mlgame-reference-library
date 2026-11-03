/**
 * Supply prices (manual ch. 12 "Payment order"; DEC-ENGINE-28): start with the declared Supply
 * price, apply the largest applicable Cheap and the largest applicable Costly once each, then stop
 * at 0 and pay once. Modifiers of one kind never add together. Every payment site builds its
 * modifier lists (printed keywords, attachments, global panels, the World's hand-play surcharge)
 * and calls this once.
 */
export interface PriceModifiers {
  cheap?: readonly number[];
  costly?: readonly number[];
}

export function price(base: number, mods: PriceModifiers = {}): number {
  const cheap = Math.max(0, ...(mods.cheap ?? []));
  const costly = Math.max(0, ...(mods.costly ?? []));
  return Math.max(0, base - cheap + costly);
}

/** The World's hand-play surcharge at Night is one Costly 1 modifier (manual ch. 4). */
export const HAND_PLAY_SURCHARGE = 1;
