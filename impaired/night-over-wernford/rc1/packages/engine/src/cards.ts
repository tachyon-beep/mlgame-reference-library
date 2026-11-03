import type { PlayerState, PreparedPlan } from './types.ts';

/** Remove exactly one copy of a definition from a hand, unlike filter(() => !== id). */
export function takeFromHand(player: PlayerState, cardId: string): boolean {
  const index = player.hand.indexOf(cardId);
  if (index < 0) return false;
  player.hand.splice(index, 1);
  return true;
}

/** Find a prepared Plan by per-copy id, falling back to the card id for older states/commands. */
export function findPreparedPlan(player: PlayerState, id: string): PreparedPlan | undefined {
  return player.preparedPlans.find((p) => p.instanceId === id)
    ?? player.preparedPlans.find((p) => p.cardId === id);
}
