import { test, expect, type Page, type BrowserContext } from '@playwright/test';

// Client vectors are claimed ONLY in test titles (scripts/vector-coverage.mjs counts titles), and only
// on the test whose assertions exercise them. Contexts opt into the socket-drop test hook below.

/** A Situation zone's accessible name starts with its printed name, then its state (UX-A11Y-05). */
const zoneName = (printed: string) => new RegExp(`^${printed.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}, `);

async function newContext(browser: any, options: Record<string, unknown> = {}): Promise<BrowserContext> {
  const ctx: BrowserContext = await browser.newContext(options);
  await ctx.addInitScript(() => { (window as any).__NOW_TEST__ = true; });
  return ctx;
}

async function createAndStart(browser: any, opts: { dev?: boolean } = {}): Promise<{ host: Page; world: Page; hostCtx: BrowserContext; worldCtx: BrowserContext }> {
  const hostCtx = await newContext(browser);
  const worldCtx = await newContext(browser);
  const host = await hostCtx.newPage();
  const world = await worldCtx.newPage();
  const home = opts.dev ? '/?dev=1' : '/';
  await host.goto(home);
  await expect(host.getByRole('heading', { name: /Night Over Wernford/i })).toBeVisible();
  const name = host.getByLabel('Display name');
  await name.fill('Troupe Player');
  await host.getByRole('button', { name: 'Create', exact: true }).click();
  await expect(host.getByText(/Waiting for the table/)).toBeVisible();
  const gameId = (await host.locator('p:has-text("Game id") code').textContent())!.trim();
  const invite = (await host.locator('p:has-text("Invite code") code').textContent())!.trim();
  expect(gameId.length).toBeGreaterThan(10);
  expect(invite.length).toBeGreaterThan(3);

  await world.goto(home);
  await world.getByRole('tab', { name: 'Join with invite' }).click();
  await world.getByLabel('Display name').fill('World Player');
  await world.getByLabel('Game id').fill(gameId);
  await world.getByLabel('Invite code').fill(invite);
  await world.getByRole('button', { name: 'Join', exact: true }).click();
  await expect(world.getByText(/Waiting for the table/)).toBeVisible();
  await host.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  await expect(world.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  await expect(host.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  return { host, world, hostCtx, worldCtx };
}

test('CLIENT-UX-VEC-01 CLIENT-UX-VEC-02 CLIENT-UX-VEC-08 CLIENT-UX-VEC-09 CLIENT-UX-VEC-11 CLIENT-UX-VEC-13 CLIENT-UX-VEC-14 CLIENT-UX-VEC-17 CLIENT-UX-VEC-20 create, join, start and play through setup into the first Day', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  const names = await nameIndex(world);
  // VEC-08: the dealt Situations render in deal order, each with its printed name and position.
  const dealt = (await seatState(world)).situations.filter((x: any) => x.live !== false);
  const articles = world.locator('.situations .situation');
  await expect(articles).toHaveCount(dealt.length);
  for (let i = 0; i < dealt.length; i++) {
    await expect(articles.nth(i)).toHaveAttribute('aria-label', zoneName(names[dealt[i].definitionId]!));
    await expect(articles.nth(i).locator('.sittop strong')).toHaveText(ROMAN[dealt[i].position]!);
  }
  // VEC-09: every seeded power is shown in its Situation's power slot with Strain.
  const seeded = dealt.filter((x: any) => x.zone.powerSlot);
  expect(seeded.length).toBeGreaterThan(0);
  for (const sit of seeded) await expect(world.getByRole('article', { name: zoneName(names[sit.definitionId]!) })).toContainText(/Power.+Strain \d/);
  // VEC-11: one face-up opening placement lands where the state says, and uses up one placement.
  const before = await seatState(world);
  const supportIds = (st: any) => new Set(st.situations.flatMap((x: any) => x.zone.support.map((r: any) => r.id)));
  const beforeIds = supportIds(before);
  await world.getByRole('button', { name: 'Place face up' }).click();
  await expect(world.locator('.loglist')).toContainText(/Specialist Placed/, { timeout: 10_000 });
  const after = await seatState(world);
  expect(after.pending.setup.placementsLeft).toBe(before.pending.setup.placementsLeft - 1);
  const placedAt = after.situations.find((x: any) => x.zone.support.some((r: any) => !beforeIds.has(r.id)));
  const placed = placedAt.zone.support.find((r: any) => !beforeIds.has(r.id));
  expect(placed.face).toBe('up');
  // (The zone may already hold a same-named specialist from an escalation arrival: count them all.)
  const sameName = placedAt.zone.support.filter((r: any) => r.rulesName === placed.rulesName).length;
  await expect(world.getByRole('article', { name: zoneName(names[placedAt.definitionId]!) }).locator('.zonegrid .pill', { hasText: placed.rulesName })).toHaveCount(sameName);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  // VEC-13/14: both seats' resources and hand counts match the server; World acts first.
  await expect(world.locator('.gamebar')).toContainText('active world');
  const day = await seatState(world);
  for (const seat of ['troupe', 'world'] as const) {
    const p = day.players[seat];
    const panel = world.locator('.player').filter({ hasText: seat === 'troupe' ? 'Troupe' : 'World' });
    await expect(panel.locator('span', { hasText: 'Supplies' }).locator('b')).toHaveText(String(p.resources.supplies));
    await expect(panel).toContainText(`Hand ${p.handCount ?? p.hand.length}`);
  }
  await expect(world.locator('.handtile')).toHaveCount(day.players.world.hand.length);
  // VEC-17: Gain Supplies updates the visible total to the server's new value.
  const suppliesBefore = day.players.world.resources.supplies;
  await world.getByRole('button', { name: 'Gain Supplies' }).click();
  await expect(world.locator('.loglist')).toContainText(/Supplies Gained/, { timeout: 10_000 });
  const suppliesAfter = (await seatState(world)).players.world.resources.supplies;
  expect(suppliesAfter).toBeGreaterThan(suppliesBefore);
  await expect(world.locator('.player').filter({ hasText: 'World' }).locator('span', { hasText: 'Supplies' }).locator('b')).toHaveText(String(suppliesAfter));
  await expect(world.locator('.loglist')).toContainText(`Supplies Gained — World gained ${suppliesAfter - suppliesBefore} Supplies.`);
  // two consecutive passes end Day (Gain Supplies left it as the Troupe's turn).
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  await host.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(world.locator('.gamebar')).toContainText('active world', { timeout: 10_000 });
  await world.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(world.locator('.gamebar')).toContainText(/dusk/i, { timeout: 10_000 });
  await hostCtx.close();
  await worldCtx.close();
});

test('CLIENT-UX-VEC-15 reload during setup restores the board, the setup step and the event log', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  // The World places one of its opening specialists, then both tabs reload mid-setup.
  await world.getByRole('button', { name: 'Place face up' }).click();
  await expect(world.locator('.loglist')).toContainText(/Specialist Placed/, { timeout: 10_000 });
  await host.reload();
  await world.reload();
  await expect(host.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  await expect(host.locator('.gamebar')).toContainText(/setup/i);
  // The setup step comes from the snapshot: the World still has its placement controls, the Troupe waits.
  await expect(world.getByRole('button', { name: 'Finish placement' })).toBeVisible({ timeout: 20_000 });
  await expect(host.getByText(/World is placing/)).toBeVisible();
  // CLI-P2-1: the event log is seeded from the welcome snapshot, not empty after a reload.
  await expect(host.locator('.loglist')).toContainText(/Specialist Placed/, { timeout: 10_000 });
  await expect(world.locator('.loglist')).toContainText(/Specialist Placed/, { timeout: 10_000 });
  await hostCtx.close();
  await worldCtx.close();
});

test('rejects a wrong invite without creating a seat', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.goto('/');
  await page.getByRole('tab', { name: 'Join with invite' }).click();
  await page.getByLabel('Game id').fill('00000000-0000-0000-0000-000000000000');
  await page.getByLabel('Invite code').fill('ZZZZZZ');
  await page.getByRole('button', { name: 'Join', exact: true }).click();
  await expect(page.locator('.error')).toBeVisible();
  await ctx.close();
});

test('is keyboard reachable and labels its inputs', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.goto('/');
  await page.keyboard.press('Tab');
  await expect(page.getByLabel('Display name')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Create', exact: true })).toBeVisible();
  await ctx.close();
});

