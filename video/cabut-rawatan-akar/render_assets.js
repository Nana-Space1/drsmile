// Renders every block in assets.html to a transparent PNG in ./build/assets/
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const out = path.join(__dirname, 'build', 'assets');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, 'assets.html'));
  await page.evaluate(() => document.fonts.ready);
  const ids = await page.$$eval('body > .a', els => els.map(e => e.id));
  for (const id of ids) {
    await page.locator('#' + id).screenshot({ path: path.join(out, id + '.png'), omitBackground: true });
  }
  await browser.close();
  console.log('rendered', ids.join(' '));
})();
