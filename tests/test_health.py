from datetime import datetime, timezone

import pytest


def test_liveness(client):
    response = client.get("/healthz/live")

    assert response.status_code == 200
    assert response.get_json()["status"] == "alive"


@pytest.mark.freeze_time("2026-10-05 12:00:00")
def test_liveness_timestamp(client):
    response = client.get("/healthz/live")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "alive"
    assert data["timestamp"] == datetime(
        2026,
        10,
        5,
        12,
        0,
        0,
        tzinfo=timezone.utc,
    ).isoformat()


def test_readiness(client):
    response = client.get("/healthz/ready")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "ready"
    assert data["database"] == "connected"


@pytest.mark.freeze_time("2026-10-05 12:00:00")
def test_readiness_timestamp(client):
    response = client.get("/healthz/ready")

    assert response.status_code == 200

    assert response.get_json()["timestamp"] == datetime(
        2026,
        10,
        5,
        12,
        0,
        0,
        tzinfo=timezone.utc,
    ).isoformat()
    