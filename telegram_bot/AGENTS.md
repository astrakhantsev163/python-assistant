# telegram_bot — Telegram-бот

`TelegramBot` на `telebot` (pyTelegramBotAPI), токен — `BOT_TOKEN` из `.env`.

## Правила

- Хэндлеры регистрируются в `register_handlers()` одного класса; второй `TeleBot` не создавать.
- Зависимости внедрять через конструктор: `TelegramBot(bot=..., news=..., weather_factory=...)`.
  Без `BOT_TOKEN` бот отключается (`self.bot is None`), приложение продолжает работать.
- Запуск — `run_bot()` в daemon-потоке из `lifespan` в `main.py`; остановка — `stop_bot()` при завершении.
- Данные брать из `self.weather_factory` / `self.news` и `config.City`, логику заново не дублировать.
- Тексты и клавиатуры — на русском; клавиатуры собирать в статических методах `create_*_markup`.
- Ошибки внешних API ловить и отвечать пользователю понятным сообщением, логировать причину.
- Секреты — только через `config.settings`; в код/логи токен не писать.

При добавлении команды: новый `@self.bot.message_handler` в `register_handlers()`
и, если нужно, кнопка в `create_main_markup()`.
