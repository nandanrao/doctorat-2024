// In-browser checks on dist/defense.html (headless Chrome via the pinned puppeteer-core).
//   node checks/render.cjs dist/defense.html  ->  JSON list of problems on stdout
// overflow : any element's box outside its 1280x720 slide
// pageno   : content in the page-number corner (bottom 48 px, right 120 px) on a numbered slide
// size     : rendered text smaller than the floor, scale included (SVG CTM, MathJax auto-scaling)
const path = require('path');
const puppeteer = require(path.join(__dirname, '..', 'node_modules', 'puppeteer-core'));
const FLOOR = Number(process.env.FLOOR || 12);

(async () => {
  const browser = await puppeteer.launch({executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome-stable'});
  const page = await browser.newPage();
  await page.setViewport({width: 1280, height: 720});
  await page.goto('file://' + path.resolve(process.argv[2]), {waitUntil: 'load'});
  await page.evaluate(() => document.fonts.ready);
  const problems = await page.evaluate((FLOOR) => {
    const out = [];
    const sections = [...document.querySelectorAll('section[data-marpit-pagination], section')]
      .filter((s, i, a) => a.indexOf(s) === i && s.closest('svg[data-marpit-svg]'));
    sections.forEach((sec, i) => {
      const n = i + 1;
      const sr = sec.getBoundingClientRect();
      const k = sr.width / 1280;                      // the viewer scales the whole slide
      const rel = r => ({l: (r.left - sr.left) / k, t: (r.top - sr.top) / k, r: (r.right - sr.left) / k, b: (r.bottom - sr.top) / k});
      const numbered = getComputedStyle(sec, '::after').display !== 'none' && sec.dataset.marpitPagination;
      const seen = new Set();
      for (const el of sec.querySelectorAll('*')) {
        if (el.closest('mjx-assistive-mml')) continue;
        const r0 = el.getBoundingClientRect();
        if (!r0.width && !r0.height) continue;
        const tag = el.tagName.toLowerCase();
        const fig = el.closest('div.fig svg');
        // inside a figure, shapes are clipped by the figure's viewport: only text leaving it is a problem
        if (fig && el !== fig && tag !== 'text') continue;
        const r = rel(r0);
        if (fig && el !== fig) {
          const f = rel(fig.getBoundingClientRect());
          if (r.l < f.l - 1 || r.r > f.r + 1 || r.t < f.t - 1 || r.b > f.b + 1)
            out.push({slide: n, kind: 'overflow', what: 'text outside its figure: ' + (el.textContent || '').trim().slice(0, 40)});
        }
        const desc = (el.textContent || '').trim().slice(0, 40) || tag;
        if (r.l < -1 || r.t < -1 || r.r > 1281 || r.b > 721) {
          const key = 'o' + desc;
          if (!seen.has(key)) { seen.add(key); out.push({slide: n, kind: 'overflow', what: desc, box: r}); }
        }
        // page-number corner: 120 x 48 at the bottom right
        const leaf = !el.children.length || tag === 'text' || tag === 'tspan';
        // the text's own boxes, not the element's (padding and empty width do not count)
        const textBox = () => {
          if (el.closest('div.fig svg')) return [r];
          // content box (Range rects are unreliable inside Marp's foreignObject)
          const cs = getComputedStyle(el), pr = parseFloat(cs.paddingRight) || 0, pb = parseFloat(cs.paddingBottom) || 0;
          return [{l: r.l, t: r.t, r: r.r - pr, b: r.b - pb}];
        };
        if (numbered && leaf && (el.textContent || '').trim() && r.r > 1280 - 120 && r.b > 720 - 48 && r.t < 720
            && textBox().some(b => b.r > 1280 - 120 && b.b > 720 - 48)) {
          const key = 'p' + desc;
          if (!seen.has(key)) { seen.add(key); out.push({slide: n, kind: 'pageno', what: desc}); }
        }
        // rendered size of every text-bearing leaf
        if (tag === 'text' || tag === 'tspan') {
          const ctm = el.getScreenCTM();                 // every transform down to the screen
          const px = parseFloat(getComputedStyle(el).fontSize) * Math.hypot(ctm.a, ctm.b) / k;
          if (px < FLOOR - 0.05) out.push({slide: n, kind: 'size', what: desc, px: +px.toFixed(2)});
        } else if (!el.closest('div.fig svg') && !el.closest('mjx-container') && [...el.childNodes].some(c => c.nodeType === 3 && c.textContent.trim())) {
          const px = parseFloat(getComputedStyle(el).fontSize);
          if (px < FLOOR - 0.05) out.push({slide: n, kind: 'size', what: desc, px});
        } else if (tag === 'mjx-container') {
          // MathJax SVG: 1 ex of the font is the glyph scale; Marp may shrink an overflowing block (transform)
          const svg = el.querySelector('svg');
          if (svg) {
            const fs = parseFloat(getComputedStyle(el).fontSize);
            const shrink = (svg.getBoundingClientRect().width / k) / (parseFloat(getComputedStyle(svg).width) || 1);
            const scripts = fs * 0.707 * Math.min(1, shrink);       // first-level sub/superscript
            if (scripts < FLOOR - 0.05) out.push({slide: n, kind: 'size', what: 'maths sub/superscripts', px: +scripts.toFixed(1)});
          }
        }
      }
    });
    if (window.__debug) out.push(...window.__debug);
    return out;
  }, FLOOR);
  console.log(JSON.stringify(problems));
  await browser.close();
})().catch(e => { console.error(e); process.exit(2); });
