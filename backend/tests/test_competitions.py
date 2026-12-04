import pytest

PASS = {"X-Passphrase": "secret word"}


def create(client, title="Summer Cup", size=8, passphrase="secret word"):
    response = client.post(
        "/api/competitions", json={"title": title, "size": size, "passphrase": passphrase}
    )
    assert response.status_code == 201
    return response.json()


def test_new_competition_has_an_empty_bracket(client):
    competition = create(client, size=8)

    matches = competition["matches"]
    assert [m["round"] for m in matches] == [0, 0, 0, 0, 1, 1, 2]
    assert all(m["name_a"] == m["name_b"] == "" for m in matches)
    assert "passphrase" not in str(competition)


@pytest.mark.parametrize("size", [0, 1, 3, 6, 128])
def test_size_must_be_a_power_of_two_up_to_64(client, size):
    response = client.post(
        "/api/competitions", json={"title": "Cup", "size": size, "passphrase": "secret"}
    )

    assert response.status_code == 422


def test_anyone_can_view_a_competition_by_its_link(client):
    competition = create(client)

    response = client.get(f"/api/competitions/{competition['public_id']}")

    assert response.status_code == 200
    assert response.json()["title"] == "Summer Cup"


def test_unknown_competition_returns_404(client):
    assert client.get("/api/competitions/nope").status_code == 404


def test_home_lists_competitions_most_recently_updated_first(client):
    first = create(client, title="First")
    create(client, title="Second")
    match_id = first["matches"][0]["id"]
    client.patch(
        f"/api/competitions/{first['public_id']}/matches/{match_id}",
        json={"name_a": "Lions"},
        headers=PASS,
    )

    titles = [c["title"] for c in client.get("/api/competitions").json()]

    assert titles == ["First", "Second"]


def test_unlock_checks_the_passphrase(client):
    public_id = create(client)["public_id"]
    url = f"/api/competitions/{public_id}/unlock"

    assert client.post(url, json={"passphrase": "secret word"}).status_code == 204
    assert client.post(url, json={"passphrase": "guess"}).status_code == 403


def test_editing_a_match_needs_the_passphrase(client):
    competition = create(client)
    url = f"/api/competitions/{competition['public_id']}/matches/{competition['matches'][0]['id']}"

    assert client.patch(url, json={"name_a": "Lions"}).status_code == 403
    assert (
        client.patch(url, json={"name_a": "Lions"}, headers={"X-Passphrase": "x"}).status_code
        == 403
    )
    response = client.patch(url, json={"name_a": "Lions", "score_a": "3"}, headers=PASS)

    assert response.status_code == 200
    assert response.json()["name_a"] == "Lions"
    assert response.json()["score_a"] == "3"


def test_match_edits_only_change_the_fields_sent(client):
    competition = create(client)
    url = f"/api/competitions/{competition['public_id']}/matches/{competition['matches'][0]['id']}"
    client.patch(url, json={"name_a": "Lions"}, headers=PASS)

    client.patch(url, json={"name_b": "Tigers"}, headers=PASS)

    match = client.get(f"/api/competitions/{competition['public_id']}").json()["matches"][0]
    assert (match["name_a"], match["name_b"]) == ("Lions", "Tigers")


def test_match_must_belong_to_the_competition(client):
    first = create(client)
    other = create(client, passphrase="other pass")
    url = f"/api/competitions/{first['public_id']}/matches/{other['matches'][0]['id']}"

    assert client.patch(url, json={"name_a": "Lions"}, headers=PASS).status_code == 404


def test_set_title_and_champion(client):
    public_id = create(client)["public_id"]

    response = client.patch(
        f"/api/competitions/{public_id}",
        json={"title": "Winter Cup", "champion": "Lions"},
        headers=PASS,
    )

    assert response.status_code == 200
    assert (response.json()["title"], response.json()["champion"]) == ("Winter Cup", "Lions")


def test_delete_needs_the_passphrase(client):
    public_id = create(client)["public_id"]
    url = f"/api/competitions/{public_id}"

    assert client.delete(url).status_code == 403
    assert client.delete(url, headers=PASS).status_code == 204
    assert client.get(url).status_code == 404


def test_doubles_competition_stores_both_names_of_each_pair(client):
    response = client.post(
        "/api/competitions",
        json={"title": "Padel", "size": 4, "passphrase": "secret word", "doubles": True},
    )
    competition = response.json()
    url = f"/api/competitions/{competition['public_id']}/matches/{competition['matches'][0]['id']}"

    client.patch(url, json={"name_a": "Ana", "name_a2": "Bia"}, headers=PASS)
    client.patch(
        f"/api/competitions/{competition['public_id']}",
        json={"champion": "Ana", "champion2": "Bia"},
        headers=PASS,
    )

    saved = client.get(f"/api/competitions/{competition['public_id']}").json()
    assert saved["doubles"] is True
    assert (saved["matches"][0]["name_a"], saved["matches"][0]["name_a2"]) == ("Ana", "Bia")
    assert (saved["champion"], saved["champion2"]) == ("Ana", "Bia")


def test_rules_are_set_on_creation_and_editable(client):
    response = client.post(
        "/api/competitions",
        json={"title": "Cup", "size": 2, "passphrase": "secret word", "rules": "# Rules"},
    )
    public_id = response.json()["public_id"]
    assert response.json()["rules"] == "# Rules"

    client.patch(f"/api/competitions/{public_id}", json={"rules": "Best of 3"}, headers=PASS)

    assert client.get(f"/api/competitions/{public_id}").json()["rules"] == "Best of 3"