test('CLIENT-UX-VEC-74 creates a spectator-enabled table and shows the observer a public-only board', async ({ browser }) => {
  const hostCtx = await browser.newContext();
  const worldCtx = await browser.newContext();
  const host = await hostCtx.newPage();
  const world = await worldCtx.newPage();
  await host.goto('/');
  await host.getByLabel('Display name').fill('Host');
  await host.getByLabel('Allow spectators').check();
  await host.getByRole('button', { name: 'Create', exact: true }).click();
  const gameId = (await host.locator('p:has-text("Game id") code').textContent())!.trim();
  const invite = (await host.locator('p:has-text("Invite code") code').textContent())!.trim();
  await world.goto('/');
  await world.getByRole('tab', { name: 'Join with invite' }).click();
  await world.getByLabel('Display name').fill('World');
  await world.getByLabel('Game id').fill(gameId);
  await world.getByLabel('Invite code').fill(invite);
  await world.getByRole('button', { name: 'Join', exact: true }).click();
  await host.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  await expect(world.locator('.situation')).toHaveCount(5, { timeout: 20_000 });

  const specCtx = await browser.newContext();
  const spec = await specCtx.newPage();
  await spec.goto('/');
  await spec.getByRole('tab', { name: 'Spectate' }).click();
  await spec.getByLabel('Game id').fill(gameId);
  await spec.getByRole('button', { name: 'Watch', exact: true }).click();
  await expect(spec.locator('.situation')).toHaveCount(5, { timeout: 20_000 });
  await expect(spec.getByText('Observer', { exact: false }).first()).toBeVisible();
  await expect(spec.getByRole('button', { name: 'Send' })).toHaveCount(0);
  await expect(spec.getByRole('button', { name: 'Pass', exact: true })).toHaveCount(0);
  // The observer's projection carries neither hand.
  const observed = await seatState(spec);
  expect(observed.players.troupe.hand).toEqual([]);
  expect(observed.players.world.hand).toEqual([]);
  await specScreenshot(spec);
  await hostCtx.close(); await worldCtx.close(); await specCtx.close();
});

test('CLIENT-UX-VEC-81 opens the replay viewer without hand contents or command controls', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  // The World places one specialist face down so the log holds World-private information.
  await world.getByRole('button', { name: 'Place face down' }).click();
  await expect(host.locator('.loglist')).toContainText(/face-down specialist/, { timeout: 10_000 });
  const session = await host.evaluate(() => JSON.parse(sessionStorage.getItem('now.session.v1')!));
  const replay = await (await host.request.get(`/api/tables/${session.gameId}/replay?token=${session.token}`)).json();
  // The Troupe's replay projection carries no World-only or server-only event and no hidden identity.
  expect(replay.events.some((e: any) => e.visibility === 'server' || (typeof e.visibility === 'object' && e.visibility.seat !== 'troupe'))).toBe(false);
  const worldState = await seatState(world);
  const hiddenPiece = worldState.situations.flatMap((x: any) => x.zone.support).find((r: any) => r.face === 'down');
  // (The same definition may also be in play face up elsewhere, so check the hidden piece's own records.)
  const tokenEvents = replay.events.filter((e: any) => e.payload?.tokenId === hiddenPiece.id);
  expect(tokenEvents.length).toBeGreaterThan(0);
  for (const e of tokenEvents) expect(e.payload.definitionId === undefined || e.payload.definitionId === 'hidden').toBe(true);
  const finalRef = replay.finalState.situations.flatMap((x: any) => x.zone.support).find((r: any) => r.id === hiddenPiece.id);
  expect(finalRef.definitionId).toBe('hidden');
  await host.getByRole('button', { name: 'Replay', exact: true }).click();
  const dialog = host.getByRole('dialog', { name: 'Replay' });
  await expect(dialog).toBeVisible();
  // The viewer renders exactly that projection, and never names the hidden piece or the World's hand.
  await expect(dialog.locator('.loglist > div')).toHaveCount(replay.events.length);
  const names = await nameIndex(host);
  const text = (await dialog.innerText());
  expect(text).toMatch(/A face-down specialist at /);
  const troupePublic = JSON.stringify(await seatState(host));
  for (const id of worldState.players.world.hand) if (!troupePublic.includes(id)) expect(text).not.toContain(names[id]);
  // Replay is read-only: its only control is Close; Escape closes it and focus returns to Replay.
  await expect(dialog.getByRole('button')).toHaveCount(1);
  await expect(dialog.getByRole('button', { name: 'Close' })).toBeFocused();
  await host.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(host.getByRole('button', { name: 'Replay', exact: true })).toBeFocused();
  await hostCtx.close(); await worldCtx.close();
});

const ROMAN = ['0', 'I', 'II', 'III', 'IV', 'V'];

/** Printed names by card / Situation id, as the client renders them. */
async function nameIndex(page: Page): Promise<Record<string, string>> {
  return page.evaluate(async () => {
    const d = await (await fetch('/api/data')).json();
    const out: Record<string, string> = {};
    for (const c of d.cards) out[c.id] = c.rulesName ?? c.name;
    for (const x of d.situations) out[x.id] = x.name ?? x.rulesName;
    return out;
  });
}

async function specScreenshot(page: Page) {
  await page.screenshot({ path: 'test-results/spectator-board.png', fullPage: true });
}

test('CLIENT-UX-VEC-68 CLIENT-UX-VEC-70 CLIENT-UX-VEC-71 hidden information stays seat-private', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  // VEC-70: capture every socket frame each seat receives from here on (a reconnect re-sends the welcome snapshot).
  const frames: Record<'host' | 'world', string[]> = { host: [], world: [] };
  for (const [key, page] of [['host', host], ['world', world]] as const) {
    page.on('websocket', (ws) => ws.on('framereceived', (f) => frames[key].push(String(f.payload))));
    await page.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
    await expect(page.locator('.gamebar')).toContainText(/live/i, { timeout: 20_000 });
  }
  // World places one specialist face down during setup.
  await world.getByRole('button', { name: 'Place face down' }).click();
  await expect(host.locator('.situation').filter({ hasText: '?' }).first()).toBeVisible({ timeout: 10_000 });
  // The hidden-entry announcement names no identity for the opponent.
  await expect(host.locator('.loglist')).toContainText(/Specialist Placed — A face-down specialist at .+\./, { timeout: 10_000 });
  // Raw projections: the Troupe sees a hidden definition, never the profile; neither hand leaks.
  const troupeState = await seatState(host);
  expect(JSON.stringify(troupeState)).toContain('"definitionId":"hidden"');
  expect(troupeState.players.world.hand).toEqual([]);
  const worldState = await seatState(world);
  expect(worldState.players.troupe.hand).toEqual([]);
  // Private log rows are gated per seat.
  await expect(world.locator('.loglist')).not.toContainText('\"hand\"');
  await expect(world.locator('.loglist')).not.toContainText('troupePlayerToken');
  // VEC-70 (hands are dealt at the first Day): each viewer's own hand is rendered, the opponent's is
  // only a count; no frame a viewer received names an opponent hand card that is not public to it;
  // <title>, URL and browser storage never carry hand card names.
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  const names = await nameIndex(host);
  const troupeDay = await seatState(host);
  const worldDay = await seatState(world);
  const troupeHand: string[] = troupeDay.players.troupe.hand;
  const worldHand: string[] = worldDay.players.world.hand;
  expect(troupeDay.players.world.hand).toEqual([]);
  expect(worldDay.players.troupe.hand).toEqual([]);
  expect(troupeHand.length).toBeGreaterThan(0);
  expect(worldHand.length).toBeGreaterThan(0);
  await expect(host.locator('.handtile')).toHaveCount(troupeHand.length);
  await expect(host.locator('.player:not(.mine)')).toContainText(`Hand ${worldHand.length}`);
  expect(frames.host.length).toBeGreaterThan(0);
  expect(frames.world.length).toBeGreaterThan(0);
  const privateTo = (hand: string[], viewerPublic: string) => hand.filter((id) => !viewerPublic.includes(`"${id}"`));
  const troupeView = JSON.stringify(troupeDay);
  const worldView = JSON.stringify(worldDay);
  const worldOnly = privateTo(worldHand, troupeView.replace(/"hand":\[[^\]]*\]/g, ''));
  const troupeOnly = privateTo(troupeHand, worldView.replace(/"hand":\[[^\]]*\]/g, ''));
  for (const f of frames.host) for (const id of worldOnly) expect(f.includes(`"${id}"`), `troupe frame names World hand card ${id}`).toBe(false);
  for (const f of frames.world) for (const id of troupeOnly) expect(f.includes(`"${id}"`), `world frame names Troupe hand card ${id}`).toBe(false);
  for (const [page, hand] of [[host, [...troupeHand, ...worldHand]], [world, [...troupeHand, ...worldHand]]] as const) {
    const surface = await page.evaluate(() => ({ title: document.title, url: location.href, local: JSON.stringify({ ...localStorage }) }));
    for (const id of hand) {
      const name = names[id]!;
      expect(surface.title).not.toContain(name);
      expect(surface.url).not.toContain(id);
      expect(surface.local).not.toContain(name);
      expect(surface.local).not.toContain(id);
    }
  }
  await hostCtx.close(); await worldCtx.close();
});

