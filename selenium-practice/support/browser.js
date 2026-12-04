import { Builder } from 'selenium-webdriver';
import chrome from 'selenium-webdriver/chrome.js';

export function createBrowser() {
  const options = new chrome.Options();
  if (process.env.HEADLESS !== '0') {
    options.addArguments('--headless=new', '--remote-debugging-pipe');
  }
  if (process.env.CHROME_BINARY) {
    options.setChromeBinaryPath(process.env.CHROME_BINARY);
  }

  const builder = new Builder().forBrowser('chrome').setChromeOptions(options);
  if (process.env.CHROMEDRIVER_PATH) {
    builder.setChromeService(new chrome.ServiceBuilder(process.env.CHROMEDRIVER_PATH));
  }
  return builder.build();
}
