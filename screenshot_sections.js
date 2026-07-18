const puppeteer = require('puppeteer');
const path = require('path');

(async () => {
  const browser = await puppeteer.launch({ args: ['--no-sandbox', '--disable-setuid-sandbox'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 900 });
  const filePath = 'file://' + path.resolve('/Users/m.udarshreddy/projec/agent_finder/index.html');
  await page.goto(filePath, { waitUntil: 'networkidle0', timeout: 30000 });
  await new Promise(r => setTimeout(r, 2000));

  const sections = [
    { name: 'hero', y: 0, h: 900 },
    { name: 'infra', y: 900, h: 800 },
    { name: 'identity', y: 1700, h: 800 },
    { name: 'memory', y: 2500, h: 800 },
    { name: 'action', y: 3300, h: 800 },
    { name: 'foundation_mission', y: 4100, h: 900 },
    { name: 'cta_footer', y: 5000, h: 700 },
  ];

  for (const s of sections) {
    await page.evaluate((y) => window.scrollTo(0, y), s.y);
    await new Promise(r => setTimeout(r, 300));
    await page.screenshot({ 
      path: `/Users/m.udarshreddy/projec/agent_finder/screenshots/${s.name}.png`,
      clip: { x: 0, y: s.y, width: 1440, height: s.h }
    });
  }
  console.log('Section screenshots saved');
  await browser.close();
})();
