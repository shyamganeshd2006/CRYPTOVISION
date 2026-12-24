import time

import httpx

RETRY_STATUS = {429, 500, 502, 503, 504}
_client = httpx.Client(timeout=10)


class ApiError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code


def get_json(url, params=None, headers=None, client=None, retries=3, sleep=time.sleep):
    client = client or _client
    error = ApiError("Request failed")

    for attempt in range(retries + 1):
        wait = 2 ** attempt  # 1s, 2s, 4s
        try:
            response = client.get(url, params=params, headers=headers)
        except httpx.TransportError as exc:
            error = ApiError(f"Network error: {type(exc).__name__}")
        else:
            if response.status_code == 200:
                try:
                    return response.json()
                except ValueError:
                    raise ApiError("Response was not valid JSON")
            error = ApiError(f"HTTP {response.status_code}", response.status_code)
            if response.status_code not in RETRY_STATUS:
                raise error
            retry_after = response.headers.get("retry-after", "")
            if retry_after.isdigit():
                wait = int(retry_after)

        if attempt == retries or wait > 10:  # don't keep the user waiting
            break
        sleep(wait)

    raise error