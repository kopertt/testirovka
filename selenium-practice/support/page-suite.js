import { after, before, beforeEach, describe } from 'node:test';
import { createBrowser } from './browser.js';

export function pageSuite(name, file, scenarios) {
  const pageUrl = new URL(`../app/${file}`, import.meta.url).href;
  describe(name, () => {
    let driver;
    before(async () => { driver = await createBrowser(); });
    beforeEach(async () => { await driver.get(pageUrl); });
    after(async () => { await driver?.quit(); });
    scenarios(() => driver);
  });
}
