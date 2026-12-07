# UI-гайд

Единый стиль проекта: тёмная тема, тёплый графит, один янтарный акцент, без градиентов,
стекла и цветных теней, шрифт Inter. Все новые страницы и компоненты обязаны следовать этому документу.

## Принципы

1. **Только токены.** Цвета, радиусы, тени — через `var(--...)`. Хардкод запрещён.
2. **Переиспользование компонентов.** Сначала ищи готовый класс в таблице
   «Компоненты», потом добавляй новый.
3. **Ванильный CSS/JS.** Без Tailwind, Bootstrap и других фреймворков, без inline-стилей.
4. **Светлая тема не предусмотрена.** Дизайн рассчитан только на тёмный фон.
5. **Доступность.** Семантика, `aria-label`, видимый фокус, клавиатурная навигация.

## Подключение CSS (порядок важен)

```html
<link rel="stylesheet" href="/static/styles/base.css">
<link rel="stylesheet" href="/static/styles/header.css">
<link rel="stylesheet" href="/static/styles/main.css">
<link rel="stylesheet" href="/static/styles/footer.css">
<link rel="stylesheet" href="/static/styles/buttons.css">
<link rel="stylesheet" href="/static/styles/weather_cards.css">
<link rel="stylesheet" href="/static/styles/burger_menu.css">
<!-- на страницах с модалками -->
<link rel="stylesheet" href="/static/styles/modal_doctors.css">
<link rel="stylesheet" href="/static/styles/modal_weather.css">
```

Шрифт Inter — Google Fonts с fallback на `Segoe UI`/`system-ui`. Пути к статике
только абсолютные (`/static/...`), иначе на `/doctors/` они ломаются.

## Файлы стилей

| Файл | Содержимое |
|---|---|
| `base.css` | токены, reset, фон, типографика, `.container`, `.muted`, `overflow-x: clip` |
| `header.css` | `.site-header`, шапка, бренд, виджет погоды `.header-widget`, сетка `.layout`, сайдбар `.sidebar` |
| `main.css` | `main`, `.hero`, `.dashboard`, `.panel`, формы, сетки/адаптив 1000px |
| `footer.css` | футер |
| `buttons.css` | `.submit-button`, `.btn`, `.btn-danger` |
| `weather_cards.css` | `.weather-grid`, `.weather-card`, карточки погоды и докторов |
| `burger_menu.css` | мобильный сайдбар-панель и бургер (≤820px) |
| `modal_doctors.css` | `.modal`, `.modal-content`, `.close`, `.modal-actions` |
| `purchase.css` | таблица закупок: `.purchase-table`, индикатор заряда `.charge`, действия строки `.row-action` |
| `modal_weather.css` | попап погоды и курсов: `.weather-modal-*`, `.weather-now`, `.weather-modal-forecast` |

## Токены (`base.css`, `:root`)

| Токен | Значение / назначение |
|---|---|
| `--bg` | `#0d0f12` — базовый фон, он же фон шапки и футера |
| `--glass` | `#15181c` — панели и карточки (сплошной цвет, без прозрачности) |
| `--glass-strong` | `#1e2227` — активные элементы, вложенные блоки |
| `--border` / `--border-strong` | границы `rgba(236,238,240,.08)` / `.16` |
| `--text` / `--muted` | `#eceef0` / `#8e959d` |
| `--accent` | `#f2b84b` — янтарный акцент: основная кнопка, фокус, выбранное |
| `--on-accent` | `#17120a` — текст на акцентной кнопке |
| `--danger` | `#e5484d` — удаление |
| `--scrim` | `rgba(0,0,0,.6)` — затемнение фона модалок |
| `--radius-lg` / `--radius-md` / `--radius-sm` | `20px` панели / `14px` карточки / `10px` контролы, бейджи, меню |
| `--ring` | фокус-обводка `0 0 0 3px rgba(242,184,75,.4)` |
| `--accent-glow` | тёплое свечение акцента, только для `.brand` |
| `--font` | Inter + системный стек |