/** The seat's server projection, fetched with the token the client holds in sessionStorage. */
/**
 * The step-5 leader picker (DEC-ENGINE-26): real capability options (only those matching a current
 * clause), then "contributes nothing"; the default is the first real capability when one exists.
 * Returns the selected value.
 */
async function expectLeaderPicker(page: Page): Promise<string> {
  const picker = page.getByLabel('Leader capability');
  const values = await picker.locator('option').evaluateAll((os) => os.map((o) => (o as HTMLOptionElement).value));
  expect(values.at(-1)).toBe('__nothing__');
  const real = values.slice(0, -1);
  for (const v of real) expect(['lockwork', 'stealth', 'influence', 'force', 'lore', 'magic']).toContain(v);
  const selected = await picker.inputValue();
  expect(selected).toBe(real[0] ?? '__nothing__');
  return selected;
}

async function seatState(page: Page, seat: 'token' | 'worldToken' = 'token'): Promise<any> {
  const session = await page.evaluate(() => JSON.parse(sessionStorage.getItem('now.session.v1')!));
  const res = await page.request.get(`/api/tables/${session.gameId}/state?token=${session[seat]}`);
  return (await res.json()).state;
}

async function sendAdvanced(page: Page, command: unknown): Promise<void> {
  const details = page.locator('details').filter({ hasText: 'Advanced command' }).last();
  if (!(await details.evaluate((el: any) => el.open))) await details.locator('summary').click();
  await details.locator('textarea').fill(typeof command === 'string' ? command : JSON.stringify(command));
  await details.getByRole('button', { name: 'Send JSON command' }).click();
}

test('CLIENT-UX-VEC-83 CLIENT-UX-VEC-85 CLIENT-UX-VEC-88 illegal commands surface a player-facing error and never wedge the UI', async ({ browser }) => {
  test.setTimeout(120_000);
  // The JSON command box is a developer affordance: this test opts into ?dev=1.
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser, { dev: true });
  // Wrong phase during setup.
  // UX-ERR-01: player copy (what happened, nothing spent, what next) — never a raw error code.
  const noRawCode = async (page: Page) => expect(await page.getByRole('alert').innerText()).not.toMatch(/\b[A-Z]+_[A-Z_]+\b/);
  await sendAdvanced(world, { type: 'Pass' });
  await expect(world.getByRole('alert')).toContainText(/different phase: Pass is a Day command\./, { timeout: 10_000 });
  await noRawCode(world);
  // Finish setup so we are in Day; the Troupe tries to act out of turn.
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await expect(host.getByRole('button', { name: 'Pass', exact: true })).toBeDisabled();
  await sendAdvanced(host, { type: 'Pass' });
  await expect(host.getByRole('alert')).toContainText(/isn't your decision yet/, { timeout: 10_000 });
  await noRawCode(host);
  // Insufficient/illegal target as the active World.
  await sendAdvanced(world, { type: 'DayAction', action: { kind: 'HireGrog', holdingId: 'missing' } });
  await expect(world.getByRole('alert')).toContainText(/(can't be chosen|isn't allowed right now): .+ Nothing was spent/, { timeout: 10_000 });
  await noRawCode(world);
  // An unknown command type reaches the server and comes back as a player-facing error.
  await sendAdvanced(world, { type: 'Bogus' });
  await expect(world.getByRole('alert')).toContainText(/does not recognise|could not read/, { timeout: 10_000 });
  await noRawCode(world);
  // Malformed JSON is refused client-side without breaking the board; the seat can still act.
  await sendAdvanced(world, '{bad json');
  await expect(world.locator('.situation').first()).toBeVisible();
  await expect(world.getByRole('button', { name: 'Pass', exact: true })).toBeEnabled();
  await hostCtx.close(); await worldCtx.close();
});

/** Press Tab until `target` has focus; fails if focus sticks on one element (a keyboard trap) or never arrives. */
async function tabTo(page: Page, target: ReturnType<Page['getByRole']>, max = 150): Promise<number> {
  let last = -1;
  const visited = new Set<number>();
  for (let i = 0; i < max; i++) {
    if (await target.evaluate((el) => el === document.activeElement)) return visited.size;
    await page.keyboard.press('Tab');
    const id = await page.evaluate(() => { const a = document.activeElement as any; if (!a || a === document.body) return 0; a.__kbd ??= Math.floor(Math.random() * 1e9) + 1; return a.__kbd as number; });
    if (id) { expect(id, 'Tab moved focus (no keyboard trap)').not.toBe(last); visited.add(id); }
    last = id;
  }
  throw new Error('focus never reached the target by Tab');
}

/** Reset the sequential-focus starting point to the top of the document (as on a fresh page load). */
async function focusTop(page: Page): Promise<void> {
  await page.evaluate(() => { const b = document.body; b.tabIndex = -1; b.focus(); b.removeAttribute('tabindex'); });
}

/** Keyboard-only: Tab from the top of the page lands on the skip link; Enter jumps into the action pane. */
async function skipToAction(page: Page): Promise<void> {
  await focusTop(page);
  await page.keyboard.press('Tab');
  await expect(page.getByRole('link', { name: 'Skip to action' })).toBeFocused();
  await page.keyboard.press('Enter');
  await expect.poll(() => page.evaluate(() => Boolean(document.getElementById('pane-actions')?.contains(document.activeElement)))).toBe(true);
}

