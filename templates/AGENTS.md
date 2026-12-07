# templates — Jinja2-страницы

## Каркас

Новая страница копируется из `templates/index.html`:

- `<html lang="ru">`, осмысленный `<title>`;
- `<head>`: Inter из Google Fonts + CSS **в этом порядке**:
  `base → header → main → footer → buttons → weather_cards → burger_menu`
  (+ компонентные стили страницы, например `purchase.css`, затем `modal_doctors` и `modal_weather`
  там, где есть модалки; попап погоды подключается на каждой странице);
- `{% with active_page=… %}`: шапка `partials/header.html`, затем `<div class="layout">` с
  `partials/sidebar.html` (меню `.menu`, активный пункт — `.is-active`) и `<main>`;
  новый пункт меню добавляется только в `partials/sidebar.html`;
- `<main><div class="container">…</div></main>`; `<h1>` в `.hero`;
- футер.

## Правила

- Пути к статике — абсолютные: `/static/...` (иначе ломаются на `/doctors/`).
- Контекст приходит из `utils/decorators.py`; функция роутера обязана вернуть dict.
  Все страницы получают `header` (город, погода за текущий час, прогноз, курсы, список городов)
  через `Depends(get_header_data)`; главная передаёт `low_items` (через `Depends(get_db)`); доктора — `doctors`
  (кортеж списков для `zip`).
- Форматирование времени: `{{ time.strftime('%H:%M') }}`.
- Модалки — в конце `<body>`, не внутри `.weather-card` (там `backdrop-filter`/`transform`).
- ID на странице уникальны; JS-хуки не переименовывать: `#add-doctor`, `#modal-doctor`,
  `#delete-modal`, `#delete-doctor-id`, `#delete-doctor-name`, `.close-btn`, `.close`.
- Классы компонентов — из `docs/ui-style.md`; новых стилей без необходимости не добавлять.

## Проверка

- Страница отдаёт 200, консоль браузера без ошибок.
- Адаптив на ~800px и ~1440px.
