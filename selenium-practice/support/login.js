import { By, until } from 'selenium-webdriver';

export async function login(driver, username, password) {
  if (username) await driver.findElement(By.id('username')).sendKeys(username);
  if (password) await driver.findElement(By.id('password')).sendKeys(password);
  await driver.findElement(By.id('login-btn')).click();

  const message = await driver.findElement(By.id('message'));
  await driver.wait(until.elementIsVisible(message), 3000);
  return message;
}
