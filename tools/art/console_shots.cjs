// Puts each mock screen inside the Escape game's own frame and photographs it, so a mock is
// seen the way the game will be: the same leather, displays and three buttons.
//   (in a checkout of fuga-de-adorninho) npx vite --port 5199
//   node tools/art/console_shots.cjs
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const MOCK = path.join(__dirname, 'out', 'mock');
const OUT = path.join(__dirname, 'out', 'shots');
const ARROWS = { left: 'M22 -40 L-18 0 L22 40', jump: 'M-40 20 L0 -20 L40 20', right: 'M-22 -40 L18 0 L-22 40' };
const SHOTS = [
  { file: 'title-en', hud: { score: 0, lives: 5, stage: '1-1', coins: 0 } },
  { file: 'a-beach', hud: { score: 4350, lives: 5, stage: '1-2', coins: 12 } },
  { file: 'a-avenue', hud: { score: 28900, lives: 4, stage: '2-1', coins: 7 } },
  { file: 'b-arena', hud: { score: 599, lives: 5, stage: ' 3', coins: 9 } },
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  await page.goto('http://localhost:5199/?lang=en');
  await page.waitForTimeout(3500);
  for (const shot of SHOTS) {
    const data = 'data:image/png;base64,' + fs.readFileSync(path.join(MOCK, shot.file + '.png')).toString('base64');
    await page.evaluate(async ({ data, hudValues, arrows }) => {
      const view = document.querySelector('#view');
      let img = view.querySelector('img.mock');
      if (!img) {
        img = document.createElement('img');
        img.className = 'mock';
        img.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated;z-index:5';
        view.style.position = 'relative';
        view.appendChild(img);
      }
      img.src = data;
      await img.decode();
      const { hud } = await import('/src/ui/hud.ts');
      hud.set(hudValues);
      document.querySelector('#d-coins .legend').textContent = 'WAVE';
      const order = ['left', 'jump', 'right'];
      document.querySelectorAll('.act').forEach((b, i) => b.querySelectorAll('path').forEach((p) => p.setAttribute('d', arrows[order[i]])));
    }, { data, hudValues: shot.hud, arrows: ARROWS });
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.join(OUT, shot.file + '.png') });
    console.log(shot.file);
  }
  await browser.close();
})();
