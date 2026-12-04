import assert from 'node:assert/strict';
import { it } from 'node:test';
import { By } from 'selenium-webdriver';
import { pageSuite } from '../support/page-suite.js';

pageSuite('Счётчик', 'counter.html', (browser) => {
  it('показывает заголовок «Счётчик»', async () => {
    assert.equal(await browser().getTitle(), 'Счётчик');
  });

  for (const [name, clicks, expected] of [
    ['при открытии равен нулю', [], '0'],
    ['после трёх плюсов равен трём', ['plus', 'plus', 'plus'], '3'],
    ['после двух плюсов и минуса равен одному', ['plus', 'plus', 'minus'], '1'],
    ['после минуса при нуле остаётся нулём', ['minus'], '0'],
    ['после сброса возвращается к нулю', ['plus', 'plus', 'reset'], '0'],
  ]) {
    it(name, async () => {
      for (const id of clicks) {
        await browser().findElement(By.id(id)).click();
      }
      assert.equal(await browser().findElement(By.id('counter')).getText(), expected);
    });
  }
});
