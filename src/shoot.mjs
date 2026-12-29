// Renders every .shot in cards.html to assets/<id>.png at 2x, using headless Chromium.
import { spawn } from 'node:child_process'; import { mkdtempSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const src = path.dirname(fileURLToPath(import.meta.url)), out = path.join(src, '..', 'assets');
const br = spawn(process.env.CHROMIUM || 'chromium', ['--headless=new', '--no-sandbox', '--disable-gpu', '--remote-debugging-port=0', '--user-data-dir=' + mkdtempSync(path.join(tmpdir(), 'shoot-')), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const kill = setTimeout(() => { br.kill(); console.error('timed out'); process.exit(1); }, 55000);
const ws = await new Promise(r => { let b = ''; br.stderr.on('data', d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(new WebSocket(m[0])); }); });
await new Promise(r => ws.onopen = r);
let id = 0; const wait = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (wait.has(d.id)) { wait.get(d.id)(d); wait.delete(d.id); } };
let sessionId; const cmd = (method, params = {}) => new Promise((r, j) => { wait.set(++id, d => d.error ? j(new Error(method + ': ' + d.error.message)) : r(d.result)); ws.send(JSON.stringify({ id, method, params, sessionId })); });
const { targetId } = await cmd('Target.createTarget', { url: 'about:blank' });
sessionId = (await cmd('Target.attachToTarget', { targetId, flatten: true })).sessionId;
await cmd('Emulation.setDeviceMetricsOverride', { width: 900, height: 1200, deviceScaleFactor: 2, mobile: false });
await cmd('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
await cmd('Page.navigate', { url: 'file://' + path.join(src, 'cards.html') });
const js = async x => (await cmd('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true })).result.value;
await new Promise(r => setTimeout(r, 1200));
await js('Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode().catch(() => 0))]).then(() => 1)');
const list = await js(`[...document.querySelectorAll('.shot')].map(s => { const b = s.firstElementChild.getBoundingClientRect(); const o = [...s.querySelectorAll('.card,.cve,.tile,.hero,.trace,.kit,.stat,.work')].some(x => x.scrollHeight > x.clientHeight + 1 || x.scrollWidth > x.clientWidth + 1); return { id: s.id, x: b.x, y: b.y + scrollY, width: b.width, height: b.height, o }; })`);
const widths = {};
for (const { id: n, o, ...clip } of list) {
  if (o) console.log('OVERFLOW', n);
  const { data } = await cmd('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { ...clip, scale: 1 } });
  writeFileSync(path.join(out, n + '.png'), Buffer.from(data, 'base64')); widths[n.replace(/-(dark|light)$/, '')] = Math.round(clip.width);
}
writeFileSync(path.join(src, 'widths.json'), JSON.stringify(widths)); console.log(list.length, 'rendered'); clearTimeout(kill); ws.close(); br.kill(); process.exit(0);
