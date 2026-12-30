// Lays out every .shot in cards.html with headless Chromium and writes it down as plain SVG shapes and text lines
// in src/.layers/<id>.json. build.py turns those into the finished pictures, so all text stays sharp at any size.
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const src = path.dirname(fileURLToPath(import.meta.url)), out = path.join(src, '.layers');
const br = spawn(process.env.CHROMIUM || 'chromium', ['--headless=new', '--no-sandbox', '--disable-gpu', '--font-render-hinting=none', '--remote-debugging-port=0', '--user-data-dir=' + mkdtempSync(path.join(tmpdir(), 'shoot-')), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const kill = setTimeout(() => { br.kill(); console.error('timed out'); process.exit(1); }, 90000);
const ws = await new Promise(r => { let b = ''; br.stderr.on('data', d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(new WebSocket(m[0])); }); });
await new Promise(r => ws.onopen = r);
let id = 0; const wait = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (wait.has(d.id)) { wait.get(d.id)(d); wait.delete(d.id); } };
let sessionId; const cmd = (method, params = {}) => new Promise((r, j) => { wait.set(++id, d => d.error ? j(new Error(method + ': ' + d.error.message)) : r(d.result)); ws.send(JSON.stringify({ id, method, params, sessionId })); });
const { targetId } = await cmd('Target.createTarget', { url: 'about:blank' });
sessionId = (await cmd('Target.attachToTarget', { targetId, flatten: true })).sessionId;
await cmd('Emulation.setDeviceMetricsOverride', { width: 900, height: 1200, deviceScaleFactor: 1, mobile: false });
await cmd('Page.enable'); const loaded = new Promise(r => { const f = ws.onmessage; ws.onmessage = m => { f(m); if (m.data.includes('"Page.loadEventFired"')) r(); }; });
await cmd('Page.navigate', { url: 'file://' + path.join(src, 'cards.html') }); await loaded;

