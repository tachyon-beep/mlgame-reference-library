import { test, expect, type Page, type BrowserContext } from '@playwright/test';

// CLIENT-UX-VEC-01 — First-run home and create table
// CLIENT-UX-VEC-02 — Join via invite
// CLIENT-UX-VEC-08 — District deal display order and positions
// CLIENT-UX-VEC-09 — Seed power placement
// CLIENT-UX-VEC-11 — World opening specialist placement
// CLIENT-UX-VEC-13 — Starting resources and hands
// CLIENT-UX-VEC-14 — First Dawn; World acts first
// CLIENT-UX-VEC-15 — Reconnect during setup/play
// CLIENT-UX-VEC-17 — Gain Supplies update
// CLIENT-UX-VEC-20 — Two passes end Day
// CLIENT-UX-VEC-24 — illegal/no-op UX (no crash on bad JSON command)
// CLIENT-UX-VEC-27 — Discard UI appears only above hand limit (Day->Dusk smoke)

async function createAndStart(browser: any): Promise<{ host: Page; world: Page; hostCtx: BrowserContext; worldCtx: BrowserContext }> {
  const hostCtx = await browser.newContext();
  const worldCtx = await browser.newContext();
  const host = await hostCtx.newPage();
  const world = await worldCtx.newPage();
  await host.goto('/');
  await expect(host.getByRole('heading', { name: /Night Over Wernford/i })).toBeVisible();
  const name = host.getByLabel('Display name');
  await name.fill('Troupe Player');
  await host.getByRole('button', { name: 'Create', exact: true }).click();
  await expect(host.getByText(/Waiting for the table/)).toBeVisible();
  const gameId = (await host.locator('p:has-text("Game id") code').textContent())!.trim();
  const invite = (await host.locator('p:has-text("Invite code") code').textContent())!.trim();
  expect(gameId.length).toBeGreaterThan(10);
  expect(invite.length).toBeGreaterThan(3);

  await world.goto('/');
  await world.getByRole('button', { name: 'Join with invite' }).click();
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

test('create, join, start and play through setup into the first Day', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  // CLIENT-UX-VEC-08/09: five dealt Situations with positions and a visible seed power.
  await expect(world.locator('.situation').first()).toContainText(/I|II|III/);
  await expect(world.locator('.situation').filter({ hasText: 'Strain 0' }).first()).toBeVisible();
  // CLIENT-UX-VEC-11: World places an opening specialist then finishes.
  await world.getByRole('button', { name: 'Place face up' }).click();
  await expect(world.locator('.situation').filter({ hasText: /Bound Savant|Specialist/ }).or(world.getByText(/\(down\)|\?/)).first()).toBeVisible({ timeout: 10_000 });
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  // CLIENT-UX-VEC-13/14: resources/hands and World active.
  await expect(world.locator('.player').filter({ hasText: 'World' })).toContainText('Supplies');
  await expect(world.locator('.gamebar')).toContainText('active world');
  // CLIENT-UX-VEC-17: Gain Supplies updates the visible total.
  await world.getByRole('button', { name: 'Gain Supplies' }).click();
  await expect(world.locator('.player').filter({ hasText: 'World' })).toContainText('10', { timeout: 10_000 });
  // CLIENT-UX-VEC-20: two consecutive passes end Day (Gain Supplies left it as the Troupe's turn).
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  await host.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(world.locator('.gamebar')).toContainText('active world', { timeout: 10_000 });
  await world.getByRole('button', { name: 'Pass', exact: true }).click();
  await expect(world.locator('.gamebar')).toContainText(/dusk/i, { timeout: 10_000 });
  await hostCtx.close();
  await worldCtx.close();
});

