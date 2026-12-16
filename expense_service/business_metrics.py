from opentelemetry import metrics

meter = metrics.get_meter("expense-service.business")

records_created = meter.create_counter(
    name="expense_records_created",
    description="Total number of successfully created expense records",
    unit="1",
)

record_amount = meter.create_histogram(
    name="expense_record_amount",
    description="Distribution of successfully recorded expense amounts",
    unit="1",
)


def record_expense_created(amount, currency_code):
    attributes = {
        "currency": currency_code,
    }

    records_created.add(
        1,
        attributes,
    )

    record_amount.record(
        float(amount),
        attributes,
    )
