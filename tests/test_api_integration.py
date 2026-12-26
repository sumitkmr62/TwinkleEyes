import json
import pytest
import threading

from urllib.parse import parse_qs, urlparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from twinkleeyes.ingestion.successfactors_adapter import fetch_employee_records


class _MockEmployeeHandler(BaseHTTPRequestHandler):
    """Server a simulated OData-style employee payload over local HTTP."""

    def do_GET(self):
        parsed_url = urlparse(self.path)
        query_params = parse_qs(parsed_url.query)

        if parsed_url.path != "/employees":
            self.send_response(404)
            self.end_headers()
            return

        host, port = self.server.server_address
        page = query_params.get("page", [None])[0]

        if page is None:
            payload = {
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
                            "DOJ": "2023-10-08",
                            "DOL": "",
                            "Emp_Status": "Active",
                            "Branch_Code": "ST002",
                        },
                    ],
                    "__next": f"http://{host}:{port}/employees?page=2",
                }
            }
        elif page == "2":
            payload = {
                "d": {
                    "results": [
                        {
                            "Emp_Code": "E1003",
                            "Emp_Full_Name": "Rohan Verma",
                            "DOJ": "2022-01-22",
                            "DOL": "",
                            "Emp_Status": "Active",
                            "Branch_Code": "ST001",
                        },
                        {
                            "Emp_Code": "E1004",
                            "Emp_Full_Name": "Priya Nair",
                            "DOJ": "2022-11-05",
                            "DOL": "",
                            "Emp_Status": "Active",
                            "Branch_Code": "ST003",
                        },
                    ]
                }
            }
        else:
            self.send_response(404)
            self.end_headers()
            return

        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        """Silence HTTP request logs during test runs."""
        pass


@pytest.fixture
def mock_employee_server():
    """Start a local HTTP server on an OS-assigned free port and stop it after the test."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), _MockEmployeeHandler)
    host, port = server.server_address
    base_url = f"http://{host}:{port}"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        yield base_url
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_fetch_employee_records_pagination_local_http_integration(mock_employee_server):

    # Arrange:
    url = f"{mock_employee_server}/employees"

    # Act: follow real HTTP __next from /employees -> /employees?page=2
    records = fetch_employee_records(url)

    # Assert:
    assert len(records) == 4
    assert [r["Emp_Code"] for r in records] == ["E1001", "E1002", "E1003", "E1004"]
