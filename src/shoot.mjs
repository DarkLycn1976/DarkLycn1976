// Renders every .shot in cards.html to assets/<id>.png at 2x, using headless Chromium.
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const src = path.dirname(fileURLToPath(import.meta.url)), out = path.join(src, '..', 'assets');
const br = spawn(process.env.CHROMIUM || 'chromium', ['--headless=new', '--no-sandbox', '--disable-gpu', '--remote-debugging-port=0', '--user-data-dir=' + mkdtempSync(path.join(tmpdir(), 'shoot-')), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const kill = setTimeout(() => { br.kill(); console.error('timed out'); process.exit(1); }, 150000);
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
const list = await js(`[...document.querySelectorAll('.shot')].map(s => { const b = s.firstElementChild.getBoundingClientRect(); const o = [...s.querySelectorAll('.card,.cve,.tile,.hero,.trace,.kit,.stat,.work,.certs')].some(x => x.scrollHeight > x.clientHeight + 1 || x.scrollWidth > x.clientWidth + 1); return { id: s.id, x: b.x, y: b.y + scrollY, width: b.width, height: b.height, o }; })`);
const ANIMATED = /^(hero|trace|stat|work|certs|comm|repo)-/, layers = path.join(src, '.layers'), layout = {};
mkdirSync(layers, { recursive: true });
// positions of the moving parts, relative to their card
const parts = await js(`(() => { const out = {}; for (const s of document.querySelectorAll('.shot')) { const o = s.firstElementChild.getBoundingClientRect();
  const box = b => ({ x: b.x - o.x, y: b.y - o.y, w: b.width, h: b.height }), all = q => [...s.querySelectorAll(q)].map(n => box(n.getBoundingClientRect()));
  const text = q => [...s.querySelectorAll(q)].map(n => { const r = document.createRange(); r.selectNodeContents(n); return box(r.getBoundingClientRect()); });
  out[s.id] = { w: o.width, h: o.height, h1: text('h1'), roles: all('.roles svg'), plates: all('.trace .plate,.work .plate'), plate_icons: all('.trace .plate svg'), get: text('.trace li:first-child b'), chip: all('.trace .chip'), panel: all('.panel'), bar: all('.bar'), segs: all('.bar span'), cols: all('.cols span') }; } return out; })()`);
const widths = {};
for (const { id: n, o, ...clip } of list) {
  if (o) console.log('OVERFLOW', n);
  const still = ANIMATED.test(n), kind = still ? { format: 'webp', quality: +(process.env.Q || 90) } : { format: 'png' }; // WebP keeps the SVG files small
  const { data } = await cmd('Page.captureScreenshot', { ...kind, captureBeyondViewport: true, clip: { ...clip, scale: 1 } });
  writeFileSync(path.join(still ? layers : out, `${n}.${kind.format}`), Buffer.from(data, 'base64')); if (still) layout[n] = parts[n]; widths[n.replace(/-(dark|light)$/, '')] = Math.round(clip.width);
}
writeFileSync(path.join(layers, 'layout.json'), JSON.stringify(layout)); writeFileSync(path.join(src, 'widths.json'), JSON.stringify(widths)); console.log(list.length, 'rendered'); clearTimeout(kill); ws.close(); br.kill(); process.exit(0);
