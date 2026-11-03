/**
 * Perf probe: does the unconditional 1 Hz `setNow` interval in Game.tsx cause long main-thread
 * tasks on a large table? Run while a server is up on :3401:
 *   PLAYWRIGHT_BROWSERS_PATH=.playwright-browsers node review2/repros/client-perf.ts
 */
import { chromium } from '@playwright/test';

const BASE = process.env.PROBE_BASE ?? 'http://127.0.0.1:3401';
const post = async (p: string, b: any) => (await (await fetch(BASE + p, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) })).json());

const created = await post('/api/tables', { name: 'PerfT', allowSpectators: false, timerSeconds: 0 });
const joined = await post(`/api/tables/${created.gameId}/join`, { inviteCode: created.inviteCode, name: 'PerfW' });
await post(`/api/tables/${created.gameId}/start`, { token: created.token });
const session = { gameId: created.gameId, inviteCode: created.inviteCode, token: created.token, seat: 'troupe', hotseat: true, worldToken: joined.token };

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
await ctx.addInitScript((s: any) => { (window as any).__NOW_TEST__ = true; sessionStorage.setItem('now.session.v1', JSON.stringify(s)); }, session);
const page = await ctx.newPage();
await page.goto(BASE + '/');
await page.getByRole('dialog', { name: 'Pass the device' }).waitFor({ timeout: 20000 });
await page.getByRole('button', { name: /Show Troupe board/ }).click();
await page.locator('.situations .situation').first().waitFor({ timeout: 20000 });

const nodes = await page.evaluate(() => document.querySelectorAll('*').length);
// 4x CPU throttle approximates a mid-range phone; measure long tasks during 6 s of idle play.
const cdp = await ctx.newCDPSession(page);
await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
await page.evaluate(() => {
  (window as any).__long = [];
  new PerformanceObserver((list) => { for (const e of list.getEntries()) (window as any).__long.push(Math.round(e.duration)); }).observe({ entryTypes: ['longtask'] });
});
await page.waitForTimeout(6000);
const longTasks: number[] = await page.evaluate(() => (window as any).__long);
await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
console.log(JSON.stringify({
  url: BASE,
  totalDomNodes: nodes,
  throttling: '4x',
  secondsSampled: 6,
  longTasks: longTasks.length,
  longTaskDurationsMs: longTasks,
  longTasksPerSecond: +(longTasks.length / 6).toFixed(2),
  note: 'Game.tsx:47 re-renders the whole table (Board + Hand + CommandPanel + EventLog) every 1000 ms via setNow for the countdown.',
}, null, 2));
await browser.close();
