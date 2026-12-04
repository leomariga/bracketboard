import dataclasses

import app.services.admin as admin_service

ADMIN = {"X-Admin-Password": "admin-test-password"}


def create(client, title):
    response = client.post(
        "/api/competitions", json={"title": title, "size": 2, "passphrase": "secret word"}
    )
    return response.json()["public_id"]


def test_admin_is_enabled_by_the_password_setting(client, monkeypatch):
    assert client.get("/api/admin").json() == {"enabled": True}

    disabled = dataclasses.replace(admin_service.settings, admin_password=None)
    monkeypatch.setattr(admin_service, "settings", disabled)

    assert client.get("/api/admin").json() == {"enabled": False}
    assert client.post("/api/admin/login", json={"password": "anything"}).status_code == 404


def test_admin_login_checks_the_password(client):
    assert (
        client.post("/api/admin/login", json={"password": "admin-test-password"}).status_code == 204
    )
    assert client.post("/api/admin/login", json={"password": "guess"}).status_code == 403


def test_admin_actions_need_the_password(client):
    public_id = create(client, "Cup")

    assert client.get("/api/admin/competitions").status_code == 403
    assert client.delete(f"/api/admin/competitions/{public_id}").status_code == 403
    assert client.delete("/api/admin/competitions").status_code == 403
    assert client.get(f"/api/competitions/{public_id}").status_code == 200


def test_admin_deletes_one_competition(client):
    keep, remove = create(client, "Keep"), create(client, "Remove")

    assert client.delete(f"/api/admin/competitions/{remove}", headers=ADMIN).status_code == 204

    titles = [c["title"] for c in client.get("/api/admin/competitions", headers=ADMIN).json()]
    assert titles == ["Keep"]
    assert client.get(f"/api/competitions/{keep}").status_code == 200


def test_admin_deletes_everything(client):
    create(client, "One")
    create(client, "Two")

    response = client.delete("/api/admin/competitions", headers=ADMIN)

    assert response.json() == {"deleted": 2}
    assert client.get("/api/competitions").json() == []
