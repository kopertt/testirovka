import assert from 'node:assert/strict';
import { it } from 'node:test';
import { pageSuite } from '../support/page-suite.js';
import { register, validRegistration } from '../support/register.js';

pageSuite('Бонус: дефект проверки email', 'register.html', (browser) => {
  it('показывает ошибку для адреса из одного знака @', async () => {
    const { errors } = await register(browser(), { ...validRegistration, email: '@' });
    assert.deepEqual(errors, ['Некорректный email']);
  });
});
