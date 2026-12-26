import requests


def get_json(
    url: str,
    params: dict | None = None,
    headers: dict | None = None,
    timeout: float = 30.0,
) -> dict:
    """Send a GET request and return the parsed JSON response."""
    response = requests.get(url, params=params, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response.json()
