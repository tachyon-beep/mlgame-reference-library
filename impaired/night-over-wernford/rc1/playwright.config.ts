import { existsSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { defineConfig, devices } from '@playwright/test';

// Each run gets a throwaway table store so e2e never writes into apps/server/data.
const dataDir = process.env.E2E_DATA_DIR ?? mkdtempSync(join(tmpdir(), 'now-e2e-'));
process.env.E2E_DATA_DIR = dataDir; // workers re-load this config; reuse the same dir
// E2E_PORT lets parallel checkouts run e2e side by side (default 3100).
const port = process.env.E2E_PORT ?? '3100';
// E2E_PREBUILT=1 (CI) reuses an apps/web/dist built by an earlier step instead of rebuilding per invocation.
const prebuilt = process.env.E2E_PREBUILT === '1';
if (prebuilt && !existsSync(join(process.cwd(), 'apps/web/dist/index.html'))) {
  throw new Error('E2E_PREBUILT=1 but apps/web/dist/index.html is missing: run `npm run build:web` first (or unset E2E_PREBUILT)');
}

export default defineConfig({
  testDir: './e2e',
  timeout: 45_000,
  expect: { timeout: 10_000 },
  fullyParallel: false,
  workers: 1,
  // One retry collects a trace for diagnosis, but a test that only passes on retry FAILS the run in CI (N6).
  retries: 1,
  failOnFlakyTests: !!process.env.CI,
  reporter: process.env.CI ? [['list'], ['html', { open: 'never', outputFolder: 'playwright-report' }]] : [['list']],
  use: {
    baseURL: `http://127.0.0.1:${port}`,
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'desktop', testIgnore: /phone\.spec\.ts/, use: { ...devices['Desktop Chrome'] } },
    { name: 'tablet', testIgnore: /phone\.spec\.ts/, use: { ...devices['iPad (gen 7)'], browserName: 'chromium' } },
    { name: 'phone', testMatch: /phone\.spec\.ts/, use: { ...devices['iPhone 13'], browserName: 'chromium' } },
  ],
  webServer: {
    command: prebuilt ? 'npm run dev:server' : 'npm run build:web && npm run dev:server',
    cwd: '.',
    url: `http://127.0.0.1:${port}/health`,
    env: { ...process.env, PORT: port, DATA_DIR: dataDir, RATE_LIMIT: 'off', ALLOW_TEST_SEED: '1' } as Record<string, string>,
    reuseExistingServer: false,
    timeout: 120_000,
  },
});