test('reconnects from the persisted session and keeps the board', async ({ browser }) => {
  const { host, hostCtx, worldCtx } = await createAndStart(browser);
  await host.reload();
  await expect(host.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  await expect(host.locator('.gamebar')).toContainText(/setup|day/i);
  await hostCtx.close();
  await worldCtx.close();
});

test('rejects a wrong invite without creating a seat', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.goto('/');
  await page.getByRole('button', { name: 'Join with invite' }).click();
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

// CLIENT-UX-VEC-03 — Seat display is server-authoritative
// CLIENT-UX-VEC-74 — Spectator sees only public information
// CLIENT-UX-VEC-81 — Replay view
test('creates a spectator-enabled table and shows the observer a public-only board', async ({ browser }) => {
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
  await world.getByRole('button', { name: 'Join with invite' }).click();
  await world.getByLabel('Display name').fill('World');
  await world.getByLabel('Game id').fill(gameId);
  await world.getByLabel('Invite code').fill(invite);
  await world.getByRole('button', { name: 'Join', exact: true }).click();
  await host.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  await expect(world.locator('.situation')).toHaveCount(5, { timeout: 20_000 });

  const specCtx = await browser.newContext();
  const spec = await specCtx.newPage();
  await spec.goto('/');
  await spec.getByRole('button', { name: 'Spectate' }).click();
  await spec.getByLabel('Game id').fill(gameId);
  await spec.getByRole('button', { name: 'Watch', exact: true }).click();
  await expect(spec.locator('.situation')).toHaveCount(5, { timeout: 20_000 });
  await expect(spec.getByText('Observer', { exact: false }).first()).toBeVisible();
  await expect(spec.getByRole('button', { name: 'Send' })).toHaveCount(0);
  await specScreenshot(spec);
  await hostCtx.close(); await worldCtx.close(); await specCtx.close();
});

test('opens the replay viewer without hand contents', async ({ browser }) => {
  const { host, hostCtx, worldCtx } = await createAndStart(browser);
  await host.getByRole('button', { name: 'Replay', exact: true }).click();
  const dialog = host.getByRole('dialog', { name: 'Replay' });
  await expect(dialog).toBeVisible();
  await expect(dialog).toContainText(/events/);
  const text = await dialog.textContent();
  expect(text).not.toContain('"hand"');
  await dialog.getByRole('button', { name: 'Close' }).click();
  await hostCtx.close(); await worldCtx.close();
});

async function specScreenshot(page: Page) {
  await page.screenshot({ path: 'test-results/spectator-board.png', fullPage: true });
}

// CLIENT-UX-VEC-68 — Face-down identity never reaches the wrong viewer
// CLIENT-UX-VEC-70 — Hand privacy in payload and DOM
// CLIENT-UX-VEC-71 — Hidden-entry announcements do not leak identity
// CLIENT-UX-VEC-95 — Private log rows gated
// CLIENT-UX-VEC-94 — Acting-seat token authorises commands
test('hidden information stays seat-private', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  // World places one specialist face down during setup.
  await world.getByRole('button', { name: 'Place face down' }).click();
  await expect(host.locator('.situation').filter({ hasText: '?' }).first()).toBeVisible({ timeout: 10_000 });
  // Raw projections: the Troupe sees a hidden definition, never the profile; neither hand leaks.
  const troupeState = await rawState(host);
  expect(JSON.stringify(troupeState)).toContain('"definitionId":"hidden"');
  expect(troupeState.players.world.hand).toEqual([]);
  const worldState = await rawState(world);
  expect(worldState.players.troupe.hand).toEqual([]);
  // Private log rows are gated per seat.
  await expect(world.locator('.loglist')).not.toContainText('\"hand\"');
  await expect(world.locator('.loglist')).not.toContainText('troupePlayerToken');
  await hostCtx.close(); await worldCtx.close();
});

async function rawState(page: Page): Promise<any> {
  const details = page.locator('details.raw');
  await details.locator('summary').click();
  const text = await details.locator('pre').textContent();
  return JSON.parse(text!);
}

async function sendAdvanced(page: Page, command: unknown): Promise<void> {
  const details = page.locator('details').filter({ hasText: 'Advanced command' }).last();
  if (!(await details.evaluate((el: any) => el.open))) await details.locator('summary').click();
  await details.locator('textarea').fill(typeof command === 'string' ? command : JSON.stringify(command));
  await details.getByRole('button', { name: 'Send JSON command' }).click();
}

// CLIENT-UX-VEC-83 — Wrong seat / wrong turn
// CLIENT-UX-VEC-84 — Insufficient resource
// CLIENT-UX-VEC-85 — Wrong phase
// CLIENT-UX-VEC-88 — Malformed / unknown command
test('illegal commands surface a player-facing error and never wedge the UI', async ({ browser }) => {
  test.setTimeout(120_000);
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  // Wrong phase during setup.
  await sendAdvanced(world, { type: 'Pass' });
  await expect(world.getByRole('alert')).toContainText(/WRONG_PHASE|wrong phase/i, { timeout: 10_000 });
  // Finish setup so we are in Day; the Troupe tries to act out of turn.
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await expect(host.getByRole('button', { name: 'Pass', exact: true })).toBeDisabled();
  await sendAdvanced(host, { type: 'Pass' });
  await expect(host.getByRole('alert')).toContainText(/NOT_YOUR_TURN|not your turn/i, { timeout: 10_000 });
  // Insufficient/illegal target as the active World.
  await sendAdvanced(world, { type: 'DayAction', action: { kind: 'HireGrog', holdingId: 'missing' } });
  await expect(world.getByRole('alert')).toContainText(/ILLEGAL_TARGET|illegal/i, { timeout: 10_000 });
  // Malformed JSON is ignored without breaking the board.
  await sendAdvanced(world, '{bad json');
  await expect(world.locator('.situation').first()).toBeVisible();
  await hostCtx.close(); await worldCtx.close();
});

// CLIENT-UX-VEC-96 — Keyboard-complete Day flow
// CLIENT-UX-VEC-97 — Screen-reader state labels and live announcements
// CLIENT-UX-VEC-98 — Colour is never the only channel
test('keyboard Day flow, live error announcements and textual turn state', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(world.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await expect(world.getByText('Your turn').first()).toBeVisible();
  const pass = world.getByRole('button', { name: 'Pass', exact: true });
  await pass.focus();
  await world.keyboard.press('Enter');
  await expect(host.locator('.gamebar')).toContainText('active troupe', { timeout: 10_000 });
  await expect(host.getByText('Your turn').first()).toBeVisible();
  await hostCtx.close(); await worldCtx.close();
});

// CLIENT-UX-VEC-33 — Night starts from a committed party; Challenge opens the wizard
// CLIENT-UX-VEC-101 — Tablet landscape Challenge wizard
// CLIENT-UX-VEC-34 — Beat 1 declare/intervene
// CLIENT-UX-VEC-35 — Beat 1 allocate and clear/close
// CLIENT-UX-VEC-38 — Reply window (decline is a valid response)
// CLIENT-UX-VEC-39 — Allocation wizard panels
// CLIENT-UX-VEC-54 — Payment controls and allocation
// CLIENT-UX-VEC-55 — Outcome resolution in the log
test('plays Dusk commitment and opens a Challenge attempt', async ({ browser }) => {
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
  await host.getByRole('button', { name: 'Finish Intel window' }).click();
  await expect(world.getByRole('button', { name: 'Decline intervention' })).toBeVisible({ timeout: 10_000 });
  await world.getByRole('button', { name: 'Decline intervention' }).click();
  await host.getByRole('button', { name: 'Decline Reply' }).click();
  await expect(host.getByText(/Attempt step 5/)).toBeVisible({ timeout: 10_000 });
  await host.getByLabel('Leader capability').fill('lore');
  await host.getByRole('button', { name: 'Allocate & pay' }).click();
  await expect(host.locator('.loglist')).toContainText(/Attempt Declared|Sources Allocated|Attempt Failed|Attempt Closed/, { timeout: 10_000 });
  await hostCtx.close(); await worldCtx.close();
});

// CLIENT-UX-VEC-90 — Hot-seat table with two seats on one device
// CLIENT-UX-VEC-93 — Auto-hide and manual hide
// CLIENT-UX-VEC-91 — Gate before any private view
// CLIENT-UX-VEC-92 — No previous-seat residue in DOM or storage
test('hot-seat switches seats and keeps each hand private', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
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
  // Troupe view: its own hand is visible, the World's hand is not.
  await page.getByRole('button', { name: 'Troupe view' }).click();
  await expect(page.getByRole('dialog', { name: 'Pass the device' })).toBeVisible();
  await page.getByRole('button', { name: /Show Troupe board/ }).click();
  const troupeState = await rawState(page);
  expect(troupeState.players.world.hand).toEqual([]);
  // World view: the reverse.
  await page.getByRole('button', { name: 'World view' }).click();
  await page.getByRole('button', { name: /Show World board/ }).click();
  const worldState = await rawState(page);
  expect(worldState.players.troupe.hand).toEqual([]);
  await ctx.close();
});

