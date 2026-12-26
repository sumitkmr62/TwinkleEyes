import pytest
import requests
from unittest.mock import Mock, patch
from twinkleeyes.ingestion.api_client import get_json


def test_get_json_success():
    # Arrange
    url = "https://api.example.com/employees"
    params = {"store_id": "S001"}
    headers = {"Accept": "application/json"}
    expected_payload = {"employees": [{"Emp_Code": "E1001"}]}

    mock_response = Mock()
    mock_response.json.return_value = expected_payload

    with patch(
        "twinkleeyes.ingestion.api_client.requests.get", return_value=mock_response
    ) as mock_get:
        # Act:
        result = get_json(url=url, params=params, headers=headers, timeout=15.0)

    # Assert:
    assert result == expected_payload
    mock_get.assert_called_once_with(url, params=params, headers=headers, timeout=15.0)
    mock_response.raise_for_status.assert_called_once_with()
    mock_response.json.assert_called_once_with()


def test_get_json_http_error():
    # Arrange:
    url = "https://api.example.com/employees"

    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "404 Client Error: Not Found"
    )

    with patch(
        "twinkleeyes.ingestion.api_client.requests.get", return_value=mock_response
    ) as mock_get:
        # Act and Assert
        with pytest.raises(requests.exceptions.HTTPError):
            get_json(url)

    mock_get.assert_called_once_with(url, params=None, headers=None, timeout=30.0)
    mock_response.raise_for_status.assert_called_once_with()
    mock_response.json.assert_not_called()


def test_get_json_connection_error():
    # Arrange:
    url = "https://api.example.com/employees"

    with patch(
        "twinkleeyes.ingestion.api_client.requests.get",
        side_effect=requests.exceptions.ConnectionError("Connection refused"),
    ) as mock_get:
        # Act and Assert
        with pytest.raises(requests.exceptions.ConnectionError):
            get_json(url)

        mock_get.assert_called_once_with(url, params=None, headers=None, timeout=30.0)
