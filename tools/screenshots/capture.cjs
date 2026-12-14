// Drives the web UI against the fake device and writes docs/images/*.png.
// Normally started by run.sh, which brings up the fake device, the proxy and
// the dev server first; see docs/how-to/update-screenshots.md.
//
//   node capture.cjs phone <out.png>   render phone.html (the mirrored screen)
//   node capture.cjs                   capture every docs screenshot
//
// Env: UI_URL (default http://localhost:5173), SCHEME (light|dark, default light).
const path = require('path');
const { chromium } = require('playwright');

const OUT = path.resolve(__dirname, '../../docs/images');
const UI_URL = process.env.UI_URL || 'http://localhost:5173/';
const W = 1440, H = 900;

// The fake device listens on 127.0.0.1; show a LAN-looking address instead.
const fix = async (p) => p.evaluate(() => {
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) if (n.nodeValue.includes('127.0.0.1')) n.nodeValue = n.nodeValue.replaceAll('127.0.0.1', '192.168.1.42');
  for (const i of document.querySelectorAll('input')) if (i.value.includes('127.0.0.1')) i.value = i.value.replaceAll('127.0.0.1', '192.168.1.42');
  document.activeElement?.blur?.();
});

// Full-width clip spanning the given elements.
async function clipOf(p, sels, pad = 16) {
  const boxes = [];
  for (const s of sels) { const b = await p.locator(s).first().boundingBox(); if (b) boxes.push(b); }
  const y = Math.min(...boxes.map(b => b.y)), bottom = Math.max(...boxes.map(b => b.y + b.height));
  return { x: 0, y, width: W, height: bottom - y + pad };
}

// Park the mouse so no hover state shows, then shoot.
const shot = async (p, name, opts = {}) => {
  await p.mouse.move(W - 2, 2); await p.waitForTimeout(150); await fix(p);
  await p.screenshot({ path: path.join(OUT, name + '.png'), ...opts });
  console.log('shot', name);
};
const workspace = async (p, name) => shot(p, name, { fullPage: true, clip: await clipOf(p, ['.device-switcher', 'main.workspace:not([hidden])']) });

async function phone(out) {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 1200 } });
  await p.goto('file://' + path.join(__dirname, 'phone.html'));
  await p.screenshot({ path: out });
  await b.close();
}

async function capture() {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2, colorScheme: process.env.SCHEME || 'light' });
  const p = await ctx.newPage();
  p.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
  p.on('dialog', d => d.accept('Pixel 8')); // favorite name prompt
  await p.goto(UI_URL);
  await p.waitForTimeout(500);
  await shot(p, 'landing');

  await p.getByLabel('Auth token').fill('secret');
  await p.getByLabel('Device IP').fill('127.0.0.1');
  await p.getByRole('button', { name: 'Connect', exact: true }).click();
  await p.getByText('RESOLUTION', { exact: false }).waitFor();
  await p.getByRole('button', { name: /Save/ }).click();
  await p.waitForTimeout(800);
  await shot(p, 'connection-sections', { clip: await clipOf(p, ['.app-header'], 0) });
  await workspace(p, 'device-info');

  await p.getByRole('button', { name: 'Shell', exact: true }).click();
  await p.waitForTimeout(800);
  await p.locator('.xterm').click();
  // Type slowly: xterm drops keys typed in one burst.
  for (const c of ['getprop ro.product.model', 'whoami', 'uname -a', 'ls /sdcard', 'df -h /data']) {
    for (const ch of c) { await p.keyboard.type(ch); await p.waitForTimeout(25); }
    await p.waitForTimeout(150); await p.keyboard.press('Enter'); await p.waitForTimeout(500);
  }
  await workspace(p, 'shell');

  await p.getByRole('button', { name: 'Files', exact: true }).click();
  await p.waitForTimeout(800);
  await p.getByRole('button', { name: /Download/ }).first().click();
  await p.waitForTimeout(800);
  await workspace(p, 'files');

  await p.getByRole('button', { name: 'Apps', exact: true }).click();
  await p.waitForTimeout(800);
  await p.getByRole('button', { name: /com\.example\.notes/ }).click();
  await p.waitForTimeout(800);
  await workspace(p, 'apps');

  await p.getByRole('button', { name: 'Logcat', exact: true }).click();
  await p.waitForTimeout(2500);
  await workspace(p, 'logcat');

  await p.getByRole('button', { name: 'Screen', exact: true }).click();
  await p.waitForTimeout(500);
  await p.getByRole('button', { name: 'Start', exact: true }).click();
  await p.waitForTimeout(3000);
  await workspace(p, 'screen-mirror');

  await p.setViewportSize({ width: W, height: 1100 });
  await p.waitForTimeout(500);
  await shot(p, 'overview');
  await b.close();
}

(process.argv[2] === 'phone' ? phone(process.argv[3]) : capture()).catch((e) => { console.error(e); process.exit(1); });
