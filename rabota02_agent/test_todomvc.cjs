const assert = require('node:assert/strict');
const { mkdir, writeFile } = require('node:fs/promises');
const path = require('node:path');
const playwrightModule = process.env.PLAYWRIGHT_MODULE || 'playwright';
const { chromium } = require(playwrightModule);

const url = 'https://demo.playwright.dev/todomvc/';
const evidence = path.join(__dirname, 'evidence');
const screenshots = {
  filtered: '01-completed-filter.png',
  edited: '02-edit-saved.png',
  cleared: '03-cleared-completed.png',
  reloaded: '04-after-reload.png',
};

function setupPage(page) {
  const input = page.getByPlaceholder('What needs to be done?');
  const rows = page.locator('.todo-list li');
  const counter = page.locator('.todo-count');
  const add = async (label) => {
    await input.fill(label);
    await input.press('Enter');
  };
  const labels = () => page.locator('.todo-list li:visible label').allTextContents();
  const remaining = () => counter.innerText();
  const item = (label) => rows.filter({ has: page.getByText(label, { exact: true }) });
  const toggle = (label) => item(label).getByRole('checkbox');
  const snapshot = (name) => page.screenshot({
    path: path.join(evidence, screenshots[name]), fullPage: true,
  });
  const edit = async (oldLabel, newLabel, key) => {
    const row = item(oldLabel);
    await row.getByText(oldLabel, { exact: true }).dblclick();
    const editor = page.getByRole('textbox', { name: 'Edit' });
    await editor.fill(newLabel);
    await editor.press(key);
  };

  return { page, input, rows, add, labels, remaining, item, toggle, snapshot, edit };
}

