// Offline check of a built page:  node tests/check.cjs <page.html> [--sizes=1720x1440,1366x768]
// Loads the page with every outside request blocked, steps every tab and Present beat, opens every
// indicator, signal, Rhymes hover card and recession drawer, and prints every analyst note and fact line for review.
// Exits 1 on a page error, an outside request, "undefined"/"NaN" in the text, banned wording, or a
// text box that overflows. A tab taller than 1440 at 1720x1440 is reported as a warning.
// (Needs Playwright. On the Mac: NODE_PATH=<folder with node_modules/playwright> node tests/check.cjs …)
const path = require('path');
const { chromium } = require('playwright');
const file = process.argv[2];
if (!file) { console.error('usage: node tests/check.cjs <page.html> [--sizes=WxH,...]'); process.exit(2); }
const sizes = ((process.argv.find((a) => a.startsWith('--sizes=')) || '--sizes=1720x1440,1366x768').slice(8)).split(',').map((x) => x.split('x').map(Number));
const url = 'file://' + path.resolve(file);
const BANNED = /\b(will|should|needs?|must|Fidelity|PWM)\b/i;
(async () => {
  const browser = await chromium.launch();
  const problems = [], warnings = []; let report = null;
  for (const [w, h] of sizes) {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    page.on('pageerror', (e) => problems.push(`${w}x${h} page error: ${e.message}`));
    page.on('console', (m) => { if (m.type() === 'error') problems.push(`${w}x${h} console error: ${m.text()}`); });
    await page.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:') || u.startsWith('data:')) return r.continue(); problems.push(`${w}x${h} outside request: ${u}`); return r.abort(); });
    await page.goto(url); await page.waitForTimeout(800);
    const res = await page.evaluate(async () => {
      const E = window.__er, wait = (ms) => new Promise((r) => setTimeout(r, ms)), settle = () => Promise.race([Promise.all(document.getAnimations().map((a) => a.finished.catch(() => 0))), wait(2500)]).then(() => wait(60)), txt = (q) => [...document.querySelectorAll(q)].map((n) => n.innerText.replace(/\s+/g, ' ').trim()).join(' | ');
      const out = { heights: {}, overflow: [], texts: [], notes: { sheet: {}, signal: [], setup: '', dots: [], recs: [] } };
      const H = () => document.documentElement.scrollHeight;
      for (const d of ['rhythm', 'rhymes', 'ift', 'earn', 'lib']) {
        E.show(d); await wait(60); await settle(); out.heights[d] = H(); out.texts.push(document.querySelector('main, body').innerText);
        E.presSet(0); await wait(80);
        for (let k = 0; k < 14 && document.body.classList.contains('presenting'); k++) { await settle(); out.heights[`${d} beat ${k + 1}`] = H(); out.texts.push(document.body.innerText); E.presStep(1); await wait(80); }
        E.presEnd(); await wait(60);
      }
      E.show('rhythm'); await wait(100); out.notes.setup = txt('#moment');
      E.show('ift'); await wait(100);
      for (let k = 0; k < document.querySelectorAll('#iflist [data-sig]').length; k++) {
        E.setSig(k); await wait(60); const n = document.querySelector('#d-ift .step.now');
        out.notes.signal.push(txt(`#iflist [data-sig="${k}"] span`) + ' :: ' + n.innerText.replace(/\s+/g, ' '));
        if (n.scrollHeight > n.clientHeight + 2) out.overflow.push('signal ' + (k + 1) + ' "Where it stands today" box');
        out.texts.push(n.innerText);
      }
      for (const id of ['cpi', 'ppi', 'jobs', 'claims', 'curve', 'fed', 'y10', 'credit', 'oil', 'gdp']) {
        E.openSheet(id); await wait(80); out.notes.sheet[id] = txt('#qNow'); out.texts.push(document.querySelector('#sheet').innerText); E.closeSheet(); await wait(40);
      }
      out.notes.dots = E.dotCards().map((h) => { const d = document.createElement('div'); d.innerHTML = h.replace(/<\/(h4|span|p|dd|div)>/g, '$& '); return d.textContent.replace(/\s+/g, ' ').trim(); });
      out.texts.push(...out.notes.dots);
      E.show('earn'); await wait(100); E.openRec(0); await wait(80);
      for (let k = 0; k < document.querySelectorAll('#rsNav [data-rs]').length; k++) {
        E.openRec(k); await wait(80); const t = document.querySelector('#rsheet').innerText; out.texts.push(t);
        out.notes.recs.push(txt('#rsT') + ' :: ' + txt('#rsWhy') + ' ' + txt('#rsQ p'));
      }
      E.closeRec(); await wait(40);
      return out;
    });
    const all = res.texts.join('\n');
    for (const bad of ['undefined', 'NaN', '[object Object]']) if (all.includes(bad)) problems.push(`${w}x${h} the text contains "${bad}"`);
    const notesTxt = [res.notes.setup, ...res.notes.signal, ...Object.values(res.notes.sheet), ...res.notes.dots, ...res.notes.recs].join('\n');
    notesTxt.split(/(?<=[.!?])\s+/).forEach((sn) => { const m = sn.match(BANNED); if (m) problems.push(`banned wording "${m[0]}": ${sn.slice(0, 140)}`); });
    res.overflow.forEach((o) => problems.push(`${w}x${h} overflow: ${o}`));
    if (w === 1720 && h === 1440) Object.entries(res.heights).forEach(([k, v]) => { if (v > 1442) warnings.push(`1720x1440: "${k}" is ${v}px tall (scrolls past one screen)`); });
    report = report || res.notes;
    await page.close();
  }
  await browser.close();
  console.log('== Today’s setup\n' + report.setup + '\n\n== If this, then that: where it stands today');
  report.signal.forEach((x) => console.log('- ' + x));
  console.log('\n== Indicators: where it stands now');
  Object.entries(report.sheet).forEach(([k, v]) => console.log(`- ${k}: ${v}`));
  console.log('\n== Rhymes: hover cards');
  report.dots.forEach((x) => console.log('- ' + x));
  console.log('\n== Earnings: recession drawers');
  report.recs.forEach((x) => console.log('- ' + x));
  console.log('\n== Warnings\n' + (warnings.length ? warnings.join('\n') : 'none'));
  console.log('\n== Problems\n' + (problems.length ? [...new Set(problems)].join('\n') : 'none'));
  process.exit(problems.length ? 1 : 0);
})();
