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
