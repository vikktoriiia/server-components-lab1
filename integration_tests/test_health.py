def test_user_service_liveness(api, user_url):
    status, _ = api(
        user_url,
        "/healthz/live",
    )

    assert status == 200


def test_user_service_readiness(api, user_url):
    status, _ = api(
        user_url,
        "/healthz/ready",
    )

    assert status == 200


def test_expense_service_liveness(api, expense_url):
    status, _ = api(
        expense_url,
        "/healthz/live",
    )

    assert status == 200


def test_expense_service_readiness(api, expense_url):
    status, _ = api(
        expense_url,
        "/healthz/ready",
    )

    assert status == 200