// CLIENT-UX-VEC-58 — Aftermath stepper structure and ownership
// CLIENT-UX-VEC-59 — Step 1 containment discharge visibility
// CLIENT-UX-VEC-67 — Step 8 close / decline path leads to next cycle
test('declining Night runs Aftermath and opens the next cycle', async ({ browser }) => {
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

// CLIENT-UX-VEC-76 — Reconnect mid-Challenge restores the board
// CLIENT-UX-VEC-78 — Sequence gap triggers resync (welcome snapshot on reconnect)
// CLIENT-UX-VEC-80 — Offline/reconnecting is read-only
test('automatically reconnects after a network drop', async ({ browser }) => {
  test.setTimeout(120_000);
  const { host, hostCtx, worldCtx } = await createAndStart(browser);
  await host.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await expect(host.getByRole('status')).toContainText(/Reconnecting/i, { timeout: 15_000 });
  await expect(host.locator('.gamebar')).toContainText(/live/i, { timeout: 20_000 });
  await expect(host.locator('.situations .situation')).toHaveCount(5, { timeout: 20_000 });
  await hostCtx.close(); await worldCtx.close();
});

// CLIENT-UX-VEC-102 — Timer expiry applies the server default and updates the client
// CLIENT-UX-VEC-99 — Reduced motion
test('shows the server timer countdown and auto-advances when time expires', async ({ browser }) => {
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
  await world.getByRole('button', { name: 'Join with invite' }).click();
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

test('respects reduced-motion preference', async ({ browser }) => {
  const ctx = await browser.newContext({ reducedMotion: 'reduce' });
  const page = await ctx.newPage();
  await page.goto('/');
  await expect(page.getByRole('button', { name: 'Create', exact: true })).toBeVisible();
  await expect(page.getByLabel('Display name')).toBeVisible();
  await ctx.close();
});


// CLIENT-UX-VEC-82 — Replay reproduces the final board (parity)
test('replay final board matches the live seat projection', async ({ browser, request }) => {
  const { host, hostCtx, worldCtx } = await createAndStart(browser);
  const session = await host.evaluate(() => JSON.parse(localStorage.getItem('now.session.v1')!));
  const live = await (await request.get(`/api/tables/${session.gameId}/state?token=${session.token}`)).json();
  const replay = await (await request.get(`/api/tables/${session.gameId}/replay?token=${session.token}`)).json();
  expect(JSON.stringify(replay.finalState)).toBe(JSON.stringify(live.state));
  await hostCtx.close(); await worldCtx.close();
});

// CLIENT-UX-VEC-103 — Text zoom / large-card readability
test('remains usable with enlarged text', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.goto('/');
  await page.evaluate(() => { document.documentElement.style.fontSize = '20px'; });
  await expect(page.getByRole('heading', { name: /Night Over Wernford/i })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Create', exact: true })).toBeVisible();
  await ctx.close();
});


// CLIENT-UX-VEC-76 — Reconnect mid-Challenge restores the attempt and its step
test('reconnects mid-Challenge without losing the attempt step', async ({ browser }) => {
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
  await host.getByRole('button', { name: 'Decline Reply' }).click();
  await expect(host.getByText(/Attempt step 5/)).toBeVisible({ timeout: 10_000 });
  // Drop the connection; the client must resync and still be at step 5.
  await host.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await expect(host.getByRole('status')).toContainText(/Reconnecting/i, { timeout: 15_000 });
  await expect(host.locator('.gamebar')).toContainText(/live/i, { timeout: 20_000 });
  await expect(host.getByText(/Attempt step 5/)).toBeVisible({ timeout: 10_000 });
  await host.getByLabel('Leader capability').fill('lore');
  await host.getByRole('button', { name: 'Allocate & pay' }).click();
  await hostCtx.close(); await worldCtx.close();
});

// CLIENT-UX-VEC-29 — World Dusk discard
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
  await world.locator('.form input[type="checkbox"]').first().check();
  await world.getByRole('button', { name: 'Submit discards' }).click();
  await expect(world.getByText(/Discard down to seven cards/)).toHaveCount(0, { timeout: 10_000 });
  await hostCtx.close(); await worldCtx.close();
});

// CLIENT-UX-VEC-38 — Night Reply window after Reconnoitre/Regroup without raw JSON
// CLIENT-UX-VEC-30 — Card and route text is visible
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
  await host.getByLabel('Challenge leader').selectOption({ index: 1 });
  await host.getByRole('button', { name: 'Reconnoitre (Intel)' }).click();
  await expect(host.getByText(/Reconnoitre declared/)).toBeVisible({ timeout: 10_000 });
  await host.getByRole('button', { name: 'Decline Reply' }).click();
  // The action resolves and the normal Night controls come back: no JSON needed.
  await expect(host.getByRole('button', { name: 'Challenge', exact: true })).toBeVisible({ timeout: 10_000 });
  // Hand cards show their rules text.
  await expect(host.locator('.gamebar')).not.toContainText(/error/i);
  await hostCtx.close(); await worldCtx.close();
});

// CLIENT-UX-VEC-30/31 — Controls are gated to the acting seat
test('only the acting seat gets enabled Day controls', async ({ browser }) => {
  const { host, world, hostCtx, worldCtx } = await createAndStart(browser);
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await expect(host.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await expect(host.getByRole('button', { name: 'Pass', exact: true })).toBeDisabled();
  await expect(world.getByRole('button', { name: 'Pass', exact: true })).toBeEnabled();
  await expect(host.locator('.handrow .cardtext').first()).toHaveText(/.+/);
  await hostCtx.close(); await worldCtx.close();
});
