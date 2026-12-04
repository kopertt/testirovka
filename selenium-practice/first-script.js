import { createBrowser } from './support/browser.js';
import { login } from './support/login.js';

const driver = await createBrowser();
try {
  await driver.get(new URL('./app/index.html', import.meta.url).href);
  console.log('Заголовок страницы:', await driver.getTitle());
  const message = await login(driver, 'student', '12345');
  console.log('Сообщение на странице:', await message.getText());
} finally {
  await driver.quit();
}
