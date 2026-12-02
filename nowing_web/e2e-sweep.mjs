// E2E route sweep: visit routes headless, collect console errors / failed requests / raw i18n keys.
// Usage: node e2e-sweep.mjs --locale=vi --routes="a,b,c" --out=/tmp/out.json --base=http://localhost:3200
import { chromium } from '@playwright/test';
import { writeFileSync } from 'node:fs';

const arg = (k, d) => { const a = process.argv.find(x => x.startsWith(`--${k}=`)); return a ? a.split('=').slice(1).join('=') : d; };
const BASE = arg('base', 'http://localhost:3200');
const LOCALE = arg('locale', 'vi');
const OUT = arg('out', null);
const ROUTES = arg('routes', '').split(',').map(s => s.trim()).filter(Boolean);
const TIMEOUT = 25000;

const I18N_KEY_RE = /\b[a-z][a-z0-9_]{1,40}\.[a-z][a-z0-9_.]{2,80}\b/g;
const IGNORE_ERR = [
  /net::ERR_ABORTED/, /favicon/, /_next\/static.*404/,
  /TransformFailed/, // zero-cache transient
  /dsh\/missions.*401/, // known transient auth race
  /Failed to load resource.*401/,
];
const ignore = t => IGNORE_ERR.some(r => r.test(t));

const browser = await chromium.launch({ executablePath: '/Users/luisphan/Library/Caches/ms-playwright/chromium-1217/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing' });
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
const page = await ctx.newPage();

// login
await page.goto(`${BASE}/login`, { waitUntil: 'domcontentloaded' });
await page.getByRole('textbox', { name: /email/i }).fill('e2e-user@nowing.net');
await page.getByRole('textbox', { name: /mật khẩu|password/i }).fill('E2eTestPassword123!');
await page.getByRole('button', { name: /đăng nhập|log in|sign in/i }).click();
await page.waitForURL(/\/dashboard\//, { timeout: 20000 });
// set locale via localStorage then reload once
await page.evaluate(l => localStorage.setItem('nowing-locale', l), LOCALE);

const results = [];
for (const route of ROUTES) {
  const r = { route, locale: LOCALE, consoleErrors: [], pageErrors: [], failedReqs: [], rawKeys: [], url: null, status: null };
  const onConsole = m => { if (m.type() === 'error' && !ignore(m.text())) r.consoleErrors.push(m.text().slice(0, 500)); };
  const onErr = e => r.pageErrors.push(String(e).slice(0, 500));
  const onResp = resp => { const s = resp.status(); if (s >= 400 && !ignore(`${resp.url()} ${s}`)) r.failedReqs.push(`${s} ${resp.url()}`); };
  page.on('console', onConsole); page.on('pageerror', onErr); page.on('response', onResp);
  try {
    const resp = await page.goto(`${BASE}${route}`, { waitUntil: 'domcontentloaded', timeout: TIMEOUT });
    r.status = resp?.status(); r.url = page.url();
    try { await page.waitForLoadState('networkidle', { timeout: 8000 }); } catch {}
    await page.waitForTimeout(1200);
    r.url = page.url();
    const body = await page.evaluate(() => document.body?.innerText || '');
    r.rawKeys = [...new Set(body.match(I18N_KEY_RE) || [])]
      .filter(k => /^[a-z_]+\.[a-z_]+/i.test(k) && !k.includes('/') && !k.includes('@') && !k.match(/\.(com|net|org|json|tsx|ts|js|py|md|css|html|png|svg|jpg)$/i) && !k.match(/\d{1,3}\.\d{1,3}\.\d{1,3}/))
      .slice(0, 40);
    r.title = await page.title();
  } catch (e) { r.navError = String(e).slice(0, 300); }
  page.off('console', onConsole); page.off('pageerror', onErr); page.off('response', onResp);
  results.push(r);
}
await browser.close();
const out = JSON.stringify(results, null, 2);
if (OUT) writeFileSync(OUT, out); else console.log(out);