Фон страницы — сплошной `--bg`. Градиенты, цветные тени и `backdrop-filter` не используем.
Исключение: тёплое свечение названия сервиса (`.brand`, токен `--accent-glow`).
Числа и температура — `--text`. Акцент — только на главном действии, выбранном элементе и фокусе.

## Компоненты

| Класс | Где используется | Смысл |
|---|---|---|
| `.container` | все страницы | `min(1180px, 100% - 48px)`, центрирование |
| `.site-header` / `.header-inner` | шапка | sticky, сплошной фон, высота 72px |
| `.brand` | шапка | логотип-ссылка на `/` цветом `--text` |
| `.layout` | все страницы | сетка: колонка `240px` с сайдбаром и основной контент (`main`) |
| `.sidebar` / `.menu` / `.menu a` | навигация | боковой столбец слева; пункт — маркер-квадрат и подпись; активный — `.is-active` (`--glass-strong`, жирный) |
| `.menu-toggle` / `.menu-icon` | мобильная навигация | чекбокс-хак на уровне `body`, бургер в шапке, ≤820px |
| `.hero` / `.hero-row` | верх страницы | заголовок + подзаголовок; `-row` добавляет блок справа |
| `.dashboard` | главная | сетка 2 колонки для панелей |
| `.panel` / `.panel-head` | главная | панель на `--glass` и её заголовок |
| `.badge` | панели | маленькая подпись-пилюля |
| `.stats` / `.stat` / `.stat-label` / `.stat-value` | курсы | сетка показателей |
| `.field` / `.field-label` | формы | обёртка label + input/select |
| `.weather-form` | главная | форма выбора города |
| `.section-head` | главная | заголовок секции + пояснение |
| `.weather-grid` | главная, доктора | `auto-fill`, карточки от 240px |
| `.weather-card` | обе страницы | карточка на `--glass` |
| `.weather-card-head` / `.weather-time` | погода | день + время |
| `.weather-temp` / `.weather-type` | погода | температура цветом `--text` и тип |
| `.doctor-card` / `.doctor-meta` | доктора | карточка доктора и строки «ключ — значение» |
| `.close-btn` | доктора | круглая кнопка удаления на карточке |
| `.edit-btn` | доктора | круглая кнопка редактирования на карточке, левее `.close-btn` |
| `.submit-button` / `.btn` | действия | кнопка-пилюля на `--accent` с текстом `--on-accent` |
| `.btn-danger` | удаление | красная кнопка |
| `.modal` / `.modal-content` / `.close` | доктора, погода | оверлей `--scrim` и окно на `--glass` |
| `.header-widget` | шапка | кнопка-пилюля: город, температура, описание, курсы; открывает попап погоды |
| `.weather-modal-content` | попап погоды | широкое окно (960px): шапка с выбором города, текущая погода, прогноз, курсы |
| `.modal-actions` | доктора | отступ у формы в модалке |

## Каркас страницы

Копируй из `templates/index.html`. Минимальный скелет:

