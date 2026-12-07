# static — стили и JavaScript

## Стили

| Файл | Ответственность |
|---|---|
| `styles/base.css` | токены, reset, фон, типографика, `.container` |
| `styles/header.css` | шапка, бренд, десктопное меню |
| `styles/main.css` | контент, панели, формы, адаптив 1000px |
| `styles/footer.css` | футер |
| `styles/buttons.css` | кнопки |
| `styles/weather_cards.css` | карточки погоды/докторов |
| `styles/burger_menu.css` | мобильное меню ≤820px |
| `styles/modal_doctors.css` | модалки (базовые `.modal`, `.close`) |
| `styles/modal_weather.css` | попап погоды и курсов в шапке |

JavaScript: `javascript/modal_doctors.js` (доктора), `javascript/weather_modal.js` (попап погоды).

Правила:

- Только токены `var(--...)`; хардкод цветов/радиусов/теней запрещён (исключение — градиент акцента).
- Без CSS-фреймворков и inline-стилей.
- Новый компонент сначала проверь в таблице `docs/ui-style.md`, потом добавляй класс.
- Не ломать порядок подключения файлов в шаблонах.

## JavaScript

- Один файл на страницу/фичу: `javascript/<feature>.js`.
- Инициализация в `DOMContentLoaded`; каждая выборка проверяется на `null`.
- Показ/скрытие модалок — только `element.style.display = 'block' | 'none'`.
- Стабильные хуки: `#add-doctor`, `#modal-doctor`, `#delete-modal`,
  `#delete-doctor-id`, `#delete-doctor-name`, `.close-btn`, `.close`.
- Новые сторонние библиотеки не подключать без необходимости.

Подробный гайд: `docs/ui-style.md`.
