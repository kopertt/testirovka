import assert from 'node:assert/strict';
import { it } from 'node:test';
import { By, until } from 'selenium-webdriver';
import { pageSuite } from '../support/page-suite.js';

pageSuite('Пользователи', 'users.html', (browser) => {
  const element = (id) => browser().findElement(By.id(id));
  const rows = () => browser().findElements(By.css('#users tbody tr'));

  async function startLoading() {
    await (await element('load')).click();
  }

  async function waitForUsers() {
    const table = await element('users');
    await browser().wait(until.elementIsVisible(table), 5000);
    return table;
  }

  async function openModal() {
    await (await element('open-modal')).click();
    const modal = await element('modal');
    await browser().wait(until.elementIsVisible(modal), 3000);
    return modal;
  }

  it('при открытии таблица, загрузчик и окно скрыты', async () => {
    for (const id of ['users', 'loader', 'modal']) {
      assert.equal(await (await element(id)).isDisplayed(), false, id);
    }
  });

  it('во время загрузки виден индикатор и кнопка заблокирована', async () => {
    await startLoading();
    const loader = await element('loader');
    await browser().wait(until.elementIsVisible(loader), 1000);
    assert.equal(await loader.getText(), 'Загрузка...');
    assert.equal(await (await element('load')).isEnabled(), false);
  });

  it('после загрузки в таблице три строки', async () => {
    await startLoading();
    await waitForUsers();
    assert.equal((await rows()).length, 3);
  });

  it('в первой строке показана Анна с ролью тестировщика', async () => {
    await startLoading();
    await waitForUsers();
    const [first] = await rows();
    const cells = await first.findElements(By.css('td'));
    assert.deepEqual(await Promise.all(cells.map((cell) => cell.getText())), ['Анна', 'Тестировщик']);
  });

  it('после загрузки индикатор исчезает, а кнопка включается', async () => {
    await startLoading();
    await browser().wait(until.elementIsNotVisible(await element('loader')), 5000);
    await waitForUsers();
    assert.equal(await (await element('loader')).isDisplayed(), false);
    assert.equal(await (await element('load')).isEnabled(), true);
  });

  it('кнопка «О программе» открывает окно с номером версии', async () => {
    const modal = await openModal();
    assert.equal(await modal.isDisplayed(), true);
    assert.match(await (await element('modal-text')).getText(), /Версия 1\.0/);
  });

  it('кнопка «Закрыть» скрывает окно', async () => {
    const modal = await openModal();
    await (await element('close-modal')).click();
    await browser().wait(until.elementIsNotVisible(modal), 3000);
    assert.equal(await modal.isDisplayed(), false);
  });

  it('повторная загрузка оставляет три строки (бонус)', async () => {
    for (let attempt = 0; attempt < 2; attempt++) {
      await startLoading();
      await waitForUsers();
      assert.equal((await rows()).length, 3);
    }
  });
});