```html
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Personal Assistant — Название</title>
    <link rel="icon" href="/static/favicon.ico" type="image/x-icon">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/static/styles/base.css">
    <link rel="stylesheet" href="/static/styles/header.css">
    <link rel="stylesheet" href="/static/styles/main.css">
    <link rel="stylesheet" href="/static/styles/footer.css">
    <link rel="stylesheet" href="/static/styles/buttons.css">
    <link rel="stylesheet" href="/static/styles/weather_cards.css">
    <link rel="stylesheet" href="/static/styles/burger_menu.css">
</head>
<body>
    <input type="checkbox" id="menu-toggle" class="menu-toggle">
    <header class="site-header">
        <div class="container header-inner">
            <a class="brand" href="/">Personal Assistant</a>
            <label for="menu-toggle" class="menu-icon" aria-label="Открыть меню">
                <span></span>
                <span></span>
                <span></span>
            </label>
        </div>
    </header>

    <div class="layout">
        <aside class="sidebar">
            <nav class="menu" aria-label="Основная навигация">
                <ul>
                    <li><a href="/" class="is-active">Главная</a></li>
                    <li><a href="/doctors/">Доктора</a></li>
                    <li><a href="/purchase/">Закупка</a></li>
                </ul>
            </nav>
        </aside>

        <main>
            <div class="container">
                <section class="hero">
                    <h1>Заголовок страницы</h1>
                    <p class="muted">Короткое пояснение.</p>
                </section>

                <!-- Контент: .panel / .weather-grid / .weather-card -->
            </div>
        </main>
    </div>

    <footer>
        <div class="container">
            <p>&copy; 2025 Personal Assistant. Все права защищены.</p>
        </div>
    </footer>
</body>
</html>
```

Активный пункт меню — `.is-active`.

## Модальные окна

- `.modal` — `position: fixed; display: none`, показывается через
  `element.style.display = 'block'`.
- Одна модалка на страницу; данные карточки передаются атрибутами
  `data-*`, а не дублированием `id`.
- **Не вкладывать `.modal` в контейнер с `transform`, `filter` или
  `backdrop-filter`** (например, в `.weather-card`): он создаёт containing block,
  и `position: fixed` обрезается. Модалки — в конце `<body>`.
- Закрытие: крестик `.close` и клик по фону `.modal`.
- Форма внутри модалки — `display: grid; gap: 14px`.

## Адаптивность

- `max-width: 1000px`: `.dashboard` → 1 колонка, `.weather-form` → в столбец.
- `max-width: 820px`: мобильная навигация. Сайдбар становится фиксированной панелью слева под шапкой
  (`translateX(-100%)` → `0`), сетка `.layout` — в одну колонку, бургер — три полоски (`span`) в `.menu-icon`.
- `html { overflow-x: clip }` — страховка от горизонтального скролла.
- Проверять на ширинах ~800px и ~1440px.

## Правила для нового UI

1. **Только токены** — не хардкодить цвета/радиусы/тени.
2. **Новая страница = копия каркаса** из `templates/index.html`; порядок CSS сохранять.
3. **Модалки — на уровне `<body>`**, ID уникальны.
4. **Стабильные JS-хуки:** `#add-doctor`, `#modal-doctor`, `#delete-modal`,
   `#delete-doctor-id`, `#delete-doctor-name`, `.close-btn`, `.close`.
   Показ/скрытие — через `style.display`.
5. **JS — null-safe:** инициализация в `DOMContentLoaded`, проверки `if (!el) return`,
   никаких падений на пустых списках.
6. **Доступность:** интерактив — `<button>`, `aria-label` у иконочных кнопок,
   `aria-label="Основная навигация"` у nav, `:focus-visible`.
7. **Абсолютные пути статики** (`/static/...`) и `lang="ru"`.
8. **Без inline-стилей и внешних фреймворков.**

### Чек-лист новой страницы

- [ ] Скопирован каркас, CSS подключены в нужном порядке.
- [ ] `<h1>` в `.hero`, контент в `.container`, активный пункт меню `.is-active`.
- [ ] Использованы существующие компоненты (`.panel`, `.weather-card`, `.submit-button`, `.field`).
- [ ] Нет хардкода цветов; проверено на 800px и 1440px.
- [ ] Модалки (если есть) в конце `<body>`, ID уникальны.
- [ ] Консоль браузера без ошибок, страница отдаёт 200.

## JavaScript

- Один файл на страницу/фичу в `static/javascript/`.
- Инициализация: `document.addEventListener('DOMContentLoaded', ...)`.
- Все выборки элементов проверяются на `null`.
- Не переименовывать существующие хуки без обновления шаблона и JS.
- Модалки открываются/закрываются только сменой `style.display`.
