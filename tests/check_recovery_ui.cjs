// Optional UI integration check: start `python -m transitops_m.api` first.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');

(async () => {
  const browser = await chromium.launch({headless:true});
  try {
    for (const offline of [false, true]) {
      const page = await browser.newPage();
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      if (offline) await page.route('**/api/state', route => route.abort());
      await page.goto('http://127.0.0.1:8765/');
      await page.waitForFunction(() => document.getElementById('connection').textContent.includes('mode') ||
        document.getElementById('connection').textContent.startsWith('Connected'));
      assert.match(await page.locator('#connection').innerText(), offline ? /Browser demo/ : /Connected to Python/);
      async function command(name, steps) {
        const selector = `[data-action="${name}"]` + (steps ? `[data-steps="${steps}"]` : '');
        await page.locator(selector).click();
        await page.waitForFunction(() => !busy);
        assert.match(await page.locator('#error').innerText(), /^Command completed:/);
      }
      await page.locator('#restart').click();
      await page.waitForFunction(() => !busy && data.tick === 0);
      for (let i=0;i<8;i++) await command('tick',1);
      await command('stop'); await command('tick',20);
      await command('clear'); await command('reset'); await command('tick',1);
      let bus = await page.evaluate(() => data.buses['BUS-01']);
      assert.deepEqual([bus.state,bus.distance,bus.dwell_remaining], ['HOLDING',.2,3]);
      await command('resume'); await command('tick',1);
      bus = await page.evaluate(() => data.buses['BUS-01']);
      assert.deepEqual([bus.state,bus.distance,bus.dwell_remaining], ['IN_SERVICE',.2,2]);
      assert.deepEqual(errors,[]);
      console.log(`${offline ? 'Browser demo' : 'Python API'}: UI recovery verified; unfinished dwell preserved; no page errors`);
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exit(1); });
