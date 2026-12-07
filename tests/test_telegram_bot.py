from types import SimpleNamespace

from config import City
from telegram_bot.telegram_bot import TelegramBot


class StubNews:
    def __init__(self, rates):
        self.rates = rates

    def get_currency_rates(self, currencies):
        if isinstance(self.rates, Exception):
            raise self.rates
        return self.rates


def make_bot(fake_bot, news):
    return TelegramBot(
        bot=fake_bot,
        news=news,
        weather_factory=lambda city: None,
    )


def make_message(text):
    return SimpleNamespace(
        text=text,
        chat=SimpleNamespace(id=1),
        from_user=SimpleNamespace(first_name="Тест"),
    )


def dispatch(fake_bot, text):
    """Вызывает первый хэндлер, чей фильтр совпал с текстом."""
    message = make_message(text)
    for predicate, handler in fake_bot.handlers:
        if predicate is not None and predicate(message):
            handler(message)
            return
    raise AssertionError(f"Хэндлер для {text!r} не найден")


def button_texts(markup):
    return [
        button["text"]
        for row in markup.to_dict()["keyboard"]
        for button in row
    ]


def test_main_markup_has_expected_buttons():
    assert button_texts(TelegramBot.create_main_markup()) == [
        "Показать погоду",
        "Получить новости",
    ]


def test_city_markup_contains_all_cities():
    assert button_texts(TelegramBot.create_city_markup()) == City.choices_ru()


def test_back_to_main_markup():
    assert button_texts(TelegramBot.create_back_to_main_markup()) == [
        "Главная страница"
    ]


def test_bot_is_disabled_without_token(monkeypatch):
    monkeypatch.setattr("telegram_bot.telegram_bot.settings.BOT_TOKEN", None)

    bot = TelegramBot()

    assert bot.bot is None
    bot.run_bot()
    bot.stop_bot()


def test_news_handler_sends_rates(fake_bot):
    make_bot(fake_bot, StubNews({"USD": "90.123", "EUR": 100}))

    dispatch(fake_bot, "Получить новости")

    assert "Курс доллара -> 90.12 рублей." in fake_bot.sent_messages[0]
    assert "Курс евро -> 100.0 рублей." in fake_bot.sent_messages[0]


def test_news_handler_reports_unavailable_rates(fake_bot):
    make_bot(fake_bot, StubNews(RuntimeError("нет сети")))

    dispatch(fake_bot, "Получить новости")

    assert "Не удалось получить курсы валют" in fake_bot.sent_messages[0]
    assert any("главную" in text for text in fake_bot.sent_messages)


class PollingStub:
    def __init__(self, failures):
        self.failures = failures
        self.calls = 0
        self.stopped = False

    def message_handler(self, *args, **kwargs):
        return lambda func: func

    def polling(self, none_stop=True):
        self.calls += 1
        if self.calls <= self.failures:
            raise ConnectionError("Network is unreachable")

    def stop_bot(self):
        self.stopped = True


def test_run_bot_retries_after_network_error(monkeypatch):
    monkeypatch.setattr(TelegramBot, "RETRY_DELAY_SECONDS", 0)
    stub = PollingStub(failures=2)
    bot = TelegramBot(bot=stub, news=StubNews({}), weather_factory=lambda city: None)

    bot.run_bot()

    assert stub.calls == 3


def test_run_bot_does_nothing_after_stop():
    stub = PollingStub(failures=0)
    bot = TelegramBot(bot=stub, news=StubNews({}), weather_factory=lambda city: None)

    bot.stop_bot()
    bot.run_bot()

    assert stub.calls == 0
    assert stub.stopped is True
