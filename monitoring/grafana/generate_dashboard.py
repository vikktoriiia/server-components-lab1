import json
from pathlib import Path

DATASOURCE = {
    "type": "prometheus",
    "uid": "prometheus",
}

panels = []


def add_panel(
    panel_id,
    title,
    panel_type,
    expression,
    x,
    y,
    width,
    height,
    unit="short",
    legend="",
    description="",
):
    panel = {
        "id": panel_id,
        "title": title,
        "description": description,
        "type": panel_type,
        "datasource": DATASOURCE,
        "gridPos": {
            "x": x,
            "y": y,
            "w": width,
            "h": height,
        },
        "targets": [
            {
                "refId": "A",
                "datasource": DATASOURCE,
                "expr": expression,
                "legendFormat": legend,
                "editorMode": "code",
                "range": panel_type == "timeseries",
                "instant": panel_type != "timeseries",
            }
        ],
        "fieldConfig": {
            "defaults": {
                "unit": unit,
                "color": {
                    "mode": "palette-classic",
                },
                "thresholds": {
                    "mode": "absolute",
                    "steps": [
                        {
                            "color": "green",
                            "value": None,
                        }
                    ],
                },
            },
            "overrides": [],
        },
        "options": {},
    }

    if panel_type == "stat":
        panel["options"] = {
            "reduceOptions": {
                "values": False,
                "calcs": ["lastNotNull"],
                "fields": "",
            },
            "orientation": "auto",
            "textMode": "auto",
            "colorMode": "value",
            "graphMode": "none",
            "justifyMode": "center",
        }

    elif panel_type == "timeseries":
        panel["fieldConfig"]["defaults"]["custom"] = {
            "drawStyle": "line",
            "lineInterpolation": "linear",
            "lineWidth": 2,
            "fillOpacity": 15,
            "showPoints": "auto",
            "spanNulls": False,
        }

        panel["options"] = {
            "legend": {
                "displayMode": "list",
                "placement": "bottom",
                "showLegend": True,
            },
            "tooltip": {
                "mode": "multi",
                "sort": "desc",
            },
        }

    elif panel_type == "bargauge":
        panel["options"] = {
            "orientation": "horizontal",
            "displayMode": "gradient",
            "showUnfilled": True,
            "reduceOptions": {
                "values": False,
                "calcs": ["lastNotNull"],
                "fields": "",
            },
        }

    panels.append(panel)


# Row 1: Overview

add_panel(
    1,
    "Monitoring Targets UP",
    "stat",
    'sum(up{job=~"prometheus|otel-collector"})',
    0,
    0,
    6,
    5,
    description="Number of available Prometheus scrape targets.",
)

panels[-1]["fieldConfig"]["defaults"]["color"] = {
    "mode": "thresholds",
}

panels[-1]["fieldConfig"]["defaults"]["thresholds"] = {
    "mode": "absolute",
    "steps": [
        {"color": "red", "value": None},
        {"color": "orange", "value": 1},
        {"color": "green", "value": 2},
    ],
}

add_panel(
    2,
    "Total HTTP Requests",
    "stat",
    "sum(app_http_requests_total)",
    6,
    0,
    6,
    5,
    description="Cumulative HTTP requests since service startup.",
)

add_panel(
    3,
    "Total HTTP Errors",
    "stat",
    "sum(app_http_errors_total) or vector(0)",
    12,
    0,
    6,
    5,
    description="Cumulative HTTP responses with status >= 400.",
)

add_panel(
    4,
    "Created Expense Records",
    "stat",
    "sum(expense_records_created_total) or vector(0)",
    18,
    0,
    6,
    5,
    description="Successfully committed expense creation operations.",
)


# Row 2: HTTP traffic

add_panel(
    5,
    "HTTP Request Rate",
    "timeseries",
    "sum by (service) (rate(app_http_requests_total[1m]))",
    0,
    5,
    12,
    8,
    unit="reqps",
    legend="{{service}}",
    description="HTTP requests per second by microservice.",
)

