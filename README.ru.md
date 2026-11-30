<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="Логотип CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Открытое рабочее пространство для документов и Markdown, рассчитанное на людей и ИИ-агентов.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">Лицензия MIT</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Открыть Web-версию</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Скачать приложение для компьютера</a> · <a href="docs/USER_GUIDE.md">Руководство пользователя</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Последний выпуск](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![Рабочее пространство CleanText Studio для компьютера](assets/screenshots/current/locale-main-ru.png)

CleanText Studio помогает превращать скопированный текст и рабочие документы в понятные структурированные файлы Markdown, TXT и Word. Настольное приложение предоставляет полный набор функций очистки и преобразования. Web-версия обрабатывает и экспортирует файлы локально в браузере.

<!-- topic:why -->
## Зачем использовать CleanText Studio

- Очищайте скопированные тексты и черновики, созданные ИИ, сохраняя заголовки, списки, таблицы, код, ссылки и поддерживаемые формулы.
- Преобразуйте Markdown, TXT и DOCX, изучайте диагностику и используйте профиль Agent-ready Markdown, который сохраняет инструкции и код.
- Проверяйте результат перед экспортом. Настольное приложение также открывает старые двоичные DOC-файлы с помощью локально установленного LibreOffice.

<!-- topic:features -->
## Возможности

- **Очистка текста:** настройте обработку разметки Markdown, абзацев, URL и фрагментов инструктивных подписей.
- **Структура документа:** единое дерево документа сохраняет заголовки, списки, таблицы, объединённые ячейки, ссылки и поддерживаемые формулы Word в предварительном просмотре и при экспорте.
- **Преобразование форматов:** входные и выходные форматы Markdown, TXT и DOCX. Поддерживаемые формулы можно экспортировать как редактируемые формулы Word. Упрощение некоторых элементов отмечается в диагностике и может потребовать проверки.
- **Необязательная доработка с ИИ:** настройте провайдера со своим ключом и проверьте текст до отправки. Предложение ИИ не заменяет локальный результат автоматически.
- **Интерфейс:** 12 языков, включая арабский RTL, и светлая, тёмная тема или тема системы.

<!-- topic:desktop -->
<!-- topic:web -->
## Настольная и Web-версии

| Возможность | Настольная | Web |
| --- | --- | --- |
| Ввод и вывод | Markdown, TXT, DOCX | Markdown, TXT, DOCX |
| Двоичный `.doc` | Требуется локальный LibreOffice | Не поддерживается |
| Пакетное преобразование | Очередь файлов | По одному файлу |
| Очистка | Полная, с сохранением структуры | Очистка в браузере |
| Ограничение размера | Зависит от ресурсов системы | 20 МиБ на файл |
| Структура Word | Обычные таблицы, поддерживаемые объединённые ячейки и формулы OMML | Объекты Word могут упрощаться; формулы представлены текстом |
| Доработка с ИИ | Необязательный провайдер BYOK | Недоступна |
| Языки и темы | 12 языков; светлая, тёмная, системная | 12 языков; светлая, тёмная, системная |

Web-версия обрабатывает документы в браузерном Web Worker и не загружает файлы на сервер. Форматы и ограничения описаны в [руководстве по преобразованию](docs/DOCUMENT_CONVERSION.md).

<!-- topic:download -->
## Загрузка и быстрый старт

[Web-версия](https://sirizhao.github.io/CleanText-Studio/) работает без установки. Настольные сборки доступны на странице [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest):

- установщик и портативный ZIP для Windows x64
- ZIP для macOS Apple Silicon
- tar.gz для Linux x86_64
- Web ZIP для работы без сети

Выпуск **v2.5.5-r1** содержит обновлённые пакеты, версия приложения при этом остаётся **2.5.5**. Эти файлы отличаются от опубликованных под исходной меткой `v2.5.5`. Скачайте `SHA256SUMS.txt` с той же страницы выпуска и сравните хеш файла. Пакеты Windows не подписаны; пакеты macOS также не подписаны и не нотариально заверены.

Для разработки из исходного кода используйте Python 3.12:

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

<!-- topic:privacy -->
## Конфиденциальность

Очистка текста и преобразование документов выполняются локально. Файлы Web-версии остаются в браузере. Необязательная функция ИИ в настольном приложении отправляет выбранный текст настроенному провайдеру только после просмотра и подтверждения запроса. Дальнейшая обработка определяется политикой провайдера. Если платформа это поддерживает, ключи API хранятся в системном хранилище учётных данных; также их можно оставить только в памяти текущего сеанса. В обычный JSON настроек ключи не записываются. Подробнее — в разделе [ИИ и конфиденциальность](docs/AI_PRIVACY.md).

<!-- topic:developer -->
## Разработка и участие

Настольное приложение написано на Python и PySide6; статическая Web-версия использует TypeScript, Vite и браузерные Worker. Основной код находится в `src/cleantext_studio/`, код Web-версии — в `web/src/`. Ознакомьтесь с [руководством по разработке](docs/DEVELOPMENT.md), [архитектурой](docs/ARCHITECTURE.md) и [правилами участия](CONTRIBUTING.md).

Запустите `ruff check .`, `mypy src` и `python -m pytest`. В каталоге `web/` выполните `npm ci`, `npm test`, `npm run build` и `npm run e2e`.

<!-- topic:license -->
## О проекте

Проект распространяется по [лицензии MIT](LICENSE). Также доступны [история изменений](CHANGELOG.md), [политика безопасности](SECURITY.md), [лицензии сторонних компонентов](THIRD_PARTY_LICENSES.md) и [уведомления о сторонних компонентах](THIRD_PARTY_NOTICES.md). Приветствуются сообщения об ошибках, точечные исправления, помощь с документацией и переводами.
