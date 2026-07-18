const puppeteer = require('puppeteer');
const path = require('path');

(async () => {
  const browser = await puppeteer.launch({ args: ['--no-sandbox', '--disable-setuid-sandbox'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 900 });
  const filePath = 'file://' + path.resolve('/Users/m.udarshreddy/projec/agent_finder/index.html');
  await page.goto(filePath, { waitUntil: 'networkidle0', timeout: 30000 });
  await new Promise(r => setTimeout(r, 2000));
  
  const fs = require('fs');
  if (!fs.existsSync('/Users/m.udarshreddy/projec/agent_finder/screenshots')) {
    fs.mkdirSync('/Users/m.udarshreddy/projec/agent_finder/screenshots');
  }
  
  await page.screenshot({ path: '/Users/m.udarshreddy/projec/agent_finder/screenshots/full.png', fullPage: true });
  console.log('Screenshot saved');
  await browser.close();
})();