add_panel(
    6,
    "HTTP Error Rate",
    "timeseries",
    "sum by (service) (rate(app_http_errors_total[1m]))",
    12,
    5,
    12,
    8,
    unit="reqps",
    legend="{{service}}",
    description="HTTP error responses per second.",
)


# Row 3: HTTP latency

add_panel(
    7,
    "Average HTTP Latency",
    "timeseries",
    (
        "sum by (service) (app_http_request_duration_seconds_sum)"
        " / "
        "sum by (service) (app_http_request_duration_seconds_count)"
    ),
    0,
    13,
    12,
    8,
    unit="s",
    legend="{{service}}",
    description="Cumulative average HTTP request duration.",
)

add_panel(
    8,
    "P95 HTTP Latency",
    "timeseries",
    (
        "histogram_quantile(0.95, "
        "sum by (service, le) "
        "(rate(app_http_request_duration_seconds_bucket[5m])))"
    ),
    12,
    13,
    12,
    8,
    unit="s",
    legend="{{service}}",
    description="Estimated 95th percentile of HTTP request duration.",
)


# Row 4: HTTP status and business activity

add_panel(
    9,
    "Requests by HTTP Status",
    "bargauge",
    "sum by (service, status_code) (app_http_requests_total)",
    0,
    21,
    12,
    8,
    legend="{{service}} - {{status_code}}",
    description="Distribution of HTTP responses by status code.",
)

add_panel(
    10,
    "Created Records by Currency",
    "timeseries",
    "sum by (currency) (expense_records_created_total)",
    12,
    21,
    12,
    8,
    legend="{{currency}}",
    description="Cumulative successful expense creation operations.",
)


# Row 5: Expense business metrics

add_panel(
    11,
    "Recorded Expense Amount by Currency",
    "timeseries",
    "sum by (currency) (expense_record_amount_sum)",
    0,
    29,
    12,
    8,
    legend="{{currency}}",
    description="Cumulative recorded amounts grouped by currency.",
)

add_panel(
    12,
    "Average Expense Amount by Currency",
    "bargauge",
    (
        "sum by (currency) (expense_record_amount_sum)"
        " / "
        "sum by (currency) (expense_record_amount_count)"
    ),
    12,
    29,
    12,
    8,
    legend="{{currency}}",
    description="Average recorded amount without mixing currencies.",
)


dashboard = {
    "id": None,
    "uid": "expense-observability",
    "title": "Expense Tracker - Observability",
    "description": (
        "Laboratory work 6: OpenTelemetry, "
        "Prometheus and Grafana observability dashboard."
    ),
    "tags": [
        "expense-tracker",
        "opentelemetry",
        "microservices",
        "lab6",
    ],
    "timezone": "browser",
    "editable": True,
    "schemaVersion": 39,
    "version": 1,
    "refresh": "5s",
    "time": {
        "from": "now-1h",
        "to": "now",
    },
    "timepicker": {},
    "templating": {
        "list": [],
    },
    "annotations": {
        "list": [],
    },
    "links": [
        {
            "title": "Jaeger UI",
            "type": "link",
            "url": "http://127.0.0.1:16686",
            "targetBlank": True,
            "icon": "external link",
            "tooltip": "Open distributed tracing",
        },
        {
            "title": "Prometheus",
            "type": "link",
            "url": "http://127.0.0.1:9090",
            "targetBlank": True,
            "icon": "external link",
            "tooltip": "Open Prometheus",
        },
    ],
    "panels": panels,
}

output_path = Path(__file__).resolve().parent / "dashboards" / "expense_dashboard.json"

output_path.parent.mkdir(
    parents=True,
    exist_ok=True,
)

output_path.write_text(
    json.dumps(
        dashboard,
        ensure_ascii=False,
        indent=2,
    )
    + "\n",
    encoding="utf-8",
)

print(f"Dashboard generated: {output_path}")
print(f"Total panels: {len(panels)}")
