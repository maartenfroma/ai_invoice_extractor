import logging
import requests
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# CurrencyConverter class for handling currency conversion and exchange rates with caching.

class CurrencyConverter:

    # Base URL for the exchange rate API
    BASE_URL = "https://api.exchangerate-api.com/v4/latest"

    # Initialize the cache and cache expiry time for storing exchange rates
    # The cache stores exchange rates for each base currency and expires after 1 hour   
    def __init__(self):
        self._cache = {}
        self._cache_expiry = timedelta(hours=1)

    # Method to fetch exchange rates for a given base currency, with caching
    # Returns a dictionary of exchange rates for the base currency
    def _get_rates(self, from_currency: str) -> dict:
        """
        Haalt wisselkoersen op en cachet deze 1 uur.
        """

        from_currency = from_currency.upper()

        cache_item = self._cache.get(from_currency)

        if cache_item:

            timestamp = cache_item["timestamp"]

            if datetime.now() - timestamp < self._cache_expiry:
                return cache_item["rates"]

        url = f"{self.BASE_URL}/{from_currency}"

        try:
            response = requests.get(
                url,
                timeout=10
            )

            response.raise_for_status()

            data = response.json()

            if "rates" not in data:
                raise ValueError(
                    "Geen wisselkoersen ontvangen van API"
                )

            rates = data["rates"]

            self._cache[from_currency] = {
                "timestamp": datetime.now(),
                "rates": rates
            }

            return rates

        except requests.Timeout:
            logger.error("Timeout bij ophalen wisselkoersen")
            raise RuntimeError(
                "Timeout bij ophalen wisselkoersen"
            )

        except requests.RequestException as e:
            logger.error(
                f"API fout bij ophalen wisselkoersen: {e}"
            )
            raise RuntimeError(
                f"API fout: {e}"
            )

    # Method to convert an amount from one currency to another using the exchange rates
    # Returns the converted amount rounded to 2 decimal places
    def convert(
        self,
        amount: float,
        from_currency: str,
        to_currency: str
    ) -> float:

        if amount is None:
            raise ValueError(
                "Bedrag mag niet leeg zijn"
            )

        if amount < 0:
            raise ValueError(
                "Bedrag mag niet negatief zijn"
            )

        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        if from_currency == to_currency:
            return round(amount, 2)

        rates = self._get_rates(from_currency)

        if to_currency not in rates:
            raise ValueError(
                f"Valuta '{to_currency}' wordt niet ondersteund"
            )

        rate = rates[to_currency]

        converted_amount = amount * rate

        logger.info(
            f"Valuta conversie: "
            f"{amount} {from_currency} -> "
            f"{converted_amount:.2f} {to_currency}"
        )

        return round(converted_amount, 2)

    def get_rate(
        self,
        from_currency: str,
        to_currency: str
    ) -> float:

        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        if from_currency == to_currency:
            return 1.0

        rates = self._get_rates(from_currency)

        if to_currency not in rates:
            raise ValueError(
                f"Valuta '{to_currency}' wordt niet ondersteund"
            )

        return round(rates[to_currency], 6)