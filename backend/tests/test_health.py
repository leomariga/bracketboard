def test_health_reports_ok(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_responses_carry_a_request_id(client):
    response = client.get("/api/health", headers={"X-Request-ID": "abc123"})

    assert response.headers["X-Request-ID"] == "abc123"


def test_unknown_api_route_returns_404(client):
    response = client.get("/api/does-not-exist")

    assert response.status_code == 404
