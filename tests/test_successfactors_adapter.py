import pytest
from unittest.mock import call, patch

from twinkleeyes.ingestion.successfactors_adapter import extract_employee_records
from twinkleeyes.ingestion.successfactors_adapter import fetch_employee_records


def test_extract_employee_records_success():
    # Arrange:
    response = {
        "d": {
            "results": [
                {
                    "Emp_Code": "E1001",
                    "Emp_Full_Name": "Aarav Sharma",
                    "DOJ": "2024-01-01",
                    "DOL": "",
                    "Emp_Status": "Active",
                    "Branch_Code": "ST001",
                },
                {
                    "Emp_Code": "E1002",
                    "Emp_Full_Name": "Meera Kapoor",
                    "DOJ": "2025-01-01",
                    "DOL": "",
                    "Emp_Status": "Active",
                    "Branch_Code": "ST002",
                },
            ]
        }
    }
    # Act:
    records = extract_employee_records(response)
    assert records == response["d"]["results"]


def test_extract_employee_records_empty_results():

    # Arrange:
    response = {"d": {"results": []}}

    # Act:
    records = extract_employee_records(response)

    # Assert:
    assert records == response["d"]["results"]
    assert records == []


def test_extract_employee_records_missing_d():

    # Arrange:
    response = {"results": []}

    # Act & Assert:
    with pytest.raises(ValueError, match="'d' object"):
        extract_employee_records(response)


def test_extract_employee_records_missing_result():

    # Arrange:
    response = {"d": {}}

    # Act & Assert:
    with pytest.raises(ValueError, match="'results' list"):
        extract_employee_records(response)


def test_extract_employee_records_results_not_list():

    # Arrange:
    response = {"d": {"results": {"Emp_Code": "E1001"}}}

    # Act & Assert
    with pytest.raises(ValueError, match="'results' list"):
        extract_employee_records(response)


def test_extract_employee_records_contains_non_dict_record():

    # Arrange:
    response = {"d": {"results": [{"Emp_Code": "E1001"}, "not-a-dict"]}}

    # Act & Assert
    with pytest.raises(ValueError, match="index 1"):
        extract_employee_records(response)


def test_fetch_employee_records_single_page():
    # Arrange:
    url = "https://mock-api.example.com/employees"
    params = {"$top": 100}
    headers = {"Accept": "application/json"}

    page_response = {"d": {"results": [{"Emp_Code": "E1001"}, {"Emp_Code": "E1002"}]}}

    with patch(
        target="twinkleeyes.ingestion.successfactors_adapter.get_json",
        return_value=page_response,
    ) as mock_get_json:
        records = fetch_employee_records(
            url=url, params=params, headers=headers, timeout=30.0
        )

    # Assert:
    assert records == [{"Emp_Code": "E1001"}, {"Emp_Code": "E1002"}]
    mock_get_json.assert_called_once_with(
        url=url, params=params, headers=headers, timeout=30.0
    )


def test_fetch_employee_records_multiple_pages():

    # Arrange:
    initial_url = "https://mock-api-example.com/employees"
    next_url = "https://mock-api-example.com/employees$skiptoken=2"
    params = {"$top": 2}
    headers = {"Accept": "application/json"}
    timeout = 30.0

    page_1_response = {
        "d": {
            "results": [{"Emp_Code": "E1001"}, {"Emp_Code": "E1002"}],
            "__next": next_url,
        }
    }
    page_2_response = {"d": {"results": [{"Emp_Code": "E1003"}, {"Emp_Code": "E1004"}]}}
    with patch(
        target="twinkleeyes.ingestion.successfactors_adapter.get_json",
        side_effect=[page_1_response, page_2_response],
    ) as mock_get_json:
        # Act
        records = fetch_employee_records(
            url=initial_url, params=params, headers=headers, timeout=timeout
        )

    # Assert:
    assert records == [
        {"Emp_Code": "E1001"},
        {"Emp_Code": "E1002"},
        {"Emp_Code": "E1003"},
        {"Emp_Code": "E1004"},
    ]
    assert mock_get_json.call_count == 2
    assert mock_get_json.call_args_list == [
        call(url=initial_url, params=params, headers=headers, timeout=timeout),
        call(url=next_url, params=None, headers=headers, timeout=timeout),
    ]


def test_fetch_employee_records_multiple_pages_no_url():

    # Arrange:
    initial_url = "https://mock-api-example.com/employees"
    params = {"$top": 2}
    headers = {"Accept": "application/json"}
    timeout = 30.0

    page_1_response = {
        "d": {"results": [{"Emp_Code": "E1001"}, {"Emp_Code": "E1002"}], "__next": ""}
    }

    with patch(
        target="twinkleeyes.ingestion.successfactors_adapter.get_json",
        side_effect=page_1_response,
    ) as mock_get_json:

        with pytest.raises(ValueError):
            fetch_employee_records(
                url=initial_url, params=params, headers=headers, timeout=timeout
            )

    mock_get_json.assert_called_once_with(
        url=initial_url, params=params, headers=headers, timeout=timeout
    )


def test_fetch_employee_records_multiple_pages_int_url():

    # Arrange:
    initial_url = "https://mock-api-example.com/employees"
    params = {"$top": 2}
    headers = {"Accept": "application/json"}
    timeout = 30.0

    page_1_response = {
        "d": {"results": [{"Emp_Code": "E1001"}, {"Emp_Code": "E1002"}], "__next": 123}
    }

    with patch(
        target="twinkleeyes.ingestion.successfactors_adapter.get_json",
        side_effect=page_1_response,
    ) as mock_get_json:

        with pytest.raises(ValueError):
            fetch_employee_records(
                url=initial_url, params=params, headers=headers, timeout=timeout
            )

    mock_get_json.assert_called_once_with(
        url=initial_url, params=params, headers=headers, timeout=timeout
    )


def test_fetch_employee_records_repeated_next_url():

    # Arrange:
    initial_url = "https://mock-api-example.com/employees"
    url_b = "https://mock-api-example.com/employees?$skiptoken=2"

    page_1_response = {"d": {"results": [{"Emp_Code": "E1001"}], "__next": url_b}}
    page_2_response = {"d": {"results": [{"Emp_Code": "E1001"}], "__next": url_b}}

    with patch(
        target="twinkleeyes.ingestion.successfactors_adapter.get_json",
        side_effect=[page_1_response, page_2_response],
    ) as mock_get_json:
        with pytest.raises(ValueError, match="Pagination cycle detected"):
            fetch_employee_records(initial_url)

    assert mock_get_json.call_count == 2
    assert mock_get_json.call_args_list == [
        call(url=initial_url, params=None, headers=None, timeout=30.0),
        call(url=url_b, params=None, headers=None, timeout=30.0),
    ]
