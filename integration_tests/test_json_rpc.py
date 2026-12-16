def create_record_request(
    test_user,
    test_category,
    amount,
    request_id,
):
    return {
        "jsonrpc": "2.0",
        "method": "create_record",
        "params": {
            "user_id": test_user["id"],
            "category_id": test_category["id"],
            "amount": amount,
        },
        "id": request_id,
    }


def test_single_request(
    api,
    expense_url,
    test_user,
    test_category,
):
    status, response = api(
        expense_url,
        "/rpc",
        method="POST",
        payload=create_record_request(
            test_user,
            test_category,
            150,
            1,
        ),
        token=test_user["token"],
    )

    assert status == 200
    assert response["jsonrpc"] == "2.0"
    assert response["id"] == 1
    assert response["result"]["status"] == "created"
    assert response["result"]["record_id"] > 0


def test_batch_request(
    api,
    expense_url,
    test_user,
    test_category,
):
    payload = [
        create_record_request(
            test_user,
            test_category,
            100,
            1,
        ),
        create_record_request(
            test_user,
            test_category,
            45.5,
            2,
        ),
    ]

    status, response = api(
        expense_url,
        "/rpc",
        method="POST",
        payload=payload,
        token=test_user["token"],
    )

    assert status == 200
    assert len(response) == 2

    responses = {item["id"]: item for item in response}

    assert responses[1]["result"]["status"] == "created"
    assert responses[2]["result"]["status"] == "created"

    assert responses[1]["result"]["record_id"] != responses[2]["result"]["record_id"]


def test_mixed_batch_request(
    api,
    expense_url,
    test_user,
    test_category,
):
    payload = [
        create_record_request(
            test_user,
            test_category,
            75,
            1,
        ),
        create_record_request(
            test_user,
            test_category,
            -50,
            2,
        ),
        {
            "jsonrpc": "2.0",
            "method": "unknown_method",
            "params": {},
            "id": 3,
        },
    ]

    status, response = api(
        expense_url,
        "/rpc",
        method="POST",
        payload=payload,
        token=test_user["token"],
    )

    assert status == 200
    assert len(response) == 3

    responses = {item["id"]: item for item in response}

    assert responses[1]["result"]["status"] == "created"
    assert responses[2]["error"]["code"] == -32602
    assert responses[3]["error"]["code"] == -32601


def test_unknown_method(api, expense_url, test_user):
    status, response = api(
        expense_url,
        "/rpc",
        method="POST",
        payload={
            "jsonrpc": "2.0",
            "method": "unknown_method",
            "id": 1,
        },
        token=test_user["token"],
    )

    assert status == 200
    assert response["error"]["code"] == -32601


def test_invalid_params(
    api,
    expense_url,
    test_user,
    test_category,
):
    status, response = api(
        expense_url,
        "/rpc",
        method="POST",
        payload=create_record_request(
            test_user,
            test_category,
            -100,
            1,
        ),
        token=test_user["token"],
    )

    assert status == 200
    assert response["error"]["code"] == -32602


def test_empty_batch(api, expense_url, test_user):
    status, response = api(
        expense_url,
        "/rpc",
        method="POST",
        payload=[],
        token=test_user["token"],
    )

    assert status == 200
    assert response["error"]["code"] == -32600
    assert response["id"] is None


def test_request_without_token(
    api,
    expense_url,
    test_user,
    test_category,
):
    status, response = api(
        expense_url,
        "/rpc",
        method="POST",
        payload=create_record_request(
            test_user,
            test_category,
            100,
            1,
        ),
    )

    assert status == 200
    assert response["error"]["code"] == -32001


def test_invalid_request(api, expense_url, test_user):
    status, response = api(
        expense_url,
        "/rpc",
        method="POST",
        payload={
            "jsonrpc": "1.0",
            "method": "create_record",
            "id": 1,
        },
        token=test_user["token"],
    )

    assert status == 200
    assert response["error"]["code"] == -32600
