import { By } from 'selenium-webdriver';

export const validRegistration = { name: 'Иван', email: 'ivan@mail.ru', age: '15', city: 'kazan' };

export async function register(driver, { name, email, age, city } = {}) {
  for (const [id, value] of Object.entries({ name, email, age })) {
    if (value) await driver.findElement(By.id(id)).sendKeys(value);
  }
  if (city) await driver.findElement(By.css(`#city option[value="${city}"]`)).click();
  await driver.findElement(By.id('agree')).click();
  await driver.findElement(By.id('submit')).click();
  const elements = await driver.findElements(By.css('#errors li'));
  return {
    errors: await Promise.all(elements.map((element) => element.getText())),
    result: await driver.findElement(By.id('result')).getText(),
  };
}
