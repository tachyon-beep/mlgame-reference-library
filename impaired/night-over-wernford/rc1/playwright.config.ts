import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { defineConfig, devices } from '@playwright/test';

// Each run gets a throwaway table store so e2e never writes into apps/server/data.
const dataDir = process.env.E2E_DATA_DIR ?? mkdtempSync(join(tmpdir(), 'now-e2e-'));
process.env.E2E_DATA_DIR = dataDir; // workers re-load this config; reuse the same dir

export default defineConfig({
  testDir: './e2e',
  timeout: 45_000,
  expect: { timeout: 10_000 },
  fullyParallel: false,
  workers: 1,
  retries: 1,
  reporter: [['list']],
  use: {
    baseURL: 'http://127.0.0.1:3100',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'desktop', testIgnore: /phone\.spec\.ts/, use: { ...devices['Desktop Chrome'] } },
    { name: 'tablet', testIgnore: /phone\.spec\.ts/, use: { ...devices['iPad (gen 7)'], browserName: 'chromium' } },
    { name: 'phone', testMatch: /phone\.spec\.ts/, use: { ...devices['iPhone 13'], browserName: 'chromium' } },
  ],
  webServer: {
    command: 'npm run build:web && npm run dev:server',
    cwd: '.',
    url: 'http://127.0.0.1:3100/health',
    env: { ...process.env, PORT: '3100', DATA_DIR: dataDir, RATE_LIMIT: 'off', ALLOW_TEST_SEED: '1' } as Record<string, string>,
    reuseExistingServer: false,
    timeout: 120_000,
  },
});
