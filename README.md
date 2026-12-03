# Автоматизированное тестирование веб-приложений

Лабораторные работы № 1–10, вариант 8. Учебный стенд — The Internet.

| Работа | Тема | Отчёт |
| --- | --- | --- |
| 01 | Selenium WebDriver, локаторы и базовые действия | [Word](lab01/Лабораторная_01.docx) · [Markdown](lab01/REPORT.md) |
| 02 | Явные ожидания и динамические элементы | [Word](lab02/Лабораторная_02.docx) · [Markdown](lab02/REPORT.md) |
| 03 | Page Object и фикстуры | [Word](lab03/Лабораторная_03.docx) · [Markdown](lab03/REPORT.md) |
| 04 | Параметризация и тестовые данные | [Word](lab04/Лабораторная_04.docx) · [Markdown](lab04/REPORT.md) |
| 05 | Контексты браузера, редактор в iframe | [Word](lab05/Лабораторная_05.docx) · [Markdown](lab05/REPORT.md) |
| 06 | Клавиатура и интерактивные элементы | [Word](lab06/Лабораторная_06.docx) · [Markdown](lab06/REPORT.md) |
| 07 | Скачивание файлов, уведомления и оверлеи | [Word](lab07/Лабораторная_07.docx) · [Markdown](lab07/REPORT.md) |
| 08 | Таблицы и динамическое обновление DOM | [Word](lab08/Лабораторная_08.docx) · [Markdown](lab08/REPORT.md) |
| 09 | Selene и встроенные ожидания | [Word](lab09/Лабораторная_09.docx) · [Markdown](lab09/REPORT.md) |
| 10 | Единый фреймворк и аналитика по столбцу Due | [Word](lab10/Лабораторная_10.docx) · [Markdown](lab10/REPORT.md) |

## Установка

Потребуются Python 3.10+, Chrome или Firefox и доступ к учебному стенду. Selenium Manager подбирает драйвер при первом запуске. Все команды выполняются из корня проекта.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest tests/test_smoke.py -v
```

В Windows PowerShell команда активации — `.venv\Scripts\Activate.ps1`.

## Запуск

```sh
# Одна лабораторная работа
python -m pytest lab05/tests -v

# Единый прогон работ 1–10 с HTML-отчётом
python -m pytest -v --html=artifacts/report.html --self-contained-html

# Только дополнительное задание варианта 8 в работе 10
python -m pytest lab10/tests -v
```

HTML-отчёт содержит имена кейсов, статусы, длительность и детали ошибок. При падении браузерного теста скриншот сохраняется в `artifacts/screenshots/` и включается в HTML. Эксперименты с намеренными падениями запускаются по явному пути, указанному в отчётах.

Чтобы повторить параллельный прогон из отчётов, установите `pytest-xdist` командой `python -m pip install pytest-xdist` и добавьте к команде pytest флаг `-n 3`.

## Настройки

| Переменная | Значение по умолчанию | Назначение |
| --- | --- | --- |
| `BASE_URL` | `https://the-internet.herokuapp.com` | Адрес стенда |
| `BROWSER` | `chrome` | `chrome` или `firefox` |
| `TIMEOUT` | `10` | Таймаут явного ожидания в секундах |
| `HEADLESS` | `1` | `0` показывает окно браузера |
| `BROWSER_BINARY` | выбирает Selenium | Путь к исполняемому файлу браузера |
| `DRIVER_PATH` | выбирает Selenium Manager | Путь к WebDriver |
| `DOWNLOAD_ROOT` | системная временная папка | Родительский каталог изолированных папок загрузок |

Пример выбора Firefox в macOS или Linux: `BROWSER=firefox python -m pytest lab05/tests -v`.
