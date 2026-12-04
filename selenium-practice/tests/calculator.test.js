import assert from 'node:assert/strict';
import { it } from 'node:test';
import { By } from 'selenium-webdriver';
import { pageSuite } from '../support/page-suite.js';

async function calculate(driver, left, operation, right) {
  await driver.findElement(By.id('a')).sendKeys(left);
  await driver.findElement(By.css(`#op option[value="${operation}"]`)).click();
  if (right !== '') await driver.findElement(By.id('b')).sendKeys(right);
  await driver.findElement(By.id('calc')).click();
  return driver.findElement(By.id('result')).getText();
}

pageSuite('Калькулятор', 'calculator.html', (browser) => {
  // 0.1 и 0.2 представлены приближённо в IEEE 754. Интерфейс выводит сумму без округления.
  for (const [name, left, operation, right, expected] of [
    ['складывает 2 и 3', '2', '+', '3', '5'],
    ['вычитает 4 из 10', '10', '-', '4', '6'],
    ['умножает 6 на 7', '6', '*', '7', '42'],
    ['делит 8 на 2', '8', '/', '2', '4'],
    ['показывает ошибку при делении на ноль', '5', '/', '0', 'Ошибка: деление на ноль'],
    ['просит заполнить пустое второе поле', '5', '+', '', 'Введите оба числа'],
    ['складывает отрицательное и положительное числа', '-5', '+', '2', '-3'],
    ['показывает результат 0.1 + 0.2 без округления (бонус)', '0.1', '+', '0.2', '0.30000000000000004'],
  ]) {
    it(name, async () => {
      assert.equal(await calculate(browser(), left, operation, right), expected);
    });
  }
});