const cases = [
  ['TC-01', 'Открытие пустого списка', 'Форма доступна, список пуст',
    async ({ input, labels }) => {
      assert.equal(await input.isVisible(), true);
      assert.deepEqual(await labels(), []);
      return 'Видно поле What needs to be done?, строк задач нет.';
    }],
  ['TC-02', 'Добавление двух задач', 'Две задачи показаны в порядке добавления, счётчик равен 2',
    async ({ add, labels, remaining }) => {
      await add('Task Alpha');
      await add('Task Beta');
      assert.deepEqual(await labels(), ['Task Alpha', 'Task Beta']);
      assert.match(await remaining(), /^2 items? left$/);
      return 'Task Alpha и Task Beta отображаются по порядку, показано 2 items left.';
    }],
  ['TC-03', 'Пустой ввод и строка из пробелов', 'Количество задач не меняется',
    async ({ input, add, labels, remaining }) => {
      await add('Task Alpha');
      await input.press('Enter');
      await add('   ');
      assert.deepEqual(await labels(), ['Task Alpha']);
      assert.match(await remaining(), /^1 item left$/);
      return 'Оба нажатия Enter оставили одну задачу и 1 item left.';
    }],
  ['TC-04', 'Пробелы по краям названия', 'Пробелы удаляются, внутренний текст сохраняется',
    async ({ add, labels }) => {
      await add('  Task Alpha  ');
      assert.deepEqual(await labels(), ['Task Alpha']);
      return 'В списке отображается точное название Task Alpha без крайних пробелов.';
    }],
  ['TC-05', 'Выполнение и возврат в активные', 'Флажок и счётчик меняются при двух переключениях',
    async ({ add, toggle, remaining }) => {
      await add('Task Alpha');
      const box = toggle('Task Alpha');
      await box.check();
      assert.equal(await box.isChecked(), true);
      assert.match(await remaining(), /^0 items? left$/);
      await box.uncheck();
      assert.equal(await box.isChecked(), false);
      assert.match(await remaining(), /^1 item left$/);
      return 'Флажок установлен и снят. Счётчик изменился с 1 на 0 и обратно на 1.';
    }],
  ['TC-06', 'Фильтры Active, Completed и All', 'Фильтры показывают подходящее подмножество задач',
    async ({ page, add, toggle, labels, item, snapshot }) => {
      await add('Task Alpha');
      await add('Task Beta');
      await toggle('Task Alpha').check();
      await page.getByRole('link', { name: 'Active' }).click();
      await item('Task Alpha').waitFor({ state: 'hidden' });
      assert.deepEqual(await labels(), ['Task Beta']);
      await page.getByRole('link', { name: 'Completed' }).click();
      await item('Task Beta').waitFor({ state: 'hidden' });
      assert.deepEqual(await labels(), ['Task Alpha']);
      await snapshot('filtered');
      await page.getByRole('link', { name: 'All' }).click();
      await item('Task Beta').waitFor({ state: 'visible' });
      assert.deepEqual(await labels(), ['Task Alpha', 'Task Beta']);
      return 'Active показал Task Beta, Completed показал Task Alpha, All показал обе задачи.';
    }],
  ['TC-07', 'Редактирование и Enter', 'Изменённое название сохраняется',
    async ({ add, edit, labels, snapshot }) => {
      await add('Task Alpha');
      await edit('Task Alpha', 'Task Alpha revised', 'Enter');
      assert.deepEqual(await labels(), ['Task Alpha revised']);
      await snapshot('edited');
      return 'После Enter в списке отображается Task Alpha revised.';
    }],
  ['TC-08', 'Редактирование и Escape', 'Редактор закрывается и сохраняется исходное название',
    async ({ page, add, edit, labels }) => {
      await add('Task Alpha');
      await edit('Task Alpha', 'Draft title', 'Escape');
      assert.deepEqual(await labels(), ['Task Alpha']);
      assert.equal(await page.getByRole('textbox', { name: 'Edit' }).count(), 0);
      return 'Редактор закрыт, черновик Draft title не сохранился.';
    }],
  ['TC-09', 'Удаление выбранной задачи', 'Вторая задача остаётся, счётчик равен 1',
    async ({ add, item, labels, remaining }) => {
      await add('Task Alpha');
      await add('Task Beta');
      const row = item('Task Alpha');
      await row.hover();
      await row.locator('button.destroy').click();
      assert.deepEqual(await labels(), ['Task Beta']);
      assert.match(await remaining(), /^1 item left$/);
      return 'После нажатия кнопки удаления Task Alpha исчезла, Task Beta осталась.';
    }],
  ['TC-10', 'Очистка выполненных', 'Кнопка удаляет выполненные, активные остаются',
    async ({ page, add, toggle, labels, remaining, snapshot }) => {
      await add('Task Alpha');
      await add('Task Beta');
      await add('Task Gamma');
      await toggle('Task Alpha').check();
      await toggle('Task Gamma').check();
      const clear = page.getByRole('button', { name: 'Clear completed' });
      await clear.click();
      assert.deepEqual(await labels(), ['Task Beta']);
      assert.match(await remaining(), /^1 item left$/);
      assert.equal(await clear.isVisible(), false);
      await snapshot('cleared');
      return 'Удалены Task Alpha и Task Gamma, осталась Task Beta. Кнопка скрылась.';
    }],
  ['TC-11', 'Обновление страницы', 'Названия и состояние выполненной задачи сохраняются',
    async ({ page, add, edit, toggle, labels, remaining, snapshot }) => {
      await add('Task Alpha');
      await add('Task Beta');
      await edit('Task Beta', 'Task Beta revised', 'Enter');
      await toggle('Task Alpha').check();
      await page.reload({ waitUntil: 'domcontentloaded' });
      await page.getByText('Task Beta revised', { exact: true }).waitFor();
      assert.deepEqual(await labels(), ['Task Alpha', 'Task Beta revised']);
      assert.equal(await toggle('Task Alpha').isChecked(), true);
      assert.equal(await toggle('Task Beta revised').isChecked(), false);
      assert.match(await remaining(), /^1 item left$/);
      await snapshot('reloaded');
      return 'После reload сохранены выполненная Task Alpha и активная Task Beta revised.';
    }],
  ['TC-12', 'Доступное имя флажка отдельной задачи', 'У флажка есть доступное имя, которое указывает на задачу',
    async ({ add, rows }) => {
      await add('Task Alpha');
      await add('Task Beta');
      const actual = await rows.first().locator('..').ariaSnapshot();
      await writeFile(path.join(evidence, '05-accessibility-tree.txt'), actual + '\n');
      const hasTaskSpecificNames = await rows.getByRole('checkbox', {
        name: /Task (Alpha|Beta)/,
      }).count();
      assert.equal(hasTaskSpecificNames, 2,
        `Флажки обеих задач имеют одинаковое доступное имя Toggle Todo. Дерево:\n${actual}`);
      return actual;
    }],
];

async function run() {
  await mkdir(evidence, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const report = {
    site: url,
    browser: `Chromium ${browser.version()}`,
    playwright: require(playwrightModule + '/package.json').version,
    node: process.version,
    timestamp: new Date().toISOString(),
    results: [],
  };
  try {
    for (const [id, name, expected, test] of cases) {
      const context = await browser.newContext({
        viewport: { width: 1000, height: 800 }, deviceScaleFactor: 1,
      });
      const page = await context.newPage();
      page.setDefaultTimeout(7500);
      try {
        const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 20000 });
        assert.equal(response.status(), 200);
        await page.getByPlaceholder('What needs to be done?').waitFor();
        const actual = await test(setupPage(page));
        report.results.push({ id, name, expected, actual, status: 'passed' });
      } catch (error) {
        report.results.push({ id, name, expected, actual: error.message, status: 'failed' });
        await page.screenshot({
          path: path.join(evidence, `${id.toLowerCase()}-failure.png`), fullPage: true,
        }).catch(() => {});
      } finally {
        await context.close();
      }
      console.log(`${id}: ${report.results.at(-1).status}`);
    }
  } finally {
    await browser.close();
    await writeFile(path.join(evidence, 'browser-run.json'), JSON.stringify(report, null, 2) + '\n');
  }
  if (report.results.some(({ status }) => status !== 'passed')) process.exitCode = 1;
}

run().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
