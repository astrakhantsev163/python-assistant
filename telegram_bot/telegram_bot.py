import logging
import threading

import telebot
from telebot.types import ReplyKeyboardRemove

from config import City, settings
from helpers.news import News
from helpers.weather import Weather


class TelegramBot:
    """Telegram-бот «Личный ассистент» на pyTelegramBotAPI."""

    RETRY_DELAY_SECONDS = 30

    def __init__(self, bot=None, news=None, weather_factory=Weather):
        """Принимает готового бота и сервисы; без BOT_TOKEN бот отключается."""
        self.bot = bot if bot is not None else self._create_bot()
        self._stopping = threading.Event()
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        self.news = news or News()
        self.weather_factory = weather_factory
        if self.bot is not None:
            self.register_handlers()
            self.logger.info("Телеграм бот запущен")
        else:
            self.logger.warning("BOT_TOKEN не задан — Telegram-бот отключён")

    @staticmethod
    def _create_bot():
        """Создаёт TeleBot по BOT_TOKEN или возвращает None."""
        if not settings.BOT_TOKEN:
            return None
        return telebot.TeleBot(settings.BOT_TOKEN)

    @staticmethod
    def create_main_markup():
        """Клавиатура главного меню."""
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(telebot.types.KeyboardButton("Показать погоду"))
        markup.add(telebot.types.KeyboardButton("Получить новости"))
        return markup

    @staticmethod
    def create_city_markup():
        """Клавиатура выбора города."""
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        city_buttons = [
            telebot.types.KeyboardButton(city) for city in City.choices_ru()
        ]
        markup.add(*city_buttons)
        return markup

    @staticmethod
    def create_back_to_main_markup():
        """Кнопка возврата в главное меню."""
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(telebot.types.KeyboardButton("Главная страница"))
        return markup

    def register_handlers(self):
        """Регистрирует хэндлеры команд и кнопок."""
        @self.bot.message_handler(commands=["start"])
        def send_welcome(message):
            """Приветствие по команде /start."""
            user_name = message.from_user.first_name
            self.logger.info(f"Боту дали команду /start - {user_name}")
            markup = self.create_main_markup()
            welcome_message = (
                f"Привет, {user_name}! Я — ваш личный ассистент!\n\n"
                "Я буду вам помогать в ваших делах!\n"
                "Ниже можете выбрать чем я могу вам помочь!\n\n"
                "Можно мной полюбоваться тут: https://python-assistant.onrender.com/"
            )
            self.bot.send_message(message.chat.id, welcome_message, reply_markup=markup)

        @self.bot.message_handler(
            func=lambda message: message.text == "Показать погоду"
        )
        def choose_city(message):
            """Показывает клавиатуру выбора города."""
            self.logger.info("Бота попросили показать погоду")
            markup = self.create_city_markup()
            self.bot.send_message(
                message.chat.id, "Выберите город из списка:", reply_markup=markup
            )

        @self.bot.message_handler(
            func=lambda message: message.text in City.choices_ru()
        )
        def get_weather(message):
            """Отправляет прогноз для выбранного города."""
            city = message.text.strip()
            try:
                city_en = City.get_en_name_by_ru(city)
                weather = self.weather_factory(city_en)
                (
                    day_of_week,
                    time,
                    temperature,
                    weather_type,
                ) = weather.get_weather_for_21_hours()
                weather_data = list(zip(day_of_week, time, temperature, weather_type))
                message_with_weather = "\n".join(
                    [
                        f"Время: {time}\nТемпература: {temperature}°C\nПогода: {weather_type}\n"
                        for _, time, temperature, weather_type in weather_data[:2]
                    ]
                )
                self.bot.send_message(message.chat.id, message_with_weather)
                self.logger.info(f"Бот отправил прогноз погоды. {city}")
            except Exception as e:
                self.bot.send_message(
                    message.chat.id,
                    "Не удалось получить данные о погоде. Попробуйте позже.",
                )
                self.logger.error(f"Бот не смог отправить погоду: {e}")
            finally:
                markup = self.create_back_to_main_markup()
                message_next = (
                    "Можно посмотреть погоду в другом городе или вернуться назад"
                )
                self.bot.send_message(
                    message.chat.id, message_next, reply_markup=markup
                )

        @self.bot.message_handler(
            func=lambda message: message.text == "Главная страница"
        )
        def back_to_main(message):
            """Возвращает в главное меню."""
            self.logger.info("Бота попросили вернуться на главную")
            send_welcome(message)

        # @self.bot.message_handler(func=lambda message: message.text == "Получить новости")
        # def get_time_for_send_news(message):
        #     self.logger.info("Бота попросили запланировать отправку утренних новостей")
        #     markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        #     times = ["8:00", "8:30", "9:00", "9:30", "10:00", "10:30"]
        #     for time in times:
        #         markup.add(telebot.types.KeyboardButton(time))
        #     self.bot.send_message(message.chat.id, "Выберите удобное для вас время", reply_markup=markup)

        @self.bot.message_handler(
            func=lambda message: message.text == "Получить новости"
        )
        def send_news(message):
            """Отправляет курсы USD/EUR."""
            user_name = message.from_user.first_name
            self.logger.info(f"У бота запросили новости - {user_name}")
            try:
                exchange_rate = self.news.get_currency_rates(["USD", "EUR"])
                message_with_news = (
                    f"Курс доллара -> {round(float(exchange_rate['USD']), 2)} рублей.\n"
                    f"Курс евро -> {round(float(exchange_rate['EUR']), 2)} рублей.\n"
                )
                self.bot.send_message(message.chat.id, message_with_news)
            except Exception as e:
                self.bot.send_message(
                    message.chat.id,
                    "Не удалось получить курсы валют. Попробуйте позже.",
                )
                self.logger.error(f"Бот не смог отправить курсы валют: {e}")
            finally:
                markup = self.create_back_to_main_markup()
                self.bot.send_message(
                    message.chat.id, "Можно вернуться на главную", reply_markup=markup
                )

        @self.bot.message_handler(commands=["stop"])
        def send_bye_message(message):
            """Прощается по /stop и убирает клавиатуру."""
            user_name = message.from_user.first_name
            self.logger.info(f"Боту дали команду /stop - {user_name}")
            welcome_message = (
                f"{user_name}, надеюсь я был вам полезен!\n"
                "Если я вам снова понадоблюсь, то отправьте мне команду: /start\n\n"
                "До свидания!"
            )
            self.bot.send_message(
                message.chat.id, welcome_message, reply_markup=ReplyKeyboardRemove()
            )

    def run_bot(self):
        """Запускает polling и повторяет попытку после сетевой ошибки."""
        if self.bot is None:
            return
        while not self._stopping.is_set():
            try:
                self.bot.polling(none_stop=True)
                return
            except Exception as error:
                self.logger.error(f"Бот остановлен ошибкой: {error}")
                self._stopping.wait(self.RETRY_DELAY_SECONDS)

    def stop_bot(self):
        """Останавливает бота, если он создан."""
        self._stopping.set()
        if self.bot is not None:
            self.bot.stop_bot()
