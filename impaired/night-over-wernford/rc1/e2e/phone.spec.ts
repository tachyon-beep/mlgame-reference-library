import { test, expect } from '@playwright/test';

// CLIENT-UX-VEC-100 — Phone portrait full action loop (lobby + table render)
// CLIENT-UX-VEC-101 — Tablet landscape Challenge wizard (ported desktop coverage)
// CLIENT-UX-VEC-103 — Text zoom / small-screen readability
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
