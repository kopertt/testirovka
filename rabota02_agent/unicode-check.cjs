const { chromium } = require('playwright');
const assert = require('node:assert/strict');

(async () => {
    const browser = await chromium.launch();
    try {
        const page = await browser.newPage();
        await page.goto('https://demo.playwright.dev/todomvc/', { waitUntil: 'domcontentloaded' });
        const input = page.getByPlaceholder('What needs to be done?');
        const text = 'Проверить  отчёт № 2 ✅';
        await input.fill(text);
        await input.press('Enter');
        const label = page.locator('.todo-list li label');
        await label.waitFor();
        assert.equal(await label.textContent(), text);
        await page.reload({ waitUntil: 'domcontentloaded' });
        await label.waitFor();
        assert.equal(await label.textContent(), text);
        console.log('Unicode, emoji, two internal spaces and restoration after reload verified.');
    } finally {
        await browser.close();
    }
})().catch(error => {
    console.error(error);
    process.exitCode = 1;
});
