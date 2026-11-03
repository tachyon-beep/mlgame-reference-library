import { defineConfig, devices } from '@playwright/test';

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
    env: { ...process.env, PORT: '3100' },
    reuseExistingServer: false,
    timeout: 120_000,
  },
});
