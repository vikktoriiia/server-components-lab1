import json
import os
import secrets
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from time import monotonic, sleep

import pytest

COLLECTOR_URL = os.getenv(
    "TEST_COLLECTOR_URL",
    "http://127.0.0.1:13133",
)

JAEGER_URL = os.getenv(
    "TEST_JAEGER_URL",
    "http://127.0.0.1:16686",
)

PROMETHEUS_URL = os.getenv(
    "TEST_PROMETHEUS_URL",
    "http://127.0.0.1:9090",
)

GRAFANA_URL = os.getenv(
    "TEST_GRAFANA_URL",
    "http://127.0.0.1:3000",
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def get_json(url):
    with urllib.request.urlopen(
        url,
        timeout=10,
    ) as response:
        assert response.status == 200
        return json.loads(response.read())


def prometheus_query(expression):
    query = urllib.parse.urlencode({"query": expression})

    result = get_json(f"{PROMETHEUS_URL}/api/v1/query?{query}")

    assert result["status"] == "success"

    return result["data"]["result"]


def metric_value(expression):
    result = prometheus_query(expression)

    if not result:
        return 0.0

    return float(result[0]["value"][1])


def eventually(condition, timeout=60, interval=2):
    deadline = monotonic() + timeout

    while monotonic() < deadline:
        result = condition()

        if result:
            return result

        sleep(interval)

    pytest.fail(f"Expected telemetry was not available within {timeout} seconds")


@pytest.fixture(scope="module")
def observed_record(
    api,
    expense_url,
    test_user,
    test_category,
):
    trace_id = secrets.token_hex(16)
    parent_id = secrets.token_hex(8)

    payload = {
        "user_id": test_user["id"],
        "category_id": test_category["id"],
        "amount": 123.45,
    }

    counter_query = 'sum(expense_records_created_total{currency="UAH"})'

    histogram_query = 'sum(expense_record_amount_count{currency="UAH"})'

    previous_counter = metric_value(counter_query)
    previous_histogram = metric_value(histogram_query)

    request = urllib.request.Request(
        f"{expense_url}/record",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": (f"Bearer {test_user['token']}"),
            "traceparent": (f"00-{trace_id}-{parent_id}-01"),
        },
    )

    with urllib.request.urlopen(
        request,
        timeout=15,
    ) as response:
        assert response.status == 201
        record = json.loads(response.read())

    try:
        yield {
            "id": record["id"],
            "trace_id": trace_id,
            "previous_counter": previous_counter,
            "previous_histogram": previous_histogram,
        }

    finally:
        api(
            expense_url,
            f"/record/{record['id']}",
            method="DELETE",
            token=test_user["token"],
        )


def test_collector_availability():
    result = get_json(f"{COLLECTOR_URL}/")

    assert result["status"] == "Server available"


def test_jaeger_availability():
    result = get_json(f"{JAEGER_URL}/api/services")

    assert isinstance(result["data"], list)


def test_prometheus_availability():
    with urllib.request.urlopen(
        f"{PROMETHEUS_URL}/-/ready",
        timeout=10,
    ) as response:
        assert response.status == 200

        assert b"Prometheus Server is Ready" in (response.read())


def test_grafana_availability():
    result = get_json(f"{GRAFANA_URL}/api/health")

    assert result["database"] == "ok"


def test_prometheus_targets():
    def targets_are_up():
        result = get_json(f"{PROMETHEUS_URL}/api/v1/targets")

        targets = {
            item["labels"]["job"]: item["health"]
            for item in result["data"]["activeTargets"]
        }

        return (
            targets.get("prometheus") == "up" and targets.get("otel-collector") == "up"
        )

    assert eventually(targets_are_up)


def test_http_request_counter(
    api,
    expense_url,
    test_user,
):
    expression = (
        "sum(app_http_requests_total"
        '{service="expense-service",'
        'route="/record",method="GET",status_code="200"})'
    )

    previous_value = metric_value(expression)

    for _ in range(3):
        status, _ = api(
            expense_url,
            f"/record?user_id={test_user['id']}",
            token=test_user["token"],
        )

        assert status == 200

    assert eventually(lambda: metric_value(expression) >= previous_value + 3)


def test_http_duration_histogram(observed_record):
    expression = "sum by (service) (app_http_request_duration_seconds_count)"

    def histogram_is_available():
        result = prometheus_query(expression)

        services = {
            item["metric"]["service"] for item in result if float(item["value"][1]) > 0
        }

        return {
            "expense-service",
            "user-service",
        }.issubset(services)

    assert eventually(histogram_is_available)


def test_business_counter(observed_record):
    expression = 'sum(expense_records_created_total{currency="UAH"})'

    assert eventually(
        lambda: metric_value(expression) >= observed_record["previous_counter"] + 1
    )


def test_business_histogram(observed_record):
    expression = 'sum(expense_record_amount_count{currency="UAH"})'

    assert eventually(
        lambda: metric_value(expression) >= observed_record["previous_histogram"] + 1
    )

    assert metric_value('sum(expense_record_amount_sum{currency="UAH"})') >= 123.45


def test_distributed_tracing(observed_record):
    trace_id = observed_record["trace_id"]

    def find_trace():
        try:
            result = get_json(f"{JAEGER_URL}/api/traces/{trace_id}")

        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return False

            raise

        for trace in result.get("data", []):
            services = {
                process["serviceName"] for process in trace["processes"].values()
            }

            operations = {span["operationName"] for span in trace["spans"]}

            if (
                {"expense-service", "user-service"}.issubset(services)
                and "POST /record" in operations
                and "expense.create_record" in operations
                and "/auth.AuthService/GetUser" in operations
                and "/auth.AuthService/ValidateToken" in operations
            ):
                return trace

        return False

    trace = eventually(find_trace)

    assert trace["traceID"] == trace_id

    assert all(span["traceID"] == trace_id for span in trace["spans"])


def test_json_log_correlation(observed_record):
    trace_id = observed_record["trace_id"]

    for service in (
        "expense-service",
        "user-service",
    ):
        result = subprocess.run(
            [
                "docker",
                "compose",
                "logs",
                "--no-color",
                "--no-log-prefix",
                service,
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
            timeout=30,
        )

        matching_logs = []

        for line in result.stdout.splitlines():
            try:
                entry = json.loads(line)

            except json.JSONDecodeError:
                continue

            if (
                isinstance(entry, dict)
                and entry.get("trace_id") == trace_id
                and entry.get("service") == service
            ):
                matching_logs.append(entry)

        assert matching_logs, f"No correlated logs found for {service}"

        assert any(
            len(entry.get("span_id", "")) == 16 and entry["span_id"] != "0" * 16
            for entry in matching_logs
        )


def test_dashboard_configuration():
    path = (
        PROJECT_ROOT
        / "monitoring"
        / "grafana"
        / "dashboards"
        / "expense_dashboard.json"
    )

    dashboard = json.loads(path.read_text(encoding="utf-8"))

    assert dashboard["id"] is None

    assert dashboard["uid"] == ("expense-observability")

    assert dashboard["title"] == ("Expense Tracker - Observability")

    assert len(dashboard["panels"]) == 12

    assert all(
        panel["datasource"]["uid"] == "prometheus" for panel in dashboard["panels"]
    )

    assert all(
        target.get("expr")
        for panel in dashboard["panels"]
        for target in panel["targets"]
    )
