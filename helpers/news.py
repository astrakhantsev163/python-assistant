import xml.etree.ElementTree as ET

import requests

from config import settings

REQUEST_TIMEOUT_SECONDS = 10


class News:
    """Курсы валют к рублю по данным ЦБ РФ."""

    def __init__(self, http_client=requests):
        self.http = http_client

    def get_currency_rates(self, currency: list[str]) -> dict[str, float]:
        """Возвращает курсы к рублю для переданных валют.

        :param currency: коды валют, например ["USD", "EUR"].
        :return: словарь {валюта: рублей за 1 единицу}.
        :raises ValueError: если сервис недоступен или валюта не найдена.
        """
        try:
            response = self.http.get(
                settings.CBR_RATES_URL, timeout=REQUEST_TIMEOUT_SECONDS
            )
            if response.status_code != 200:
                raise ValueError(f"Ошибка API: {response.status_code}")
            root = ET.fromstring(response.content)
        except (requests.RequestException, ET.ParseError, ValueError) as e:
            raise ValueError(
                f"Данные о курсе валют не были получены. Причина: {e}"
            ) from e

        rates = {}
        for valute in root.findall("Valute"):
            code = valute.findtext("CharCode")
            if code not in currency:
                continue
            nominal = int(valute.findtext("Nominal"))
            value = float(valute.findtext("Value").replace(",", "."))
            rates[code] = value / nominal

        missing = [code for code in currency if code not in rates]
        if missing:
            raise ValueError(f"ЦБ РФ не вернул курс для: {', '.join(missing)}")
        return rates


if __name__ == "__main__":
    news = News()
    print(news.get_currency_rates(["USD", "EUR"]))
