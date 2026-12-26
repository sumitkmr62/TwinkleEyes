from twinkleeyes.ingestion.api_client import get_json


def extract_employee_records(response: dict) -> list[dict]:
    """Extract employee records from a simplified OData-style response."""
    if not isinstance(response, dict):
        raise ValueError("Response must be dictionary.")

    d_object = response.get("d")
    if not isinstance(d_object, dict):
        raise ValueError("Response must contain a 'd' object")

    results = d_object.get("results")
    if not isinstance(results, list):
        raise ValueError("Response 'd' object must contain a 'results' list.")

    for index, item in enumerate(results):
        if not isinstance(item, dict):
            raise ValueError(
                f"Employee record at index {index} must be a dictionary"
                f" got {type(item).__name__}."
            )

    return results


def fetch_employee_records(
    url: str,
    params: dict | None = None,
    headers: dict | None = None,
    timeout: float = 30.0,
) -> list[dict]:
    """Fetch all employee records across paginated OData-style responses."""
    all_records: list[dict] = []
    visited_urls: set[str] = set()
    next_url: str | None = url
    current_params = params

    while next_url is not None:
        if next_url in visited_urls:
            raise ValueError(f"Pagination cycle detected for URL: {next_url!r}.")
        visited_urls.add(next_url)

        response = get_json(
            url=next_url, params=current_params, headers=headers, timeout=timeout
        )
        page_records = extract_employee_records(response)
        all_records.extend(page_records)
        raw_next_url = response["d"].get("__next")

        if raw_next_url is None:
            next_url = None
        elif not isinstance(raw_next_url, str) or not raw_next_url.strip():
            raise ValueError(
                f"Invalid pagination url in 'd.__next': {raw_next_url!r}. "
                f"Expected a non-empty string or None."
            )
        else:
            next_url = raw_next_url.strip()

        current_params = None  # Subsequent next url already include pagination params

    return all_records
