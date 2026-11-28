import { test, expect, type Page } from '@playwright/test';
import { apply, card, ctx, db, started } from '@rc1/testkit';
import { legalCommands, project, reduce, type GameState, type Seat } from '@rc1/engine';
import { declare, activeSit, exactly, placeSpecialist } from '../packages/engine/test/scenario.ts';

/** Exercise the built client against the real reducer; only the socket/HTTP transport is substituted. */
async function openFixture(page: Page, initial: GameState, seat: Seat = 'troupe') {
  let state = initial;
  await page.addInitScript(({ seat }) => {
    sessionStorage.setItem('now.session.v1', JSON.stringify({ gameId: 'review-ui', token: 'fixture-token', seat }));
  }, { seat });
  await page.route('**/api/tables/review-ui', (route) => route.fulfill({ json: { gameId: 'review-ui', started: true, seats: { troupe: 'T', world: 'W' }, phase: state.phase.kind } }));
  await page.routeWebSocket(/\/api\/tables\/review-ui\/socket/, (socket) => {
    const snapshot = () => ({ seq: state.log.seq, state: project(state, seat), legal: legalCommands(ctx, state, seat), deadlineAt: null });
    socket.onMessage((raw) => {
      const message = JSON.parse(String(raw));
      const result = reduce(ctx, state, message.command, seat);
      if (!result.ok) { socket.send(JSON.stringify({ type: 'error', commandId: message.commandId, ...result.error })); return; }
      state = result.state;
      const view = project(state, seat);
      socket.send(JSON.stringify({ type: 'events', commandId: message.commandId, ...snapshot(), events: view.log.events.filter((e: { seq: number }) => e.seq >= message.expectedSeq) }));
    });
    socket.send(JSON.stringify({ type: 'welcome', gameId: 'review-ui', seat, ...snapshot() }));
  });
  await page.goto('/');
  await expect(page.locator('.gamebar')).toContainText('live');
  return () => state;
}

function fullCovenant(plan: string) {
  const s = apply(started(), { type: 'Pass' }, 'world');
  for (const name of ['The Ferrymen', "The Pilgrims' Hostel", 'The Mercenary Hall']) {
    const c = db.cards.find((c) => c.family === 'holding' && c.rulesName === name)!;
    s.covenant.holdings.push({ id: `h-${c.id}`, kind: 'holding', definitionId: c.id, rulesName: c.rulesName, controller: 'troupe', owner: 'troupe', face: 'up', isToken: true });
  }
  s.players.troupe.hand = [card(plan).id];
  return s;
}

test('a card can replace a chosen holding at a full covenant through the card dialog', async ({ page }) => {
  const name = 'Invitations to Unlikely Suppers';
  const initial = fullCovenant(name);
  const read = await openFixture(page, initial);
  await page.locator('.handtile').filter({ hasText: name }).click();
  const dialog = page.getByRole('dialog', { name, exact: true });
  await dialog.getByLabel(`${name} holding`, { exact: true }).selectOption('The Salvage Yard');
  await dialog.getByLabel(`${name} replace holding`).selectOption('h-the-ferrymen');
  await dialog.getByRole('button', { name: 'Play', exact: true }).click();
  await expect.poll(() => read().covenant.holdings.map((h) => h.rulesName)).toContain('The Salvage Yard');
  expect(read().covenant.holdings).toHaveLength(4);
  expect(read().covenant.holdings.some((h) => h.id === 'h-the-ferrymen')).toBe(false);
  expect(read().players.troupe.discard).toContain(card(name).id);
});

test('a card gain can be declined at a full covenant without discarding an existing holding', async ({ page }) => {
  const name = 'Friends at the Archive';
  const initial = fullCovenant(name);
  const holdings = initial.covenant.holdings.map((h) => h.id);
  const read = await openFixture(page, initial);
  await page.locator('.handtile').filter({ hasText: name }).click();
  const dialog = page.getByRole('dialog', { name, exact: true });
  await expect(dialog.getByLabel(`${name} replace holding`)).toHaveValue('');
  await dialog.getByRole('button', { name: 'Play', exact: true }).click();
  await expect.poll(() => read().players.troupe.discard).toContain(card(name).id);
  expect(read().covenant.holdings.map((h) => h.id)).toEqual(holdings);
  await expect(page.locator('.loglist')).toContainText('kept its current holdings');
});

test('a grog with an added holding capability is selectable as a suppression target', async ({ page }) => {
  const initial = declare({ stage: 'approach', route: exactly('stealth 2'), leader: 'bran' }, (s) => {
    placeSpecialist(s, 'The Examiner of Hands');
    activeSit(s).zone.powerSlot = null;
    s.covenant.holdings[0]!.upgrades = [{ capability: 'stealth', level: 1 }];
    s.covenant.grogs.push({ kind: 'grog', id: 'guard', definitionId: 'greybanks-gatehouse-holding', rulesName: 'Guard', controller: 'troupe', owner: 'troupe', face: 'up', isToken: true, capabilities: [{ capability: 'force', level: 1 }] });
    s.night!.carried.push('guard');
  });
  const read = await openFixture(page, initial, 'world');
  await page.getByLabel('Intervention source').selectOption('specialist:test-spec');
  await page.getByLabel('Suppressed carried item').selectOption('guard');
  await page.getByRole('button', { name: 'Declare intervention', exact: true }).click();
  await expect.poll(() => read().pending.attempt?.intervention?.suppress?.targetId).toBe('guard');
});
