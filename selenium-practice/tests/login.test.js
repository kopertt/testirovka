import assert from 'node:assert/strict';
import { it } from 'node:test';
import { pageSuite } from '../support/page-suite.js';
import { login } from '../support/login.js';

pageSuite('Страница входа', 'index.html', (browser) => {
  it('показывает заголовок «Вход в систему»', async () => {
    assert.equal(await browser().getTitle(), 'Вход в систему');
  });

  for (const [name, username, password, expected, cssClass] of [
    ['принимает верные учётные данные', 'student', '12345', 'Добро пожаловать, student!', 'success'],
    ['отклоняет неверный пароль', 'student', '00000', 'Неверный логин или пароль', 'error'],
    ['показывает подсказку при пустых полях', '', '', 'Заполните все поля', 'error'],
  ]) {
    it(name, async () => {
      const message = await login(browser(), username, password);
      assert.equal(await message.getText(), expected);
      assert.equal(await message.getAttribute('class'), cssClass);
    });
  }
});
