import requests

from core.config import REQUEST_TIMEOUT
from core.errors import ServiceError, DataFormatError


def get_json(url, params):
    try:
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.Timeout:
        raise ServiceError("Час очікування відповіді сервісу вичерпано")
    except requests.ConnectionError:
        raise ServiceError("Не вдалося з'єднатися із сервісом (перевірте інтернет)")
    except requests.HTTPError as error:
        code = error.response.status_code if error.response is not None else "?"
        raise ServiceError(f"Сервіс повернув HTTP-помилку {code}")
    except requests.RequestException:
        raise ServiceError("Помилка під час виконання HTTP-запиту")
    except ValueError:
        raise DataFormatError("Відповідь сервісу не є коректним JSON")