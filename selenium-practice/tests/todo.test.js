import assert from 'node:assert/strict';
import { it } from 'node:test';
import { By, Key } from 'selenium-webdriver';
import { pageSuite } from '../support/page-suite.js';

pageSuite('Список дел', 'todo.html', (browser) => {
  const input = () => browser().findElement(By.id('new-task'));
  const items = () => browser().findElements(By.css('#task-list li'));
  const count = () => browser().findElement(By.id('count')).getText();

  async function add(text) {
    if (text) await (await input()).sendKeys(text);
    await browser().findElement(By.id('add-btn')).click();
  }

  async function labels() {
    const tasks = await browser().findElements(By.css('#task-list li .text'));
    return Promise.all(tasks.map((task) => task.getText()));
  }

  it('при открытии список пуст и счётчик равен нулю', async () => {
    assert.equal((await items()).length, 0);
    assert.equal(await count(), 'Задач: 0');
  });

  it('добавляет задачу «Купить хлеб»', async () => {
    await add('Купить хлеб');
    assert.deepEqual(await labels(), ['Купить хлеб']);
  });

  it('после добавления очищает поле', async () => {
    await add('Купить хлеб');
    assert.equal(await (await input()).getAttribute('value'), '');
  });

  it('после добавления трёх задач счётчик показывает три', async () => {
    for (const title of ['Первая', 'Вторая', 'Третья']) await add(title);
    assert.equal((await items()).length, 3);
    assert.equal(await count(), 'Задач: 3');
  });

  it('удаляет только вторую задачу из трёх', async () => {
    for (const title of ['Первая', 'Вторая', 'Третья']) await add(title);
    const [, second] = await items();
    await second.findElement(By.css('.delete')).click();
    assert.deepEqual(await labels(), ['Первая', 'Третья']);
    assert.equal(await count(), 'Задач: 2');
  });

  it('пустой ввод и строка из пробелов не добавляют задач', async () => {
    await add('');
    assert.equal((await items()).length, 0);
    await add('   ');
    assert.equal((await items()).length, 0);
    assert.equal(await count(), 'Задач: 0');
  });

  it('добавляет задачу после нажатия Enter', async () => {
    await (await input()).sendKeys('Сделать уроки', Key.ENTER);
    assert.deepEqual(await labels(), ['Сделать уроки']);
  });
});
