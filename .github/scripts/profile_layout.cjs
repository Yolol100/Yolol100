/** Read-only real public GitHub profile check via Chrome DevTools Protocol.
 * Requires Node >=24 (native WebSocket) and a local Chrome/Chromium binary.
 * No screenshots, credentials, browser extensions or submitted forms.
 */
'use strict';

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawn } = require('node:child_process');

const cfg = JSON.parse(fs.readFileSync('.github/profile-health.json', 'utf8'));
const governance = JSON.parse(fs.readFileSync('pinned-config.json', 'utf8'));
const expectedPins = governance.profile?.desired_pins;
if (governance.owner !== cfg.owner || !Array.isArray(expectedPins) || expectedPins.length !== 6 || new Set(expectedPins).size !== 6) {
  throw new Error('BLOCKED: canonical pin governance unavailable or invalid');
}
if (typeof WebSocket !== 'function') throw new Error('BLOCKED: Node 24 native WebSocket is required');
const chrome = process.env.CHROME_BIN || '/usr/bin/google-chrome';
if (!fs.existsSync(chrome)) throw new Error('NOT_RUN: Chrome missing');
const profileDir = fs.mkdtempSync(path.join(os.tmpdir(), 'github-profile-qa-'));
const port = 9339 + Math.floor(Math.random() * 400);
const browserFlags = (typeof process.getuid === 'function' && process.getuid() === 0) ? ['--no-sandbox'] : [];
const proc = spawn(chrome, [
  ...browserFlags, '--headless=new', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-gpu',
  '--disable-dev-shm-usage', '--remote-allow-origins=*', `--remote-debugging-port=${port}`,
  `--user-data-dir=${profileDir}`, 'about:blank'
], { stdio: 'ignore' });

const pause = ms => new Promise(resolve => setTimeout(resolve, ms));

async function main() {
  let tabs;
  for (let i = 0; i < 35; i++) {
    try {
      const response = await fetch(`http://127.0.0.1:${port}/json`, { signal: AbortSignal.timeout(1200) });
      tabs = await response.json();
      if (tabs.some(t => t.type === 'page')) break;
    } catch { /* startup race */ }
    await pause(400);
  }
  const tab = tabs?.find(t => t.type === 'page');
  if (!tab) throw new Error('NOT_RUN: Chrome DevTools Protocol did not start');
  const socket = new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true });
    socket.addEventListener('error', reject, { once: true });
  });
  let next = 0;
  const pending = new Map();
  socket.addEventListener('message', ev => {
    const message = JSON.parse(ev.data);
    if (pending.has(message.id)) {
      pending.get(message.id)(message);
      pending.delete(message.id);
    }
  });
  function send(method, params = {}) {
    const id = ++next;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => { pending.delete(id); reject(Error('CDP timeout: ' + method)); }, 14000);
      pending.set(id, message => {
        clearTimeout(timer);
        message.error ? reject(Error(JSON.stringify(message.error))) : resolve(message.result);
      });
      socket.send(JSON.stringify({ id, method, params }));
    });
  }
  const checks = [];
  try {
    await send('Page.enable');
    await send('Runtime.enable');
    for (const { label, width, height, mobile } of [
      { label: 'mobile390', width: 390, height: 844, mobile: true },
      { label: 'desktop1440', width: 1440, height: 900, mobile: false },
    ]) {
      await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile, screenWidth: width, screenHeight: height });
      await send('Page.navigate', { url: `https://github.com/${cfg.owner}` });
      // Wait for the public profile README; a 200 GitHub error/interstitial is NOT a pass.
      let observation;
      for (let attempt = 0; attempt < 10; attempt++) {
        await pause(800);
        const expression = `(() => {
          const md = document.querySelector('.markdown-body');
          const body = document.body?.innerText || '';
          const pinned = Array.from(document.querySelectorAll('.pinned-item-list-item'));
          const pins = pinned.map(li => Array.from(li.querySelectorAll('a[href]'))
            .map(a => a.getAttribute('href'))
            .find(href => /^\\/Yolol100\\/[^/?#]+\\/?$/.test(href || ''))?.split('/')[2] || null);
          return {
            url: location.href, title: document.title,
            innerWidth, documentWidth: document.documentElement.scrollWidth,
            headline: md?.querySelector('h1')?.innerText || null,
            bioVisible: body.includes(${JSON.stringify(cfg.expected_bio)}),
            pins, hasChallenge: /One moment, please|really bad day|Verify you are human/i.test(body),
          };
        })()`;
        const evalResult = await send('Runtime.evaluate', { expression, returnByValue: true });
        observation = evalResult.result?.value;
        if (observation?.headline || observation?.hasChallenge) break;
      }
      const actualPins = observation?.pins || [];
      // Keep every existing acceptance predicate; publish the failing
      // dimensions so a pin mismatch never looks like a responsive defect.
      const conditions = {
        observed: Boolean(observation),
        noChallenge: Boolean(observation && !observation.hasChallenge),
        exactUrl: observation?.url === `https://github.com/${cfg.owner}`,
        viewportWidth: observation?.innerWidth === width,
        noOverflow: observation?.documentWidth <= width,
        exactHeadline: Boolean(observation && observation.headline === `Andrew Baeten`),
        bioVisible: Boolean(observation?.bioVisible),
        sixValidPins: actualPins.length === 6 && actualPins.every(Boolean),
        expectedPinsPresent: expectedPins.every(name => actualPins.includes(name)),
      };
      const good = Object.values(conditions).every(Boolean);
      const pinDiff = {
        expected: expectedPins,
        actual: actualPins,
        missing: expectedPins.filter(name => !actualPins.includes(name)),
        unexpected: actualPins.filter(name => !expectedPins.includes(name)),
      };
      const failedConditions = Object.keys(conditions).filter(key => !conditions[key]);
      checks.push({ viewport: label, status: good ? 'PASS' : 'FAIL', observation, failedConditions, pinDiff });
      console.log(`${label}: ${good ? 'PASS' : 'FAIL'} width=${observation?.innerWidth} scroll=${observation?.documentWidth} pins=${actualPins.length} bio=${observation?.bioVisible}`);
      console.log(JSON.stringify({ viewport: label, failedConditions, pinDiff }));
    }
  } finally {
    socket.close();
  }
  const report = { schema_version: 1, overall: checks.every(c => c.status === 'PASS') ? 'PASS' : 'FAIL', checks,
    not_verified: ['physical smartphone', 'signed-in recruiter experience', 'manual navigation and conversions'] };
  fs.writeFileSync('profile-layout-report.json', JSON.stringify(report, null, 2) + '\n');
  if (report.overall !== 'PASS') process.exitCode = 1;
}

main().catch(err => {
  console.error('PROFILE_LAYOUT: FAIL / NOT_RUN: ' + err.message);
  process.exitCode = 1;
}).finally(() => {
  try { proc.kill(); } catch { /* cleanup best effort */ }
  try { fs.rmSync(profileDir, { recursive: true, force: true }); } catch { /* cleanup best effort */ }
});
