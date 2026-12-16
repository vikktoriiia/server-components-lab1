from time import perf_counter

from flask import g, request
from opentelemetry import metrics


def register_http_metrics(app, service_name):
    meter = metrics.get_meter(service_name)

    request_counter = meter.create_counter(
        name="app_http_requests",
        description="Total number of HTTP requests",
        unit="1",
    )

    request_duration = meter.create_histogram(
        name="app_http_request_duration",
        description="HTTP request duration",
        unit="s",
    )

    error_counter = meter.create_counter(
        name="app_http_errors",
        description="Total number of HTTP error responses",
        unit="1",
    )

    @app.before_request
    def start_request_timer():
        if not request.path.startswith("/healthz/"):
            g.metrics_started_at = perf_counter()

    @app.after_request
    def record_request_metrics(response):
        started_at = getattr(
            g,
            "metrics_started_at",
            None,
        )

        if started_at is None:
            return response

        duration = perf_counter() - started_at

        attributes = {
            "service": service_name,
            "method": request.method,
            "route": (
                request.url_rule.rule if request.url_rule is not None else "unmatched"
            ),
            "status_code": response.status_code,
        }

        request_counter.add(
            1,
            attributes,
        )

        request_duration.record(
            duration,
            attributes,
        )

        if response.status_code >= 400:
            error_counter.add(
                1,
                attributes,
            )

        return response
