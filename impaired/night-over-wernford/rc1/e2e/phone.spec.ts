import { test, expect } from '@playwright/test';

test('phone portrait lobby and waiting table fit the viewport', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: /Night Over Wernford/i })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Create', exact: true })).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  expect(overflow).toBe(false);
  await page.getByLabel('Display name').fill('PhoneHost');
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await expect(page.getByText(/Waiting for the table/)).toBeVisible();
  const overflow2 = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  expect(overflow2).toBe(false);
});

test('CLIENT-UX-VEC-100 phone portrait can create, start and finish setup', async ({ page }) => {
  test.setTimeout(60_000);
  await page.goto('/');
  await page.getByLabel('Display name').fill('PhoneHotseat');
  await page.getByLabel('Hot-seat (both seats on this device)').check();
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await page.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  await page.getByRole('button', { name: /Show Troupe board/ }).click();
  await expect(page.locator('.situation').first()).toBeVisible({ timeout: 20_000 });
  await page.getByRole('button', { name: 'World view' }).click();
  await page.getByRole('button', { name: /Show World board/ }).click();
  await page.getByRole('button', { name: 'Finish placement' }).click();
  await expect(page.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  expect(overflow).toBe(false);
});

test('phone focus mode: Board / Hand / Actions / Log tabs, hand tile zoom, no horizontal scroll', async ({ page }) => {
  test.setTimeout(60_000);
  const noOverflow = async () => expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2)).toBe(false);
  await page.goto('/');
  await page.getByLabel('Display name').fill('PhoneTabs');
  await page.getByLabel('Hot-seat (both seats on this device)').check();
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await page.getByRole('button', { name: 'Start game' }).click({ timeout: 20_000 });
  await page.getByRole('button', { name: /Show Troupe board/ }).click({ timeout: 20_000 });
  const tabs = page.getByRole('tablist', { name: 'Table sections' });
  await expect(tabs).toBeVisible({ timeout: 20_000 });
  // Board tab: Situations with their route grid; the other panes are not shown.
  await expect(page.getByRole('tab', { name: 'Board' })).toHaveAttribute('aria-selected', 'true');
  await expect(page.locator('.situation').first()).toBeVisible();
  await expect(page.locator('.situation table.routegrid').first()).toContainText(/Approach/);
  await expect(page.locator('.troupestrip')).toContainText(/effort \d\/\d/);
  await expect(page.locator('.loglist')).toBeHidden();
  await expect(page.getByRole('tabpanel', { name: 'Board' })).toBeVisible();
  await noOverflow();
  // Arrow keys move along the tablist (roving focus).
  await page.getByRole('tab', { name: 'Board' }).focus();
  await page.keyboard.press('ArrowRight');
  await expect(page.getByRole('tab', { name: /Hand/ })).toHaveAttribute('aria-selected', 'true');
  await expect(page.getByRole('tab', { name: /Hand/ })).toBeFocused();
  await page.keyboard.press('ArrowLeft');
  await expect(page.getByRole('tab', { name: 'Board' })).toHaveAttribute('aria-selected', 'true');
  // Log and Actions tabs.
  await page.getByRole('tab', { name: 'Log' }).click();
  await expect(page.locator('.loglist')).toBeVisible();
  await expect(page.locator('.loglist')).toContainText(/Arrival|Phase|Setup|Dawn|Game/);
  await page.getByRole('tab', { name: /Actions/ }).click();
  await expect(page.getByText(/World is placing/)).toBeVisible();
  await noOverflow();
  // The World's decision opens its Actions pane by itself.
  await page.getByRole('button', { name: 'World view' }).click();
  await page.getByRole('button', { name: /Show World board/ }).click();
  await expect(page.getByRole('tab', { name: /Actions/ })).toHaveAttribute('aria-selected', 'true');
  const finish = page.getByRole('button', { name: 'Finish placement' });
  await expect(finish).toBeVisible();
  expect((await finish.boundingBox())!.height).toBeGreaterThanOrEqual(44);
  await finish.click();
  await expect(page.locator('.gamebar')).toContainText(/day/i, { timeout: 20_000 });
  await noOverflow();
  // Hand tab: tiles; tapping one opens its rules text, Escape closes it.
  await page.getByRole('tab', { name: /Hand/ }).click();
  await expect(page.locator('.situation').first()).toBeHidden();
  await expect(page.getByRole('tab', { name: /Hand/ })).toHaveAttribute('aria-selected', 'true');
  const tile = page.locator('.handtile').first();
  await expect(tile).toBeVisible();
  const box = await tile.boundingBox();
  expect(box!.height).toBeGreaterThanOrEqual(44);
  await tile.tap();
  const zoom = page.getByRole('dialog');
  await expect(zoom.locator('.cardtext')).toHaveText(/.+/);
  await noOverflow();
  await page.keyboard.press('Escape');
  await expect(zoom).toHaveCount(0);
});
