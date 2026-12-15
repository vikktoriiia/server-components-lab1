import json
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from flask import current_app


class ExpenseServiceUnavailable(Exception):
    pass


def get_currency(currency_id=None):
    base_url = current_app.config["EXPENSE_SERVICE_URL"].rstrip("/")

    if currency_id is None:
        path = "/internal/currencies/default"
    else:
        path = f"/internal/currencies/{currency_id}"

    try:
        with urlopen(
            f"{base_url}{path}",
            timeout=5,
        ) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as exc:
        if exc.code == 404:
            return None

        raise ExpenseServiceUnavailable(
            "Expense Service returned an unexpected response"
        ) from exc

    except (URLError, TimeoutError, ValueError) as exc:
        raise ExpenseServiceUnavailable(
            "Expense Service is unavailable"
        ) from exc