function draw() {
  const n = x => String(+x.toFixed(2)), esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const paint = (c, key) => { const [r, g, b, a = 1] = c.match(/[\d.]+/g).map(Number); return a ? ` ${key}="#${[r, g, b].map(v => Math.round(v).toString(16).padStart(2, '0')).join('')}"` + (a < 1 ? ` ${key}-opacity="${a}"` : '') : ''; };
  const ctx = document.createElement('canvas').getContext('2d'), results = {};
  // Text that must stay on one line, or on a few, is cut with an ellipsis
  for (const el of document.querySelectorAll('.cut')) { const max = +el.dataset.lines || 1; let t = el.textContent;
    const over = () => el.scrollWidth > el.clientWidth + 1 || el.getBoundingClientRect().height > max * parseFloat(getComputedStyle(el).lineHeight) + 1;
    while (over() && t.length > 4) { t = t.slice(0, -1).replace(/[\s,.:;(-]+$/, ''); el.textContent = t + '…'; } }
  for (const shot of document.querySelectorAll('.shot')) {
    const root = shot.firstElementChild, o = root.getBoundingClientRect(), parts = [], chars = {}, warn = []; let clips = 0;
    const text = (node, cs) => {
      const s = node.data, lines = [], range = document.createRange(), fam = cs.fontFamily.split(',')[0].replace(/["']/g, '');
      for (let i = 0; i < s.length; i++) { range.setStart(node, i); range.setEnd(node, i + 1); const b = range.getClientRects()[0]; if (!b || !b.width) continue;
        const l = lines.at(-1); if (l && Math.abs(l.top - b.top) < 2) { l.s += s[i]; l.right = b.right; } else if (s[i].trim()) lines.push({ s: s[i], x: b.left, top: b.top, h: b.height, right: b.right }); }
      ctx.font = `${cs.fontSize} ${cs.fontFamily}`; const m = ctx.measureText('x'), up = m.fontBoundingBoxAscent / (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent);
      for (const l of lines) { let v = l.s.trimEnd().replace(/\s/g, ' '); if (cs.textTransform === 'uppercase') v = v.toUpperCase();
        if ((l.right > o.right + 1 || l.x < o.left - 1) && !node.parentElement.closest('[data-loop]')) warn.push('text outside: ' + v);
        chars[fam] = [...new Set((chars[fam] || '') + v)].join('');
        parts.push(`<text class="${fam}" x="${n(l.x - o.x)}" y="${n(l.top - o.y + l.h * up)}" font-size="${parseFloat(cs.fontSize)}"${cs.letterSpacing === 'normal' ? '' : ` letter-spacing="${n(parseFloat(cs.letterSpacing))}"`}${node.parentElement.closest('[data-tint]') ? '' : paint(cs.color, 'fill')}>${esc(v)}</text>`); }
    };
    const walk = el => {
      const cs = getComputedStyle(el), b = el.getBoundingClientRect(), x = b.x - o.x, y = b.y - o.y, d = el.dataset; let close = '';
      if (cs.display === 'none') return;
      if (d.loop) { parts.push(`<g class="${d.g}" style="--far:-${n(b.width)}px"><g id="${d.g}">`); close = `</g><use href="#${d.g}" x="${n(b.width)}"/></g>`; }
      else if (d.g) { parts.push(`<g class="${d.g}"${d.tint ? paint(cs.color, 'color') : ''}>`); close = '</g>' + close; }
      if (el.scrollWidth > el.clientWidth + 1 && el.clientWidth && el.matches('.fit')) warn.push('too wide: ' + el.textContent.slice(0, 40));
      const rad = cs.borderTopLeftRadius, rx = Math.min(rad.endsWith('%') ? parseFloat(rad) / 100 * b.width : parseFloat(rad), b.width / 2, b.height / 2), at = (i, r) => `x="${n(x + i)}" y="${n(y + i)}" width="${n(b.width - 2 * i)}" height="${n(b.height - 2 * i)}"${r > 0 ? ` rx="${n(r)}"` : ''}`;
      if (el.tagName === 'IMG') { parts.push(`<image ${at(0, 0)} href="@@${d.ref}@@"/>`); }
      else if (el.tagName === 'svg') {
        const a = [...el.attributes].filter(t => !/^(class|style|width|height|xmlns|data-.*)$/.test(t.name)).map(t => ` ${t.name}="${t.value}"`).join('');
        parts.push(`<svg x="${n(x)}" y="${n(y)}" width="${n(b.width)}" height="${n(b.height)}" overflow="visible"${a}${el.closest('[data-tint]') ? '' : paint(cs.color, 'color')}>${el.innerHTML.replace(/>\s+</g, '><').trim()}</svg>`);
      } else {
        if (d.clip) { const k = `c${clips++}`; parts.push(`<clipPath id="${k}"><rect ${at(0, rx)}/></clipPath><g clip-path="url(#${k})">`); close = '</g>' + close; }
        const w = ['Top', 'Right', 'Bottom', 'Left'].map(s => parseFloat(cs[`border${s}Width`])), fill = paint(cs.backgroundColor, 'fill'), all = w.every(v => v);
        if (fill) parts.push(`<rect ${at(0, rx)}${fill}/>`);
        const edge = all && paint(cs.borderTopColor, 'stroke') && `<rect ${at(w[0] / 2, rx - w[0] / 2)} fill="none"${paint(cs.borderTopColor, 'stroke')}${w[0] === 1 ? '' : ` stroke-width="${w[0]}"`}/>`;
        if (!all) w.forEach((v, i) => { const c = paint(cs[`border${['Top', 'Right', 'Bottom', 'Left'][i]}Color`], 'fill'); if (v && c) parts.push(`<rect x="${n(i === 1 ? x + b.width - v : x)}" y="${n(i === 2 ? y + b.height - v : y)}" width="${n(i % 2 ? v : b.width)}" height="${n(i % 2 ? b.height : v)}"${c}/>`); });
        for (const c of el.childNodes) c.nodeType === 3 ? c.data.trim() && text(c, cs) : c.nodeType === 1 && walk(c);
        if (edge) parts.push(edge);
      }
      if (close) parts.push(close);
    };
    walk(root); results[shot.id] = { w: +n(o.width), h: +n(o.height), body: parts.join(''), chars, warn };
  }
  return results;
}
const { result, exceptionDetails } = await cmd('Runtime.evaluate', { expression: `document.fonts.ready.then(() => Promise.all([...document.fonts].map(f => f.load()))).then(() => (${draw})())`, awaitPromise: true, returnByValue: true });
if (exceptionDetails) { console.error(exceptionDetails.exception?.description || exceptionDetails.text); br.kill(); process.exit(1); }
rmSync(out, { recursive: true, force: true }); mkdirSync(out);
for (const [k, v] of Object.entries(result.value)) { for (const w of v.warn) console.log('CHECK', k, w); writeFileSync(path.join(out, k + '.json'), JSON.stringify(v)); }
console.log(Object.keys(result.value).length, 'laid out'); clearTimeout(kill); ws.close(); br.kill(); process.exit(0);
