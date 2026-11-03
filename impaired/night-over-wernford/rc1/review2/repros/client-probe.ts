/**
 * Client/E2E audit probes for Night Over Wernford RC1.0 at HEAD 11d0d61.
 *
 * Run (server must already be up on :3401 serving apps/web/dist, temp DATA_DIR, ALLOW_TEST_SEED=1):
 *   PLAYWRIGHT_BROWSERS_PATH=.playwright-browsers npx tsx review2/repros/client-probe.ts
 *
 * Each probe prints a JSON line [probe] name {...}; screenshots land next to this file.
 * The script only uses the public HTTP/WS surface plus the client's own test hook
 * (window.__NOW_TEST__ -> __NOW_CLOSE_SOCKETS__) — it never modifies the repo or the server.
 */
import { chromium, type BrowserContext, type Page } from '@playwright/test';

const BASE = process.env.PROBE_BASE ?? 'http://127.0.0.1:3401';
const out: Record<string, any> = {};
const log = (name: string, data: any) => { out[name] = data; console.log(`[probe] ${name} ${JSON.stringify(data)}`); };

async function post(path: string, body: any): Promise<any> {
  const res = await fetch(BASE + path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(`POST ${path} -> ${res.status} ${JSON.stringify(data)}`);
  return data;
}
async function get(path: string): Promise<any> {
  const res = await fetch(BASE + path);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(`GET ${path} -> ${res.status} ${JSON.stringify(data)}`);
  return data;
}
const stateOf = async (gameId: string, token: string): Promise<any> => (await get(`/api/tables/${gameId}/state?token=${encodeURIComponent(token)}`)).state;

interface Table { gameId: string; inviteCode: string; troupe: string; world: string }

async function makeTable(hotseat = false): Promise<Table> {
  const created = await post('/api/tables', { name: 'ProbeT', allowSpectators: false, timerSeconds: 0 });
  const joined = await post(`/api/tables/${created.gameId}/join`, { inviteCode: created.inviteCode, name: 'ProbeW' });
  if (hotseat) await post(`/api/tables/${created.gameId}/start`, { token: created.token });
  return { gameId: created.gameId, inviteCode: created.inviteCode, troupe: created.token, world: joined.token };
}

function sessionFor(t: Table, kind: 'troupe' | 'world' | 'hotseat'): any {
  if (kind === 'hotseat') return { gameId: t.gameId, inviteCode: t.inviteCode, token: t.troupe, seat: 'troupe', hotseat: true, worldToken: t.world };
  return { gameId: t.gameId, inviteCode: t.inviteCode, token: kind === 'troupe' ? t.troupe : t.world, seat: kind };
}

async function openPage(browser: any, session: any, viewport = { width: 1280, height: 900 }, extraCtx: any = {}): Promise<Page> {
  const ctx: BrowserContext = await browser.newContext({ viewport, ...extraCtx });
  await ctx.addInitScript((s) => { (window as any).__NOW_TEST__ = true; try { sessionStorage.setItem('now.session.v1', JSON.stringify(s)); } catch { /* */ } }, session);
  const page = await ctx.newPage();
  page.on('console', (m) => { if (m.type() === 'error') console.log('[browser-console]', m.text()); });
  await page.goto(BASE + '/');
  return page;
}

/* ------------------------------------------------------------------ probe 1: hot-seat privacy */
async function probeHotseat(browser: any) {
  const t = await makeTable(true);
  const page = await openPage(browser, sessionFor(t, 'hotseat'));
  const cover = page.getByRole('dialog', { name: 'Pass the device' });
  await cover.waitFor({ timeout: 20000 });
  const gatedDom = await page.evaluate(() => ({
    boards: document.querySelectorAll('.situations .situation').length,
    layouts: document.querySelectorAll('.layout').length,
    tiles: document.querySelectorAll('.handtile').length,
    logs: document.querySelectorAll('.loglist').length,
    replayButtons: [...document.querySelectorAll('button')].filter((b) => b.textContent === 'Replay').length,
    announcer: document.querySelector('[data-testid="announcer"]')?.textContent,
    coverAnnounces: document.querySelector('[role="dialog"][aria-label="Pass the device"]')?.textContent?.slice(0, 80),
    title: document.title,
  }));
  await page.evaluate(() => {
    const w = window as any;
    w.__frames = [];
    const loop = () => {
      const pressed = [...document.querySelectorAll('button[aria-pressed]')].find((b) => b.getAttribute('aria-pressed') === 'true');
      w.__frames.push({
        view: pressed?.textContent ?? null,
        board: document.querySelectorAll('.situations .situation').length,
        tiles: document.querySelectorAll('.handtile').length,
        log: document.querySelectorAll('.loglist').length,
        cover: Boolean(document.querySelector('[role="dialog"][aria-label="Pass the device"]')),
        replay: document.querySelectorAll('[role="dialog"][aria-label="Replay"]').length,
      });
      if (w.__frames.length < 1200) requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  });
  await page.getByRole('button', { name: /Show Troupe board/ }).click();
  await page.locator('.situations .situation').first().waitFor();
  await page.waitForTimeout(150);
  await page.getByRole('button', { name: 'World view' }).click();
  await page.getByRole('dialog', { name: 'Pass the device' }).waitFor();
  await page.waitForTimeout(500);
  const frames: any[] = await page.evaluate(() => (window as any).__frames);
  const seatSwitchLeakFrames = frames.filter((f) => f.view === 'World view' && f.board > 0 && !f.cover);
  const boardWhileCovered = frames.filter((f) => f.cover && (f.board > 0 || f.tiles > 0 || f.log > 0 || f.replay > 0));
  // Replay while revealed, then hide: the replay modal must close with the board.
  await page.getByRole('button', { name: /Show World board/ }).click();
  await page.locator('.situations .situation').first().waitFor();
  await page.getByRole('button', { name: 'Replay', exact: true }).click();
  await page.getByRole('dialog', { name: 'Replay' }).waitFor();
  const replayOpened = await page.getByRole('dialog', { name: 'Replay' }).isVisible();
  // UX-HOTSEAT-03: the header's persistent "Hide board" control is physically covered by the fixed
  // replay modal (the e2e hides via dispatchEvent for the same reason) — record whether a pointer
  // click is reachable, then dispatch the click as the e2e does.
  const pointerHide = await page.getByRole('button', { name: 'Hide board' }).click({ timeout: 1500 }).then(() => 'clicked').catch((e: Error) => String(e.message).split('\n')[0]);
  const hideDispatch = await page.getByRole('button', { name: 'Hide board' }).dispatchEvent('click').then(() => 'dispatched');
  await page.getByRole('dialog', { name: 'Pass the device' }).waitFor();
  const afterHide = await page.evaluate(() => ({
    boards: document.querySelectorAll('.situations .situation').length,
    replay: document.querySelectorAll('[role="dialog"][aria-label="Replay"]').length,
    replayButtons: [...document.querySelectorAll('button')].filter((b) => b.textContent === 'Replay').length,
    coverStyle: (() => { const el = document.querySelector('[role="dialog"][aria-label="Pass the device"]') as HTMLElement; const cs = el && getComputedStyle(el); const r = el?.getBoundingClientRect(); return cs && r ? { position: cs.position, z: Number(cs.zIndex), w: Math.round(r.width), h: Math.round(r.height), bg: cs.backgroundColor } : null; })(),
    gatedAnnouncer: document.querySelector('[data-testid="announcer"]')?.textContent,
  }));
  await page.screenshot({ path: 'review2/repros/client-hotseat-covered.png' });
  log('hotseat-privacy', { gameId: t.gameId, gatedDom, framesSampled: frames.length, seatSwitchLeakFrames: seatSwitchLeakFrames.length, boardWhileCoveredFrames: boardWhileCovered.length, replayOpenedWhileRevealed: replayOpened, hideBoardPointerClick: pointerHide, hideBoardDispatch: hideDispatch, afterHide });
  return t;
}

/* --------------------------------------------- probe 2: gating payload truthfulness + log reload */
async function cardData(): Promise<any> {
  return get('/api/data');
}
async function probeGating(browser: any) {
  const t = await makeTable(false);
  const world = await openPage(browser, sessionFor(t, 'world'));
  const troupe = await openPage(browser, sessionFor(t, 'troupe'));
  await post(`/api/tables/${t.gameId}/start`, { token: t.troupe });
  await world.locator('.situations .situation').first().waitFor({ timeout: 20000 });
  await troupe.locator('.situations .situation').first().waitFor({ timeout: 20000 });
  const data = await cardData();
  const capsOf = (definitionId: string) => (data.cards.find((c: any) => c.id === definitionId)?.capabilities ?? []).map((c: any) => String(c.capability));

  await world.getByRole('button', { name: 'Finish placement' }).click();
  await world.locator('.gamebar').filter({ hasText: /day/i }).waitFor({ timeout: 20000 });
  // A legal first Seal: works, spends the World's action, passes the turn.
  const sealEnabled = await world.getByRole('button', { name: 'Seal route' }).isEnabled();
  await world.getByRole('button', { name: 'Seal route' }).click();
  await world.waitForTimeout(900);
  const afterFirstSeal = await stateOf(t.gameId, t.world);
  const firstSealApplied = afterFirstSeal.log.events.some((e: any) => e.type === 'SealPlaced');
  // Give the turn back to the World, then re-submit the same stage/route: the control stays enabled
  // because the descriptor is group-less (no input.options), but the engine rejects the duplicate.
  await troupe.getByRole('button', { name: 'Pass', exact: true }).click();
  await world.locator('.gamebar').filter({ hasText: /active world/i }).waitFor({ timeout: 20000 });
  const duplicateSealEnabled = await world.getByRole('button', { name: 'Seal route' }).isEnabled();
  await world.getByRole('button', { name: 'Seal route' }).click();
  await world.waitForTimeout(900);
  const duplicateSealAlert = (await world.getByRole('alert').count()) ? await world.getByRole('alert').first().textContent() : null;
  const sealLog = (await world.locator('.loglist').textContent()) ?? '';
  // One more World action (a legal Gain Supplies) to reset the pass counter and give the Troupe the turn.
  await world.getByRole('button', { name: 'Gain Supplies' }).click();
  await troupe.locator('.gamebar').filter({ hasText: /active troupe/i }).waitFor({ timeout: 20000 });
  const ts = await stateOf(t.gameId, t.troupe);
  const creatures = ts.players.troupe.creatures as any[];
  const nonMagic = creatures.find((c) => !capsOf(String(c.definitionId)).includes('magic') && (c.effort ?? 0) >= 1)
    ?? creatures.find((c) => !capsOf(String(c.definitionId)).includes('magic'));
  const magicCount = creatures.filter((c) => capsOf(String(c.definitionId)).includes('magic')).length;
  await troupe.getByLabel('Day person').selectOption(nonMagic.id);
  const distilEnabledAfterPick = await troupe.getByRole('button', { name: 'Distil' }).isEnabled();
  await troupe.getByRole('button', { name: 'Distil' }).click();
  await troupe.waitForTimeout(900);
  const distilAlert = (await troupe.getByRole('alert').count()) ? await troupe.getByRole('alert').first().textContent() : null;

  // CLIENT-13 presence: close the World page — is an opponent-disconnected state shown anywhere?
  await world.context().close();
  await troupe.waitForTimeout(1500);
  const presenceText = await troupe.evaluate(() => /disconnected|offline opponent|opponent/i.test(document.body.innerText));

  // Event log seed after reload (CLI-P2-1).
  const seated = await stateOf(t.gameId, t.troupe);
  const projected = seated.log.events.length;
  const beforeRows = await troupe.evaluate(() => document.querySelectorAll('.loglist > div').length);
  const firstRowBefore = await troupe.evaluate(() => document.querySelector('.loglist > div')?.textContent?.slice(0, 60));
  await troupe.reload();
  await troupe.locator('.situations .situation').first().waitFor({ timeout: 20000 });
  await troupe.locator('.loglist').waitFor();
  await troupe.waitForTimeout(400);
  const afterRows = await troupe.evaluate(() => document.querySelectorAll('.loglist > div').length);
  const firstRowAfter = await troupe.evaluate(() => document.querySelector('.loglist > div')?.textContent?.slice(0, 60));
  log('gating-truthfulness', {
    seal: { buttonEnabled: sealEnabled, firstSealApplied, activeSeatAfterSeal: afterFirstSeal.activeSeat, duplicateSealEnabled, duplicateSealAlert, logHasSealLines: /seal/i.test(sealLog) },
    distil: { magicCreatures: magicCount, chosen: { id: nonMagic.id, name: nonMagic.rulesName, effort: nonMagic.effort }, distilEnabledAfterPick, alert: distilAlert },
    opponentPresenceIndicator: presenceText,
    logSeed: { projectedLogEvents: projected, rowsBeforeReload: beforeRows, rowsAfterReload: afterRows, firstRowBefore, firstRowAfter },
  });
  await troupe.screenshot({ path: 'review2/repros/client-log-after-reload.png' });
}

/* ------------------------------------- probe 3: in-flight command survives a socket drop (same commandId) */
async function probeInflightResend(browser: any) {
  const t = await makeTable(false);
  const page = await openPage(browser, sessionFor(t, 'world'));
  await post(`/api/tables/${t.gameId}/start`, { token: t.troupe });
  await page.locator('.situations .situation').first().waitFor({ timeout: 20000 });
  const seen: { id: string; forwarded: boolean; type: string }[] = [];
  let dropped = false;
  await page.routeWebSocket(/\/socket/, (ws) => {
    const server = ws.connectToServer();
    ws.onMessage((msg) => {
      const text = typeof msg === 'string' ? msg : msg.toString();
      try {
        const m = JSON.parse(text);
        if (m?.type === 'command') {
          const forward = dropped;
          if (!dropped) dropped = true;
          seen.push({ id: String(m.commandId), forwarded: forward, type: String(m.command?.type) });
          if (!forward) return;
        }
      } catch { /* not JSON */ }
      server.send(text);
    });
    server.onMessage((msg) => ws.send(msg));
  });
  await page.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await page.waitForTimeout(1200);
  const before = await stateOf(t.gameId, t.world);
  await page.getByRole('button', { name: 'Finish placement' }).click();
  await page.waitForTimeout(400);
  await page.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await page.locator('.gamebar').filter({ hasText: /live/i }).waitFor({ timeout: 30000 });
  await page.waitForTimeout(1500);
  const after = await stateOf(t.gameId, t.world);
  log('inflight-resend', {
    commandFrames: seen,
    framesCaptured: seen.length,
    sameCommandIdResent: seen.length >= 2 && seen[0]!.id === seen[1]!.id,
    secondsFrameForwarded: seen.length >= 2 && seen[1]!.forwarded === true,
    phases: { before: before.phase.kind, after: after.phase.kind },
    openingPlacementFinishedEvents: after.log.events.filter((e: any) => e.type === 'OpeningPlacementFinished').length,
    appliedExactlyOnce: after.phase.kind === 'day' && after.log.events.filter((e: any) => e.type === 'OpeningPlacementFinished').length === 1,
  });
}

/* --------------------------------- probe 4: STALE_STATE response is applied, no auto-retry, friendly copy */
async function probeStaleState(browser: any) {
  const t = await makeTable(false);
  const page = await openPage(browser, sessionFor(t, 'world'));
  await post(`/api/tables/${t.gameId}/start`, { token: t.troupe });
  await page.locator('.situations .situation').first().waitFor({ timeout: 20000 });
  const frames: any[] = [];
  await page.routeWebSocket(/\/socket/, (ws) => {
    const server = ws.connectToServer();
    ws.onMessage((msg) => {
      const text = typeof msg === 'string' ? msg : msg.toString();
      try {
        const m = JSON.parse(text);
        if (m?.type === 'command') { frames.push(m); m.expectedSeq = 424242; server.send(JSON.stringify(m)); return; }
      } catch { /* not JSON */ }
      server.send(text);
    });
    server.onMessage((msg) => ws.send(msg));
  });
  await page.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await page.waitForTimeout(1500);
  const before = await stateOf(t.gameId, t.world);
  await page.getByRole('button', { name: 'Finish placement' }).click();
  await page.waitForTimeout(1500);
  const alert = (await page.getByRole('alert').count()) ? await page.getByRole('alert').first().textContent() : null;
  const after = await stateOf(t.gameId, t.world);
  const control = await page.getByRole('button', { name: 'Finish placement' }).evaluate((el: any) => ({ disabled: el.disabled, title: el.title }));
  log('stale-state', {
    commandFramesSent: frames.length,
    alert,
    friendlyStaleCopy: Boolean(alert && /moved on/i.test(alert)),
    rawStaleCodeShown: Boolean(alert && /STALE_STATE/.test(alert)),
    placementsLeftBefore: before.pending?.setup?.placementsLeft,
    placementsLeftAfter: after.pending?.setup?.placementsLeft,
    retried: frames.length > 1,
    controlAfterError: control,
  });
  await page.screenshot({ path: 'review2/repros/client-stale-state.png' });
}

/* ------------------- probe 5: reconnect after seq advanced -> command dropped (VEC-77 second half) */
async function probeDroppedOnAdvance(browser: any) {
  const t = await makeTable(false);
  const page = await openPage(browser, sessionFor(t, 'world'));
  const page2 = await openPage(browser, sessionFor(t, 'world'));
  await post(`/api/tables/${t.gameId}/start`, { token: t.troupe });
  await page.locator('.situations .situation').first().waitFor({ timeout: 20000 });
  await page2.locator('.situations .situation').first().waitFor({ timeout: 20000 });
  const sent: string[] = [];
  let blocked = false;
  let droppedFirst = false;
  await page.routeWebSocket(/\/socket/, (ws) => {
    if (blocked) { ws.close(); return; } // refuse the reconnect while the other tab advances the game
    const server = ws.connectToServer();
    ws.onMessage((msg) => {
      const text = typeof msg === 'string' ? msg : msg.toString();
      try {
        const m = JSON.parse(text);
        if (m?.type === 'command') {
          sent.push(String(m.commandId));
          if (!droppedFirst) { droppedFirst = true; return; }
        }
      } catch { /* not JSON */ }
      server.send(text);
    });
    server.onMessage((msg) => ws.send(msg));
  });
  await page.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await page.waitForTimeout(1200);
  blocked = true;
  await page.getByRole('button', { name: 'Finish placement' }).click();
  await page.waitForTimeout(300);
  await page.evaluate(() => (window as any).__NOW_CLOSE_SOCKETS__?.());
  await page2.getByRole('button', { name: 'Finish placement' }).click();
  await page2.locator('.gamebar').filter({ hasText: /day/i }).waitFor({ timeout: 20000 });
  await page.waitForTimeout(1200);
  blocked = false;
  await page.locator('.gamebar').filter({ hasText: /live/i }).waitFor({ timeout: 30000 });
  await page.waitForTimeout(2000);
  const alert = (await page.getByRole('alert').count()) ? await page.getByRole('alert').first().textContent() : null;
  const after = await stateOf(t.gameId, t.world);
  const finishedEvents = after.log.events.filter((e: any) => e.type === 'OpeningPlacementFinished').length;
  log('dropped-on-advance', {
    commandFramesCaptured: sent,
    alert,
    showsMovedOnNotice: Boolean(alert && /moved on/i.test(alert)),
    commandAutoRetried: sent.length > 1,
    finalPhase: after.phase.kind,
    openingPlacementFinishedEvents: finishedEvents,
  });
}

/* ----------------------------------------- probe 6: phone layout + action loop + a11y smoke */
async function probePhone(browser: any) {
  const t = await makeTable(true);
  const page = await openPage(browser, sessionFor(t, 'hotseat'), { width: 390, height: 844 }, { isMobile: true, hasTouch: true });
  await page.getByRole('dialog', { name: 'Pass the device' }).waitFor({ timeout: 20000 });
  await page.getByRole('button', { name: /Show Troupe board/ }).click();
  const tabs = page.getByRole('tablist', { name: 'Table sections' });
  await tabs.waitFor({ timeout: 20000 });
  const overflowBoard = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  await page.getByRole('button', { name: 'World view' }).click();
  await page.getByRole('button', { name: /Show World board/ }).click();
  await page.waitForTimeout(400);
  const actionsTab = page.getByRole('tab', { name: /Actions/ });
  const actionsAutoOpened = await actionsTab.getAttribute('aria-selected');
  const finishBox = await page.getByRole('button', { name: 'Finish placement' }).boundingBox();
  await page.getByRole('button', { name: 'Finish placement' }).click();
  await page.locator('.gamebar').filter({ hasText: /day/i }).waitFor({ timeout: 20000 });
  await page.waitForTimeout(500);
  const passBox = await page.getByRole('button', { name: 'Pass', exact: true }).boundingBox();
  const overflowDay = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  const visiblePanes = await page.evaluate(() => [...document.querySelectorAll('.pane')].filter((p) => (p as HTMLElement).offsetParent !== null).map((p) => p.id));
  await page.getByRole('tab', { name: 'Board' }).focus();
  await page.keyboard.press('ArrowRight');
  const focusedTab = await page.evaluate(() => document.activeElement?.textContent);
  const a11y = await page.evaluate(() => {
    const article = document.querySelector('.situations .situation') as HTMLElement | null;
    return {
      articleAriaLabel: article?.getAttribute('aria-label') ?? null,
      articleHasRouteGrid: Boolean(article?.querySelector('table.routegrid')),
      skipLink: Boolean(document.querySelector('a[href^="#"]')),
      disabledWithReasonInline: [...document.querySelectorAll('button[disabled][data-reason]')].slice(0, 4).map((b) => ({ text: b.textContent, reason: b.getAttribute('data-reason'), inlineReason: Boolean(b.parentElement?.querySelector('.gatenote')) })),
      liveRegions: [...document.querySelectorAll('[aria-live],[role="status"],[role="alert"]')].map((el) => ({ role: el.getAttribute('role'), live: el.getAttribute('aria-live'), id: (el as HTMLElement).dataset?.testid ?? null })),
    };
  });
  log('phone-focus-mode', {
    viewport: '390x844', tabsVisible: await tabs.isVisible(), overflowBoard, actionsAutoOpened,
    finishButtonHeight: finishBox ? Math.round(finishBox.height) : null,
    passButtonHeight: passBox ? Math.round(passBox.height) : null,
    overflowDay, visiblePanes, focusedTab, a11y,
  });
  await page.screenshot({ path: 'review2/repros/client-phone.png' });
}

/* ------------------------------ probe 7: Intel windows reachable (Day, Dusk:intel, Challenge 1b) */
async function probeIntelWindows(browser: any) {
  const t = await makeTable(false);
  const world = await openPage(browser, sessionFor(t, 'world'));
  const troupe = await openPage(browser, sessionFor(t, 'troupe'));
  await post(`/api/tables/${t.gameId}/start`, { token: t.troupe });
  await world.locator('.situations .situation').first().waitFor({ timeout: 20000 });
  await troupe.locator('.situations .situation').first().waitFor({ timeout: 20000 });
  // World places two face-down specialists at the same Situation: one Intel spend each window.
  await world.getByRole('button', { name: 'Place face down' }).click();
  await world.waitForTimeout(700);
  await world.getByRole('button', { name: 'Place face down' }).click();
  await world.waitForTimeout(700);
  const ws = await stateOf(t.gameId, t.world);
  const sit = ws.situations.find((s: any) => s.zone.support.some((r: any) => r.face === 'down'));
  const sitId = sit.id;
  await world.getByRole('button', { name: 'Finish placement' }).click();
  await world.locator('.gamebar').filter({ hasText: /day/i }).waitFor({ timeout: 20000 });
  const gather = async () => {
    await world.getByRole('button', { name: 'Pass', exact: true }).click();
    await troupe.locator('.gamebar').filter({ hasText: /active troupe/i }).waitFor({ timeout: 20000 });
    const ts = await stateOf(t.gameId, t.troupe);
    const person = ts.players.troupe.creatures.find((c: any) => (c.effort ?? 0) >= 1);
    await troupe.getByLabel('Day person').selectOption(person.id);
    await troupe.getByLabel('Target Situation').selectOption(sitId);
    await troupe.getByRole('button', { name: 'Reconnoitre', exact: true }).click();
    await troupe.locator('.loglist').filter({ hasText: /Reconnoitre Performed/ }).waitFor({ timeout: 15000 });
  };
  await gather();
  await gather();
  // Both seats pass -> Dusk (hands are small, so the discard stage auto-completes and Dusk:intel opens).
  await world.getByRole('button', { name: 'Pass', exact: true }).click();
  await troupe.getByRole('button', { name: 'Pass', exact: true }).click();
  await troupe.locator('.gamebar').filter({ hasText: /dusk/i }).waitFor({ timeout: 20000 });
  await troupe.waitForTimeout(500);
  const duskIntelVisible = await troupe.getByLabel('Intel target').count() > 0;
  let duskSpend = null;
  if (duskIntelVisible) {
    const opts = await troupe.getByLabel('Intel target').locator('option').allTextContents();
    if (opts.length > 1) {
      await troupe.getByLabel('Intel target').selectOption({ index: 1 });
      await troupe.getByRole('button', { name: 'Spend Intel' }).click();
      await troupe.locator('.loglist').filter({ hasText: /Intel Spent/ }).waitFor({ timeout: 15000 });
      duskSpend = { options: opts, log: /Intel Spent/.test((await troupe.locator('.loglist').textContent()) ?? '') };
    } else duskSpend = { options: opts, log: false };
  }
  // Commit at the Intel Situation, then Challenge and spend the second Intel at step 1b.
  await troupe.getByLabel('Commit target').selectOption(sitId);
  await troupe.locator('.checks').first().locator('input[type="checkbox"]').first().check();
  await troupe.getByRole('button', { name: 'Commit Night' }).click();
  await troupe.locator('.gamebar').filter({ hasText: /night/i }).waitFor({ timeout: 20000 });
  await troupe.getByLabel('Challenge leader').selectOption({ index: 1 });
  await troupe.getByRole('button', { name: 'Challenge', exact: true }).click();
  await troupe.getByText(/Attempt step 1b/).waitFor({ timeout: 15000 });
  const step1bIntelVisible = await troupe.getByLabel('Intel target').count() > 0;
  let step1bSpend = null;
  if (step1bIntelVisible) {
    const opts = await troupe.getByLabel('Intel target').locator('option').allTextContents();
    if (opts.length > 1) await troupe.getByLabel('Intel target').selectOption({ index: 1 });
    await troupe.getByRole('button', { name: 'Spend Intel' }).click();
    await troupe.locator('.loglist').filter({ hasText: /Intel Spent/ }).last().waitFor({ timeout: 15000 });
    step1bSpend = { options: opts, alert: (await troupe.getByRole('alert').count()) ? await troupe.getByRole('alert').first().textContent() : null };
    await troupe.getByRole('button', { name: 'Finish Intel window' }).click();
    await troupe.waitForTimeout(600);
  } else {
    await troupe.getByRole('button', { name: 'Finish Intel window' }).click().catch(() => undefined);
    await troupe.waitForTimeout(600);
  }
  const worldIntervention = await world.getByRole('button', { name: 'Decline intervention' }).count() > 0;
  log('intel-windows', { dusk: { composerVisible: duskIntelVisible, spend: duskSpend }, step1b: { composerVisible: step1bIntelVisible, spend: step1bSpend, worldInterventionComposer: worldIntervention }, alerts: await troupe.getByRole('alert').count() });
}

/* ------------------------------------------------------------------------------- runner */
const browser = await chromium.launch();
const results: Record<string, any> = {};
try {
  await probeHotseat(browser);
  await probeGating(browser);
  await probeInflightResend(browser);
  await probeStaleState(browser);
  await probeDroppedOnAdvance(browser);
  await probeIntelWindows(browser);
  await probePhone(browser);
} catch (err) {
  console.error('[probe] FAILED', err);
  process.exitCode = 1;
} finally {
  await browser.close();
  console.log('[probe] SUMMARY ' + JSON.stringify(out, null, 1));
}