test('keyboard-only Day flow (VEC-96 minus its unbuilt wizard-step-heading clause): skip link, Gain Supplies, pass, dialog focus return, no trap', async ({ browser }) => {
  test.setTimeout(90_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await expect(world.getByText('Your turn').first()).toBeVisible();
  const supplies = (await seatState(world)).players.world.resources.supplies;
  // World (keyboard only): skip link → action pane → Tab to Gain Supplies → Enter.
  await skipToAction(world);
  const visited = await tabTo(world, world.getByRole('button', { name: 'Gain Supplies' }));
  expect(visited).toBeGreaterThanOrEqual(0);
  await world.keyboard.press('Enter');
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  expect((await seatState(world)).players.world.resources.supplies).toBeGreaterThan(supplies);
  // Troupe (keyboard only) passes.
  await skipToAction(host);
  await tabTo(host, host.getByRole('button', { name: 'Pass', exact: true }));
  await host.keyboard.press('Enter');
  await expect(world.locator('.gamebar')).toContainText('active world', { timeout: 10_000 });
  // World passes with the keyboard too.
  await skipToAction(world);
  await tabTo(world, world.getByRole('button', { name: 'Pass', exact: true }));
  await world.keyboard.press('Enter');
  // Both seats have passed: the Day ends.
  await expect(host.locator('.gamebar')).toContainText(/dusk/i, { timeout: 10_000 });
  // Dialog focus management by keyboard: open Replay, Escape closes it, focus returns to Replay.
  const replayBtn = world.getByRole('button', { name: 'Replay', exact: true });
  await focusTop(world);
  await tabTo(world, replayBtn);
  await world.keyboard.press('Enter');
  const dialog = world.getByRole('dialog', { name: 'Replay' });
  await expect(dialog.getByRole('button', { name: 'Close' })).toBeFocused();
  await world.keyboard.press('Tab');
  expect(await dialog.evaluate((el) => el.contains(document.activeElement))).toBe(true);
  await world.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(replayBtn).toBeFocused();
  // No keyboard trap anywhere on the table: Tab walks on through the page without sticking.
  const many = await tabTo(world, world.getByRole('log', { name: /Event log/ }));
  expect(many).toBeGreaterThan(5);
  await hostCtx.close(); await worldCtx.close();
});

test('CLIENT-UX-VEC-97 zone accessible names carry position, Strain, support, Hold, seal and Intel; status and alert regions', async ({ browser }) => {
  test.setTimeout(90_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser, { dev: true });
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  // The World seals a route at its target Situation (the stage/route pickers only offer legal values).
  await world.getByRole('button', { name: 'Seal route' }).click();
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  // The Troupe Reconnoitres for Intel at its target Situation.
  await host.getByLabel('Day person').selectOption({ index: 1 });
  await host.getByRole('button', { name: 'Reconnoitre', exact: true }).click();
  await expect(world.locator('.gamebar')).toContainText('active world', { timeout: 10_000 });
  const st = await seatState(host);
  const names = await nameIndex(host);
  const sealed = st.situations.find((x: any) => x.seals.length > 0);
  const intelSit = Object.entries(st.players.troupe.resources.intelBySituation).find(([, n]) => Number(n) > 0)![0];
  expect(sealed).toBeTruthy();
  // N1: per-parameter gating — the sealed stage is no longer offered for a second Seal there.
  await expect(world.getByLabel('Seal stage').locator(`option[value="${sealed.seals[0].stage}"]`)).toBeDisabled();
  await expect(world.getByRole('button', { name: 'Seal route' })).toBeEnabled();
  for (const sit of st.situations.filter((x: any) => x.live !== false)) {
    const label = (await host.getByRole('article', { name: zoneName(names[sit.definitionId]!) }).getAttribute('aria-label'))!;
    expect(label).toContain(`position ${ROMAN[sit.position]}`);
    expect(label).toMatch(/Hold( at [IVX]+, (unused|paid)|: none)/);
    expect(label).toMatch(sit.zone.powerSlot ? new RegExp(`power slot: .+, Strain ${sit.zone.powerSlot.strain ?? 0}`) : /power slot empty/);
    expect(label).toContain(`support ${sit.zone.support.length} of 4 occupied`);
    if (sit.id === sealed.id) expect(label).toContain(`${sealed.seals[0].stage} route ${sealed.seals[0].route} sealed`);
    if (sit.id === intelSit) expect(label).toMatch(/Intel \d/);
    // Words, not glyphs alone.
    expect(label).not.toMatch(/[◆⏰▶🛡◉]/);
  }
  // Phase / turn changes go to a polite role=status region; errors to role=alert.
  await expect(world.getByTestId('announcer')).toHaveAttribute('role', 'status');
  await expect(world.getByTestId('announcer')).toContainText(/Phase day.*your turn/i);
  await expect(host.getByTestId('announcer')).toContainText(/waiting for world/i);
  await world.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(host.getByTestId('announcer')).toContainText(/your turn/i, { timeout: 10_000 });
  // An error arrives through an assertive role=alert region (the out-of-turn World tries to pass).
  await sendAdvanced(world, { type: 'Pass' });
  const alert = world.getByRole('alert').filter({ hasText: /isn't your decision yet/ });
  await expect(alert).toBeVisible({ timeout: 10_000 });
  await expect(alert).toHaveAttribute('aria-live', 'assertive');
  await hostCtx.close(); await worldCtx.close();
});

test('CLIENT-UX-VEC-33 plays Dusk commitment and opens a Challenge attempt', async ({ browser }) => {
  test.setTimeout(120_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  // World places nothing and finishes setup.
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  // Two passes: World then Troupe.
  await world.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  await host.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(host.locator('.gamebar')).toContainText(/dusk/i, { timeout: 10_000 });
  // Commit: pick a target and one party member.
  await host.getByLabel('Commit target').selectOption({ index: 1 });
  const partyChecks = host.locator('.checks').first().locator('input[type="checkbox"]');
  await partyChecks.first().check();
  await host.getByRole('button', { name: 'Commit Night' }).click();
  await expect(host.locator('.gamebar')).toContainText(/night/i, { timeout: 20_000 });
  // Declare a Challenge and walk the windows: 1b -> intervention -> reply.
  await host.getByLabel('Challenge leader').selectOption({ index: 1 });
  await host.getByRole('button', { name: 'Challenge', exact: true }).click();
  await expect(host.getByText(/Attempt step 1b/)).toBeVisible();
  // UX-A11Y-04: Challenge step changes are announced in the polite status region.
  await expect(host.getByTestId('announcer')).toContainText(/Challenge now at step 1b/);
  await host.getByRole('button', { name: 'Finish Intel window' }).click();
  await expect(world.getByRole('button', { name: 'Decline intervention' })).toBeVisible({ timeout: 10_000 });
  await expect(world.getByTestId('announcer')).toContainText(/Challenge now at step 2.*you intervene or decline/);
  await world.getByRole('button', { name: 'Decline intervention' }).click();
  await host.getByRole('button', { name: 'Decline Reply' }).click();
  await expect(host.getByText(/Attempt step 5/)).toBeVisible({ timeout: 10_000 });
  await expectLeaderPicker(host);
  await host.getByRole('button', { name: 'Allocate & pay' }).click();
  await expect(host.locator('.loglist')).toContainText(/Attempt Declared|Sources Allocated|Attempt Failed|Attempt Closed/, { timeout: 10_000 });
  await hostCtx.close(); await worldCtx.close();
});

test('CLIENT-UX-VEC-90 CLIENT-UX-VEC-91 CLIENT-UX-VEC-92 CLIENT-UX-VEC-94 hot-seat switches seats and keeps each hand private', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  // Record every command frame with the token of the socket that carried it.
  const frames: { token: string; command: any }[] = [];
  page.on('websocket', (ws) => {
    const token = new URL(ws.url()).searchParams.get('token') ?? '';
    ws.on('framesent', (f) => { try { const m = JSON.parse(String(f.payload)); if (m.type === 'command') frames.push({ token, command: m.command }); } catch { /* not JSON */ } });
  });
  await page.goto('/');
  await page.getByLabel('Display name').fill('Hotseat');
  await page.getByLabel('Hot-seat (both seats on this device)').check();
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await expect(page.getByText(/Waiting for the table/)).toBeVisible();
  await page.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  // Hot-seat starts covered; no board is in the DOM before reveal.
  await expect(page.getByRole('dialog', { name: 'Pass the device' })).toBeVisible({ timeout: 20_000 });
  await expect(page.locator('.situations .situation')).toHaveCount(0);
  await page.getByRole('button', { name: /Show Troupe board/ }).click();
  await expect(page.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  // World view: reveal, place and finish setup.
  await page.getByRole('button', { name: 'World view' }).click();
  await expect(page.getByRole('dialog', { name: 'Pass the device' })).toBeVisible();
  await page.getByRole('button', { name: /Show World board/ }).click();
  await page.getByRole('button', { name: 'Place face up' }).click();
  await page.getByRole('button', { name: 'Finish placement' }).click();
  await expect(page.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  // VEC-94: the World view's commands went out on the World seat's token, never the Troupe's.
  const hs = await page.evaluate(() => JSON.parse(sessionStorage.getItem('now.session.v1')!));
  const worldCmds = frames.filter((f) => f.command.type === 'PlaceOpeningSpecialist' || f.command.type === 'FinishOpeningPlacement');
  expect(worldCmds.length).toBe(2);
  for (const f of worldCmds) expect(f.token).toBe(hs.worldToken);
  expect(frames.some((f) => f.token === hs.token)).toBe(false);
  // Troupe view: its own hand is visible, the World's hand is not.
  await page.getByRole('button', { name: 'Troupe view' }).click();
  await expect(page.getByRole('dialog', { name: 'Pass the device' })).toBeVisible();
  await page.getByRole('button', { name: /Show Troupe board/ }).click();
  const troupeState = await seatState(page, 'token');
  expect(troupeState.players.world.hand).toEqual([]);
  const troupeHandNames: string[] = troupeState.players.troupe.hand.map((id: string) => id);
  await expect(page.locator('.handtile').first()).toBeVisible();
  // World view: the reverse.
  await page.getByRole('button', { name: 'World view' }).click();
  await page.getByRole('button', { name: /Show World board/ }).click();
  const worldState = await seatState(page, 'worldToken');
  expect(worldState.players.troupe.hand).toEqual([]);
  // no Troupe hand card names in the World view's DOM, and no hand in storage.
  // Keep id/name pairs together so a card with no printed name cannot shift the indices.
  const named: { id: string; name: string }[] = await page.evaluate(async (ids) => {
    const d = await (await fetch('/api/data')).json();
    return ids.map((id: string) => ({ id, name: d.cards.find((c: any) => c.id === id)?.rulesName })).filter((x: any) => Boolean(x.name));
  }, troupeHandNames);
  expect(named.length).toBeGreaterThan(0);
  const worldText = (await page.locator('body').innerText());
  const worldHand: string[] = worldState.players.world.hand;
  const worldHandNames: string[] = await page.evaluate(async (ids) => {
    const d = await (await fetch('/api/data')).json();
    return ids.map((id: string) => d.cards.find((c: any) => c.id === id)?.rulesName).filter(Boolean);
  }, worldHand);
  // The World's hand tiles never show a Troupe hand card (unless the World holds a copy too).
  const tileText = (await page.locator('.handtile').allInnerTexts()).join('\n');
  expect(await page.locator('.handtile').count()).toBe(worldHand.length);
  for (const { id, name } of named) if (!worldHand.includes(id) && !worldHandNames.includes(name)) expect(tileText).not.toContain(name);
  // Nowhere else in the DOM either — except names that are public in the World's own view: some
  // Troupe Plans share a name with a holding (Greybank's Gatehouse, The Mercenary Hall, Friends at
  // the Archive) that the board legitimately shows in the covenant or as a Secured reward.
  const publicText: string = await page.evaluate(async (st) => {
    const d = await (await fetch('/api/data')).json();
    const { players, ...board } = st;
    const live = st.situations.filter((x: any) => x.live !== false).map((x: any) => d.situations.find((y: any) => y.id === x.definitionId));
    const pieces = JSON.stringify(board);
    const ids = [...pieces.matchAll(/"definitionId":"([^"]+)"/g)].map((m) => m[1]);
    const queue = (st.queue ?? []).map((q: string) => d.situations.find((y: any) => y.id === q));
    return [pieces, JSON.stringify(live), JSON.stringify(queue), ...ids.map((i) => JSON.stringify(d.cards.find((c: any) => c.id === i) ?? {}))].join('\n');
  }, worldState);
  const isPublic = (name: string) => publicText.includes(JSON.stringify(name).slice(1, -1));
  const checked = named.filter(({ id, name }) => !worldHand.includes(id) && !worldHandNames.includes(name) && !isPublic(name));
  for (const { name } of checked) expect(worldText).not.toContain(name);
  const stored = await page.evaluate(() => JSON.stringify({ ...sessionStorage }) + JSON.stringify({ ...localStorage }));
  expect(stored).not.toContain('"hand"');
  for (const id of troupeHandNames) expect(stored).not.toContain(id);
  await ctx.close();
});

test('CLIENT-UX-VEC-93 hot-seat board hides on demand and after the idle timeout', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.clock.install();
  await page.goto('/');
  await page.getByLabel('Display name').fill('Hotseat');
  await page.getByLabel('Hot-seat (both seats on this device)').check();
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await page.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  await page.getByRole('button', { name: /Show Troupe board/ }).click({ timeout: 20_000 });
  await expect(page.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  // Manual hide unmounts the board.
  await page.getByRole('button', { name: 'Hide & pass' }).click();
  await expect(page.getByRole('dialog', { name: 'Pass the device' })).toBeVisible();
  await expect(page.locator('.situations .situation')).toHaveCount(0);
  // Re-reveal, then let 61 s pass without input: the gate returns with no board in the DOM.
  await page.getByRole('button', { name: /Show Troupe board/ }).click();
  await expect(page.locator('.situations .situation')).toHaveCount(5);
  await page.clock.runFor(61_000);
  await expect(page.getByRole('dialog', { name: 'Pass the device' })).toBeVisible();
  await expect(page.locator('.situations .situation')).toHaveCount(0);
  await ctx.close();
});

test('CLIENT-UX-VEC-67 declining Night runs Aftermath and opens the next cycle', async ({ browser }) => {
  test.setTimeout(120_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await world.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  await host.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(host.locator('.gamebar')).toContainText(/dusk/i, { timeout: 10_000 });
  await host.getByRole('button', { name: 'Decline Night' }).click();
  // Either the interactive Aftermath stepper or the next Dawn is shown.
  await expect(host.locator('.gamebar')).toContainText(/aftermath|dawn|day/i, { timeout: 20_000 });
  await expect(host.locator('.gamebar')).toContainText(/cycle 2/i, { timeout: 20_000 });
  await hostCtx.close(); await worldCtx.close();
});

test('CLIENT-UX-VEC-80 automatically reconnects after a network drop and is read-only while offline', async ({ browser }) => {
  test.setTimeout(120_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  // 'active world' is also true during setup: wait for the Day itself before dropping the socket.
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await expect(world.locator('.gamebar')).toContainText('active world', { timeout: 20_000 });
  // Hold the World's socket down: new connections are refused until we let them through.
  let blocked = true;
  await world.routeWebSocket(/\/socket/, (ws) => { if (blocked) ws.close(); else ws.connectToServer(); });
  await world.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await expect(world.getByRole('status').filter({ hasText: /Reconnecting/ })).toBeVisible({ timeout: 15_000 });
  // while offline every control is read-only and nothing is sent.
  await expect(world.getByRole('button', { name: 'Pass', exact: true })).toBeDisabled();
  await expect(world.getByRole('button', { name: 'Gain Supplies' })).toBeDisabled();
  await world.getByRole('button', { name: 'Pass', exact: true }).click({ force: true }).catch(() => undefined);
  blocked = false;
  await expect(world.locator('.gamebar')).toContainText(/live/i, { timeout: 30_000 });
  await expect(world.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  // Nothing was queued: it is still the World's turn and Pass is live again.
  await expect(world.locator('.gamebar')).toContainText('active world');
  await expect(world.getByRole('button', { name: 'Pass', exact: true })).toBeEnabled();
  await hostCtx.close(); await worldCtx.close();
});

test('CLIENT-UX-VEC-102 shows the server timer countdown and auto-advances when time expires', async ({ browser }) => {
  test.setTimeout(120_000);
  const hostCtx = await browser.newContext();
  const worldCtx = await browser.newContext();
  const host = await hostCtx.newPage();
  const world = await worldCtx.newPage();
  await host.goto('/');
  await host.getByLabel('Display name').fill('TimerHost');
  await host.getByLabel(/Turn timer/).fill('1');
  await host.getByRole('button', { name: 'Create', exact: true }).click();
  const gameId = (await host.locator('p:has-text("Game id") code').textContent())!.trim();
  const invite = (await host.locator('p:has-text("Invite code") code').textContent())!.trim();
  await world.goto('/');
  await world.getByRole('tab', { name: 'Join with invite' }).click();
  await world.getByLabel('Display name').fill('TimerWorld');
  await world.getByLabel('Game id').fill(gameId);
  await world.getByLabel('Invite code').fill(invite);
  await world.getByRole('button', { name: 'Join', exact: true }).click();
  await host.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  // A countdown appears once a deadline is set.
  await expect(host.getByText(/⏱/)).toBeVisible({ timeout: 20_000 });
  // The server defaults move the game without any player input.
  await expect(host.locator('.gamebar')).toContainText(/dusk|aftermath|dawn|cycle 2/i, { timeout: 25_000 });
  await hostCtx.close(); await worldCtx.close();
});

test('CLIENT-UX-VEC-99 respects reduced-motion preference', async ({ browser }) => {
  const ctx = await browser.newContext({ reducedMotion: 'reduce' });
  const page = await ctx.newPage();
  await page.goto('/');
  await page.getByLabel('Display name').fill('Calm');
  await page.getByLabel('Hot-seat (both seats on this device)').check();
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await page.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  await page.getByRole('button', { name: /Show Troupe board/ }).click({ timeout: 20_000 });
  await expect(page.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  // The turn state is textual and nothing animates (no infinite pulse as the turn signal).
  await expect(page.locator('.gamebar .pill').filter({ hasText: /Your turn|Waiting for/ })).toBeVisible();
  const running = await page.evaluate(() => document.getAnimations().filter((a) => a.playState === 'running').length);
  expect(running).toBe(0);
  const longTransitions = await page.evaluate(() => [...document.querySelectorAll('*')].filter((el) => parseFloat(getComputedStyle(el).transitionDuration) > 0.01 || getComputedStyle(el).animationIterationCount === 'infinite').length);
  expect(longTransitions).toBe(0);
  await ctx.close();
});


test('replay finalState matches the live seat projection (server parity check)', async ({ browser, request }) => {
  const { host, hostCtx, worldCtx } = await createAndStart(browser);
  const session = await host.evaluate(() => JSON.parse(sessionStorage.getItem('now.session.v1')!));
  const live = await (await request.get(`/api/tables/${session.gameId}/state?token=${session.token}`)).json();
  const replay = await (await request.get(`/api/tables/${session.gameId}/replay?token=${session.token}`)).json();
  expect(JSON.stringify(replay.finalState)).toBe(JSON.stringify(live.state));
  await hostCtx.close(); await worldCtx.close();
});

test('CLIENT-UX-VEC-103 remains usable at 200% text size without horizontal scroll', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.goto('/');
  await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; document.body.style.fontSize = '28px'; });
  await expect(page.getByRole('heading', { name: /Night Over Wernford/i })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Create', exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2)).toBe(false);
  await page.getByLabel('Display name').fill('Zoomed');
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await expect(page.getByText(/Waiting for the table/)).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2)).toBe(false);
  await ctx.close();
});


test('CLIENT-UX-VEC-76 reconnect at Challenge step 3 resumes the same step with a banner and no re-execution', async ({ browser }) => {
  test.setTimeout(120_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await world.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  await host.getByRole('button', { name: 'Pass', exact: true }).click();
  await host.getByLabel('Commit target').selectOption({ index: 1 });
  await host.locator('.checks').first().locator('input[type="checkbox"]').first().check();
  await host.getByRole('button', { name: 'Commit Night' }).click();
  await host.getByLabel('Challenge leader').selectOption({ index: 1 });
  await host.getByRole('button', { name: 'Challenge', exact: true }).click();
  await host.getByRole('button', { name: 'Finish Intel window' }).click();
  await world.getByRole('button', { name: 'Decline intervention' }).click({ timeout: 10_000 });
  // Step 3 (Reply) is open for the Troupe.
  await expect(host.getByRole('button', { name: 'Decline Reply' })).toBeEnabled({ timeout: 10_000 });
  const before = await seatState(host);
  expect(before.pending.attempt.step).toBe(3);
  // Drop the connection at step 3; the client resyncs from the welcome snapshot.
  await host.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await expect(host.getByRole('status').filter({ hasText: /Reconnecting/ })).toBeVisible({ timeout: 15_000 });
  await expect(host.locator('.gamebar')).toContainText(/live/i, { timeout: 20_000 });
  // Banner says where play resumed; the step-3 controls are back and no earlier-step control is offered.
  await expect(host.getByTestId('resumed')).toContainText('Resumed at step 3');
  await expect(host.getByText(/Attempt step 3/)).toBeVisible();
  await expect(host.getByRole('button', { name: 'Decline Reply' })).toBeEnabled();
  for (const earlier of ['Finish Intel window', 'Challenge', 'Commit Night', 'Allocate & pay']) await expect(host.getByRole('button', { name: earlier, exact: true })).toHaveCount(0);
  // Same frozen route / leader / intervention outcome; nothing re-executed (log identical).
  const after = await seatState(host);
  expect(after.pending.attempt).toMatchObject({ step: 3, stage: before.pending.attempt.stage, routeId: before.pending.attempt.routeId, leaderId: before.pending.attempt.leaderId });
  expect(after.pending.attempt.intervention ?? null).toEqual(before.pending.attempt.intervention ?? null);
  expect(after.log.seq).toBe(before.log.seq);
  await expect(host.locator('.loglist > *')).toHaveCount(Math.min(80, before.log.events.length));
  // Play continues from step 3; the banner clears on the next command.
  await host.getByRole('button', { name: 'Decline Reply' }).click();
  await expect(host.getByText(/Attempt step 5/)).toBeVisible({ timeout: 10_000 });
  await expect(host.getByTestId('resumed')).toHaveCount(0);
  // The step-5 leader picker offers only matching capabilities plus "contributes nothing".
  await expectLeaderPicker(host);
  await host.getByRole('button', { name: 'Allocate & pay' }).click();
  await hostCtx.close(); await worldCtx.close();
});

test('the World seat can discard at Dusk', async ({ browser }) => {
  test.setTimeout(120_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  // Draw twice as the World, passing back to the Troupe between actions.
  for (let i = 0; i < 2; i++) {
    await world.getByRole('button', { name: 'Draw card' }).click();
    await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
    await host.getByRole('button', { name: 'Pass', exact: true }).click();
    await expect(world.locator('.gamebar')).toContainText('active world', { timeout: 10_000 });
  }
  await world.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(world.locator('.gamebar')).toContainText(/dusk/i, { timeout: 10_000 });
  await expect(world.getByText(/Discard down to seven cards/)).toBeVisible({ timeout: 10_000 });
  // Draw effects can vary with the dealt panels: discard exactly the excess the UI asks for.
  const need = Number((await world.getByText(/choose \d+/).textContent())!.match(/choose (\d+)/)![1]);
  const boxes = world.locator('.form input[type="checkbox"]');
  await expect(world.getByRole('button', { name: 'Submit discards' })).toBeDisabled();
  for (let i = 0; i < need; i++) await boxes.nth(i).check();
  await world.getByRole('button', { name: 'Submit discards' }).click();
  await expect(world.getByText(/Discard down to seven cards/)).toHaveCount(0, { timeout: 10_000 });
  await hostCtx.close(); await worldCtx.close();
});

test('answers a Night Reconnoitre via the Reply prompt', async ({ browser }) => {
  test.setTimeout(120_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await world.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  await host.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(host.locator('.gamebar')).toContainText(/dusk/i, { timeout: 10_000 });
  await host.getByLabel('Commit target').selectOption({ index: 1 });
  await host.locator('.checks').first().locator('input[type="checkbox"]').first().check();
  await host.getByRole('button', { name: 'Commit Night' }).click();
  await expect(host.locator('.gamebar')).toContainText(/night/i, { timeout: 20_000 });
  // The active situation's routes are rendered, not just internal ids.
  await expect(host.getByText(/routes — A:/)).toBeVisible({ timeout: 10_000 });
  // Home crew (not committed) may Reconnoitre at Night: the picker lists them, labelled.
  const night = (await seatState(host)).night;
  const reconPicker = host.getByLabel('Reconnoitre person');
  await expect(reconPicker.locator('option', { hasText: /\(party, / })).toHaveCount(night.party.length);
  const homeOption = reconPicker.locator('option', { hasText: /\(home, / }).first();
  await expect(homeOption).toBeAttached();
  const homeId = await homeOption.getAttribute('value');
  expect(night.party).not.toContain(homeId);
  const effortBefore = (await seatState(host)).players.troupe.creatures.find((c: any) => c.id === homeId).effort;
  // Regroup / Withdraw name only committed persons.
  await expect(host.getByLabel('Night action person').locator('option', { hasText: /\(home, / })).toHaveCount(0);
  await reconPicker.selectOption(homeId!);
  await host.getByRole('button', { name: 'Reconnoitre (Intel)' }).click();
  await expect(host.getByText(/Reconnoitre declared/)).toBeVisible({ timeout: 10_000 });
  await host.getByRole('button', { name: 'Decline Reply' }).click();
  // The action resolves and the normal Night controls come back: no JSON needed.
  await expect(host.getByRole('button', { name: 'Challenge', exact: true })).toBeVisible({ timeout: 10_000 });
  // The home person paid the Reconnoitre's effort.
  expect((await seatState(host)).players.troupe.creatures.find((c: any) => c.id === homeId).effort).toBe(effortBefore - 1);
  // No error surfaced along the way.
  await expect(host.getByRole('alert')).toHaveCount(0);
  await hostCtx.close(); await worldCtx.close();
});

test('only the acting seat gets enabled Day controls', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(host.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await expect(host.getByRole('button', { name: 'Pass', exact: true })).toBeDisabled();
  await expect(world.getByRole('button', { name: 'Pass', exact: true })).toBeEnabled();
  // Hand cards are compact tiles; choosing one opens its zoom with the full rules text.
  const hand: string[] = (await seatState(host)).players.troupe.hand;
  const body: string = await host.evaluate(async (id) => { const d = await (await fetch('/api/data')).json(); const c = d.cards.find((x: any) => x.id === id); return c.bodyText ?? ''; }, hand[0]);
  await host.locator('.handtile').first().click();
  const zoom = host.getByRole('dialog');
  await expect(zoom.locator('.cardtext')).toHaveText(/.+/);
  if (body.trim()) await expect(zoom.locator('.cardtext')).toContainText(body.trim().slice(0, 40));
  await host.keyboard.press('Escape');
  await expect(zoom).toHaveCount(0);
  await expect(host.locator('.handtile').first()).toBeFocused();
  await hostCtx.close(); await worldCtx.close();
});

test('the board shows each live panel as a route grid and the Troupe crew with effort', async ({ browser }) => {
  const { host, hostCtx, worldCtx } = await createAndStart(browser);
  const st = await seatState(host);
  const defs: Record<string, any> = await host.evaluate(async () => { const d = await (await fetch('/api/data')).json(); return Object.fromEntries(d.situations.map((x: any) => [x.id, x])); });
  const cap = (c: string) => c[0]!.toUpperCase() + c.slice(1);
  for (const sit of st.situations.filter((x: any) => x.live !== false)) {
    const def = defs[sit.definitionId];
    const article = host.getByRole('article', { name: zoneName(def.name) });
    const grid = article.locator('table.routegrid');
    await expect(grid).toBeVisible();
    await expect(grid.locator('tbody tr')).toHaveCount(3);
    const panel = def.positions[sit.position - 1];
    for (const [i, stage] of (['approach', 'undertaking', 'securing'] as const).entries()) {
      for (const [j, r] of (['A', 'B'] as const).entries()) {
        const route = panel.routes[stage][r];
        const text = route.capabilities.map((c: any) => `${cap(c.capability)} ${c.level}`).join(' + ');
        const cell = grid.locator('tbody tr').nth(i).locator('td').nth(j);
        await expect(cell).toContainText(text);
        if (route.closed) await expect(cell).toContainText('Closed (tight)');
        if (route.hard) await expect(cell.locator('.hard')).toBeVisible();
      }
    }
  }
  // The crew strip: every Troupe creature with its effort.
  const crew = host.locator('.troupestrip .crewcard');
  await expect(crew).toHaveCount(st.players.troupe.creatures.length);
  for (const c of st.players.troupe.creatures) await expect(crew.filter({ hasText: c.rulesName })).toContainText(`effort ${c.effort}/`);
  await expect(host.locator('.troupestrip')).toContainText(st.covenant.holdings[0].rulesName);
  // Plain-language HUD.
  await expect(host.getByTestId('hud')).toContainText('World to act — Setup');
  await hostCtx.close(); await worldCtx.close();
});


// D8 — developer affordances are hidden unless ?dev=1
test('raw state and the JSON command box only appear in dev mode', async ({ browser }) => {
  const { host, hostCtx, worldCtx } = await createAndStart(browser);
  await expect(host.getByText('Raw state')).toHaveCount(0);
  await expect(host.getByText('Advanced command')).toHaveCount(0);
  await host.goto('/?dev=1');
  await expect(host.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  await expect(host.getByText('Raw state')).toBeVisible();
  await expect(host.getByText('Advanced command')).toBeVisible();
  await hostCtx.close(); await worldCtx.close();
});

// D4 — every control is seat-gated
test('CLIENT-UX-VEC-24 setup and Day controls are shown only to the seat that may use them', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  // Setup belongs to the World: the Troupe gets a waiting note, not buttons.
  await expect(host.getByText(/World is placing/)).toBeVisible();
  await expect(host.getByRole('button', { name: 'Finish placement' })).toHaveCount(0);
  await expect(host.getByRole('button', { name: 'Place face up' })).toHaveCount(0);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText('active world', { timeout: 20_000 });
  // World-only and Troupe-only Day actions never cross over.
  await expect(world.getByRole('button', { name: 'Disperse' })).toHaveCount(0);
  await expect(world.getByRole('button', { name: 'Rest' })).toHaveCount(0);
  await expect(world.getByRole('button', { name: /^Hire at / })).toHaveCount(0);
  await expect(world.getByRole('button', { name: 'Recruit' })).toBeVisible();
  await expect(host.getByRole('button', { name: 'Recruit' })).toHaveCount(0);
  await expect(host.getByRole('button', { name: 'Steer here' })).toHaveCount(0);
  // Recruit without a World holding is disabled with a reason.
  await expect(world.getByRole('button', { name: 'Recruit' })).toBeDisabled();
  await expect(world.getByRole('button', { name: 'Recruit' })).toHaveAttribute('title', /.+/);
  // Off-turn Troupe controls are disabled, with the engine's legal reason.
  await expect(host.getByRole('button', { name: 'Gain Supplies' })).toBeDisabled();
  await expect(host.getByRole('button', { name: 'Gain Supplies' })).toHaveAttribute('title', 'Wait for your turn.');
  await hostCtx.close(); await worldCtx.close();
});

// Legal-authoritative gating + face-down World power Deploy (manual ch. 9).
test('the World can Deploy a power from hand face down', async ({ browser }) => {
  test.setTimeout(90_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await expect(world.locator('.gamebar')).toContainText('active world', { timeout: 20_000 });
  // Open each World power tile's zoom until one offers a Deploy face choice.
  const tiles = world.locator('.handtile[data-family="worldPower"]');
  const faces = world.getByLabel(/^Deploy .+ face$/);
  for (let i = 0; i < await tiles.count(); i++) {
    await tiles.nth(i).click();
    if (await faces.count() > 0) break;
    await world.keyboard.press('Escape');
  }
  if (await faces.count() === 0) test.skip(true, 'No World power in the dealt hand for this seed.');
  const row = world.getByRole('dialog');
  const deploy = row.getByRole('button', { name: 'Deploy power' });
  if (await deploy.isDisabled()) {
    // Disabled controls always explain themselves (legal descriptor reason).
    await expect(deploy).toHaveAttribute('title', /.+/);
    test.skip(true, 'The dealt power is not deployable at the start of this seed.');
  }
  await faces.first().selectOption('down');
  await deploy.click();
  await expect(world.locator('.loglist')).toContainText(/Power Deployed — A face-down power( \(.+\))? was deployed at .+\./, { timeout: 10_000 });
  await expect(host.locator('.loglist')).toContainText('Power Deployed — A face-down power was deployed at', { timeout: 10_000 });
  await expect(world.getByRole('alert')).toHaveCount(0);
  await hostCtx.close(); await worldCtx.close();
});

// D1 + D7 — Day Disperse picks any Situation's World piece; the log names cards, not ids
test('the Troupe can Disperse a World specialist during the Day', async ({ browser }) => {
  test.setTimeout(90_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Place face up' }).click();
  await expect(world.locator('.loglist')).toContainText(/Specialist Placed — .+ at .+\./, { timeout: 10_000 });
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText('active world', { timeout: 20_000 });
  const suppliesBefore = (await seatState(world)).players.world.resources.supplies;
  await world.getByRole('button', { name: 'Gain Supplies' }).click();
  await expect(world.locator('.loglist')).toContainText(/Supplies Gained — World gained \d+ Supplies\./, { timeout: 10_000 });
  const gained = (await seatState(world)).players.world.resources.supplies - suppliesBefore;
  await expect(world.locator('.loglist')).toContainText(`Supplies Gained — World gained ${gained} Supplies.`);
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  await host.getByLabel('Day person').selectOption({ index: 1 });
  const target = host.getByLabel('Disperse target');
  expect(await target.locator('optgroup option').count()).toBeGreaterThan(0);
  await target.selectOption({ index: 1 });
  await host.getByRole('button', { name: 'Disperse' }).click();
  await expect(host.locator('.loglist')).toContainText(/Piece Dispersed — .+ dispersed\./, { timeout: 10_000 });
  await expect(host.getByRole('alert')).toHaveCount(0);
  // No internal ids leak into the log.
  await expect(host.locator('.loglist')).not.toContainText(/spec-s|s-new-|tokenId|situationId/);
  await hostCtx.close(); await worldCtx.close();
});

// D9 — tokens stay in sessionStorage; a lost tab reclaims its seat with the reclaim code
test('seat tokens are session-scoped and the seat can be reclaimed', async ({ browser }) => {
  test.setTimeout(90_000);
  const { host, hostCtx, worldCtx } = await createAndStart(browser);
  expect(await host.evaluate(() => localStorage.getItem('now.session.v1'))).toBeNull();
  const session = await host.evaluate(() => JSON.parse(sessionStorage.getItem('now.session.v1')!));
  expect(session.token).toBeTruthy();
  await host.getByText('Seat recovery').click();
  const code = (await host.getByTestId('reclaim-troupe').textContent())!.trim();
  expect(code).toMatch(/^[A-Z0-9]{6,}$/);
  // A fresh browser context (no storage) takes the seat back.
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.goto('/');
  await page.getByRole('tab', { name: 'Reclaim seat' }).click();
  await page.getByLabel('Game id').fill(session.gameId);
  await page.getByRole('combobox', { name: /^Seat/ }).selectOption('troupe');
  await page.getByLabel('Reclaim code').fill(code);
  await page.getByRole('button', { name: 'Reclaim', exact: true }).click();
  await expect(page.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  await expect(page.locator('.gamebar')).toContainText('Playing troupe');
  // The old tab's token was rotated: it says so and stops reconnecting.
  await expect(host.getByText('Seat reclaimed elsewhere')).toBeVisible({ timeout: 20_000 });
  // The server rotates the reclaim code on every reclaim: the new code is shown and stored, the old one is dead.
  const stored = await page.evaluate(() => JSON.parse(sessionStorage.getItem('now.session.v1')!));
  const code2: string = stored.reclaimCode;
  expect(code2).toMatch(/^[A-Z0-9]{6,}$/);
  expect(code2).not.toBe(code);
  await expect(page.getByTestId('rotated-reclaim')).toHaveText(code2);
  await page.getByText('Seat recovery').click();
  await expect(page.getByTestId('reclaim-troupe')).toHaveText(code2);
  // A second reclaim from another fresh context uses the code shown after the first.
  const ctx2 = await browser.newContext();
  const page2 = await ctx2.newPage();
  await page2.goto('/');
  await page2.getByRole('tab', { name: 'Reclaim seat' }).click();
  await page2.getByLabel('Game id').fill(session.gameId);
  await page2.getByRole('combobox', { name: /^Seat/ }).selectOption('troupe');
  // The spent code is refused.
  await page2.getByLabel('Reclaim code').fill(code);
  await page2.getByRole('button', { name: 'Reclaim', exact: true }).click();
  await expect(page2.locator('.error')).toBeVisible();
  await page2.getByLabel('Reclaim code').fill(code2);
  await page2.getByRole('button', { name: 'Reclaim', exact: true }).click();
  await expect(page2.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  await expect(page.getByText('Seat reclaimed elsewhere')).toBeVisible({ timeout: 20_000 });
  await hostCtx.close(); await worldCtx.close(); await ctx.close(); await ctx2.close();
});

// CLI-P0-2 — the hot-seat cover is a full-viewport top layer: while it is up there is no Replay
// button, no replay modal and no seat board in the DOM, and hiding closes an open replay.
test('CLIENT-UX-VEC-91 hot-seat cover leaves no Replay control, replay modal or board in the DOM', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.goto('/');
  await page.getByLabel('Display name').fill('Hotseat');
  await page.getByLabel('Hot-seat (both seats on this device)').check();
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await page.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  const cover = page.getByRole('dialog', { name: 'Pass the device' });
  await expect(cover).toBeVisible({ timeout: 20_000 });
  const assertGated = async () => {
    await expect(page.getByRole('button', { name: 'Replay', exact: true })).toHaveCount(0);
    await expect(page.getByRole('dialog', { name: 'Replay' })).toHaveCount(0);
    await expect(page.locator('.situations, .layout, .loglist, .handtile')).toHaveCount(0);
    // The cover is fixed, opaque and spans the viewport, above everything else.
    const box = await cover.evaluate((el) => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return { w: r.width, h: r.height, pos: cs.position, z: Number(cs.zIndex), bg: cs.backgroundColor }; });
    const vp = page.viewportSize()!;
    expect(box.pos).toBe('fixed');
    expect(box.w).toBeGreaterThanOrEqual(vp.width - 1);
    expect(box.h).toBeGreaterThanOrEqual(vp.height - 1);
    expect(box.z).toBeGreaterThan(50);
    expect(box.bg).not.toMatch(/rgba\(.*, 0(\.\d+)?\)$/);
    // Focus is trapped inside the cover; Escape does not dismiss it.
    for (let i = 0; i < 5; i++) {
      await page.keyboard.press('Tab');
      expect(await cover.evaluate((el) => el.contains(document.activeElement))).toBe(true);
    }
    await page.keyboard.press('Escape');
    await expect(cover).toBeVisible();
  };
  await assertGated();
  // Reveal, open the Troupe's replay, then hide: the replay closes with the board.
  await page.getByRole('button', { name: /Show Troupe board/ }).click();
  await page.getByRole('button', { name: 'Replay', exact: true }).click();
  await expect(page.getByRole('dialog', { name: 'Replay' })).toBeVisible();
  // UX-HOTSEAT-03: "Hide & pass" stays reachable while a dialog covers the header — a real click
  // on the dialog's own control (no synthetic dispatch), and it is keyboard-reachable inside the trap.
  const replayDialog = page.getByRole('dialog', { name: 'Replay' });
  await expect(replayDialog.getByRole('button', { name: 'Hide & pass' })).toBeVisible();
  await replayDialog.getByRole('button', { name: 'Hide & pass' }).click();
  await expect(cover).toBeVisible();
  await assertGated();
  // The cover can switch which seat is revealed without exposing the current one.
  await cover.getByRole('button', { name: /Switch to the World/ }).click();
  await expect(cover.getByRole('button', { name: /Show World board/ })).toBeVisible();
  await assertGated();
  await ctx.close();
});

// N4 (CODE-REVIEW-2): STALE_STATE / seq-advanced welcome no longer silently loses the action. The
// client resyncs and offers ONE user-confirmed retry that resends the SAME commandId with a fresh
// expectedSeq; the server dedupes seat+commandId+body before expectedSeq, so it never applies twice.
test('CLIENT-UX-VEC-79 stale state: resync, one confirmed retry with the same commandId, then review — never applied twice', async ({ browser }) => {
  test.setTimeout(120_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  const sent: any[] = [];
  let staleNext = 0;
  let dropReplyNext = false;
  let droppedReplies = 0;
  await worldCtx.routeWebSocket(/\/socket\?/, (ws) => {
    const server = ws.connectToServer();
    ws.onMessage((m) => {
      let out = m;
      try {
        const f = JSON.parse(String(m));
        if (f.type === 'command') { sent.push(f); if (staleNext > 0) { staleNext--; out = JSON.stringify({ ...f, expectedSeq: 0 }); } }
      } catch { /* not JSON */ }
      server.send(out);
    });
    server.onMessage((m) => {
      try {
        const f = JSON.parse(String(m));
        if (dropReplyNext && f.type === 'events') { droppedReplies++; return; }
      } catch { /* not JSON */ }
      ws.send(m);
    });
  });
  // Re-open the World's socket through the route.
  await world.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await expect(world.locator('.gamebar')).toContainText(/live/i, { timeout: 20_000 });
  const placed = (st: any) => st.log.events.filter((e: any) => e.type === 'SpecialistPlaced').length;
  const banner = world.getByRole('group', { name: 'Unconfirmed action' });

  // 1. STALE_STATE: nothing applied, snapshot applied, retry offered; the confirmed retry applies once.
  const s0 = await seatState(world);
  staleNext = 1;
  await world.getByRole('button', { name: 'Place face up' }).click();
  await expect(world.getByRole('alert')).toContainText(/game moved on/, { timeout: 10_000 });
  await expect(banner).toBeVisible();
  expect(placed(await seatState(world))).toBe(placed(s0));
  await banner.getByRole('button', { name: 'Retry last action' }).click();
  await expect.poll(async () => placed(await seatState(world)), { timeout: 10_000 }).toBe(placed(s0) + 1);
  expect(sent).toHaveLength(2);
  expect(sent[1].commandId).toBe(sent[0].commandId);
  expect(sent[1].expectedSeq).toBe(s0.log.seq);
  await expect(banner).toHaveCount(0);

  // 2. The retry is stale too: no second retry is offered — review the board.
  const s1 = await seatState(world);
  staleNext = 2;
  await world.getByRole('button', { name: 'Place face up' }).click();
  await banner.getByRole('button', { name: 'Retry last action' }).click({ timeout: 10_000 });
  await expect(world.getByRole('alert')).toContainText(/game moved on.*Review the board and choose again/, { timeout: 10_000 });
  await expect(world.getByRole('alert')).not.toContainText(/retry/i);
  await expect(banner).toHaveCount(0);
  expect(placed(await seatState(world))).toBe(placed(s1));

  // 3. The command DID apply but its reply was lost with the socket: the seq-advanced welcome sets it
  // aside; the confirmed retry (same commandId) is answered from the server's dedupe — one apply only.
  dropReplyNext = true;
  const n = sent.length;
  await world.getByRole('button', { name: 'Place face up' }).click();
  await expect.poll(async () => placed(await seatState(world)), { timeout: 10_000 }).toBe(placed(s1) + 1);
  await expect.poll(() => droppedReplies, { timeout: 10_000 }).toBeGreaterThan(0);
  dropReplyNext = false;
  await world.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await expect(banner).toBeVisible({ timeout: 20_000 });
  await banner.getByRole('button', { name: 'Retry last action' }).click();
  await expect(world.getByRole('alert')).toContainText(/already been applied/, { timeout: 10_000 });
  expect(sent[sent.length - 1].commandId).toBe(sent[n].commandId);
  expect(placed(await seatState(world))).toBe(placed(s1) + 1);
  await expect(world.locator('.loglist > *').filter({ hasText: /Specialist Placed/ })).toHaveCount(placed(s1) + 1);
  await hostCtx.close(); await worldCtx.close();
});

// CLI-P1-1 regression guard: a double-click must never produce two commands. One command per seat
// is in flight at a time (controls disable until the server answers). STALE_STATE is NOT
// auto-resent with a fresh expectedSeq (CLIENT-UX-VEC-77's wording) — that turned this exact
// double-submit into a double-apply, so it was rejected.
test('double-clicking a command button applies it exactly once', async ({ browser }) => {
  const { world, hostCtx, worldCtx } = await createAndStart(browser);
  const before = await seatState(world);
  const placeCount = (st: any) => st.log.events.filter((e: any) => e.type === 'SpecialistPlaced').length;
  // Two synchronous clicks (faster than any re-render), then a real double-click for good measure.
  await world.getByRole('button', { name: 'Place face up' }).evaluate((el: HTMLElement) => { el.click(); el.click(); });
  await expect(world.locator('.loglist')).toContainText(/Specialist Placed/, { timeout: 10_000 });
  await world.waitForTimeout(1500);
  const after = await seatState(world);
  expect(placeCount(after)).toBe(placeCount(before) + 1);
  expect(after.pending.setup.placementsLeft).toBe(before.pending.setup.placementsLeft - 1);
  await world.getByRole('button', { name: 'Place face up' }).dblclick();
  await world.waitForTimeout(1500);
  const after2 = await seatState(world);
  expect(placeCount(after2)).toBe(placeCount(after) + 1);
  await hostCtx.close(); await worldCtx.close();
});
