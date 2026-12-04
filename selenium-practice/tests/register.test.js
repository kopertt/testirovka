import assert from 'node:assert/strict';
import { it } from 'node:test';
import { By } from 'selenium-webdriver';
import { pageSuite } from '../support/page-suite.js';
import { register, validRegistration } from '../support/register.js';

pageSuite('Регистрация', 'register.html', (browser) => {
  it('при открытии согласие снято и кнопка заблокирована', async () => {
    assert.equal(await browser().findElement(By.id('agree')).isSelected(), false);
    assert.equal(await browser().findElement(By.id('submit')).isEnabled(), false);
  });

  it('галочка включает кнопку, её снятие снова блокирует', async () => {
    const agree = await browser().findElement(By.id('agree'));
    const submit = await browser().findElement(By.id('submit'));
    await agree.click();
    assert.equal(await agree.isSelected(), true);
    assert.equal(await submit.isEnabled(), true);
    await agree.click();
    assert.equal(await agree.isSelected(), false);
    assert.equal(await submit.isEnabled(), false);
  });

  it('регистрирует Ивана из Казани и показывает подтверждение', async () => {
    assert.deepEqual(await register(browser(), validRegistration), {
      errors: [], result: 'Регистрация успешна: Иван, Казань',
    });
  });

  it('показывает четыре сообщения при отправке пустой формы', async () => {
    assert.deepEqual(await register(browser()), {
      errors: [
        'Имя должно быть не короче 2 символов', 'Некорректный email',
        'Возраст должен быть от 14 до 100', 'Выберите город',
      ],
      result: '',
    });
  });

  it('у email без @ показывает только ошибку адреса', async () => {
    const { errors } = await register(browser(), { ...validRegistration, email: 'ivan.mail.ru' });
    assert.deepEqual(errors, ['Некорректный email']);
  });

  it('проверяет границу возраста: 13 отклоняется, 14 принимается', async () => {
    const rejected = await register(browser(), { ...validRegistration, age: '13' });
    assert.deepEqual(rejected.errors, ['Возраст должен быть от 14 до 100']);
    await browser().navigate().refresh();
    const accepted = await register(browser(), { ...validRegistration, age: '14' });
    assert.deepEqual(accepted.errors, []);
    assert.equal(accepted.result, 'Регистрация успешна: Иван, Казань');
  });

  it('отклоняет имя из одной буквы', async () => {
    const { errors } = await register(browser(), { ...validRegistration, name: 'И' });
    assert.deepEqual(errors, ['Имя должно быть не короче 2 символов']);
  });
});
