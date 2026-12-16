import json
import logging
import os
import sys
from datetime import datetime, timezone

from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import (
    OTLPMetricExporter,
)
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.propagate import set_global_textmap
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import (
    PeriodicExportingMetricReader,
)
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace.propagation.tracecontext import (
    TraceContextTextMapPropagator,
)

_initialized = False


class OTelTraceContextFilter(logging.Filter):
    """Add OpenTelemetry trace context to log records."""

    def filter(self, record):
        context = trace.get_current_span().get_span_context()

        if context.is_valid:
            record.trace_id = f"{context.trace_id:032x}"
            record.span_id = f"{context.span_id:016x}"
        else:
            record.trace_id = "0" * 32
            record.span_id = "0" * 16

        return True


class JSONFormatter(logging.Formatter):
    """Serialize application logs as JSON."""

    def __init__(self, service_name):
        super().__init__()
        self.service_name = service_name

    def format(self, record):
        payload = {
            "timestamp": datetime.fromtimestamp(
                record.created,
                tz=timezone.utc,
            ).isoformat(),
            "level": record.levelname,
            "service": self.service_name,
            "logger": record.name,
            "message": record.getMessage(),
            "trace_id": getattr(
                record,
                "trace_id",
                "0" * 32,
            ),
            "span_id": getattr(
                record,
                "span_id",
                "0" * 16,
            ),
        }

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(
            payload,
            ensure_ascii=False,
        )


def configure_logging(service_name):
    handler = logging.StreamHandler(sys.stdout)

    handler.setFormatter(JSONFormatter(service_name))

    handler.addFilter(OTelTraceContextFilter())

    root_logger = logging.getLogger()

    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    root_logger.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())


def init_telemetry(service_name):
    global _initialized

    if _initialized:
        return

    configure_logging(service_name)

    resource = Resource.create(
        {
            "service.name": service_name,
            "service.version": "6.0.0",
        }
    )

    endpoint = os.getenv(
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "http://otel-collector:4317",
    )

    tracer_provider = TracerProvider(
        resource=resource,
    )

    trace_exporter = OTLPSpanExporter(
        endpoint=endpoint,
        insecure=True,
        timeout=5,
    )

    tracer_provider.add_span_processor(BatchSpanProcessor(trace_exporter))

    trace.set_tracer_provider(tracer_provider)

    metric_exporter = OTLPMetricExporter(
        endpoint=endpoint,
        insecure=True,
        timeout=5,
    )

    metric_reader = PeriodicExportingMetricReader(
        metric_exporter,
        export_interval_millis=5000,
    )

    meter_provider = MeterProvider(
        resource=resource,
        metric_readers=[metric_reader],
    )

    metrics.set_meter_provider(meter_provider)

    set_global_textmap(TraceContextTextMapPropagator())

    _initialized = True

    logging.getLogger(__name__).info("OpenTelemetry initialized")
