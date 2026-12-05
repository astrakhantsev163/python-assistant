# templates — Jinja2-страницы

## Каркас

Новая страница копируется из `templates/index.html`:

- `<html lang="ru">`, осмысленный `<title>`;
- `<head>`: Inter из Google Fonts + CSS **в этом порядке**:
  `base → header → main → footer → buttons → weather_cards → burger_menu`
  (+ `modal_doctors` только там, где есть модалки);
- шапка `.site-header` с бургером и `.menu`; активный пункт — `.is-active`;
- `<main><div class="container">…</div></main>`; `<h1>` в `.hero`;
- футер.

## Правила

- Пути к статике — абсолютные: `/static/...` (иначе ломаются на `/doctors/`).
- Контекст приходит из `utils/decorators.py`; функция роутера обязана вернуть dict.
  Главная получает `weather_data`, `selected_city`, `usd`, `eur`, `today`, `city_choices`;
  доктора — `doctors` (кортеж списков для `zip`).
- Форматирование времени: `{{ time.strftime('%H:%M') }}`.
- Модалки — в конце `<body>`, не внутри `.weather-card` (там `backdrop-filter`/`transform`).
- ID на странице уникальны; JS-хуки не переименовывать: `#add-doctor`, `#modal-doctor`,
  `#delete-modal`, `#delete-doctor-id`, `#delete-doctor-name`, `.close-btn`, `.close`.
- Классы компонентов — из `docs/ui-style.md`; новых стилей без необходимости не добавлять.

## Проверка

- Страница отдаёт 200, консоль браузера без ошибок.
- Адаптив на ~800px и ~1440px.
