from src.app import activities

EMAIL = "new.student@mergington.edu"


def test_root_redirects_to_static_index(client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code in (302, 307)
    assert response.headers["location"] == expected_location


def test_get_activities(client):
    # Arrange
    expected_fields = {"description", "schedule", "max_participants", "participants"}

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == len(activities)
    for details in data.values():
        assert expected_fields <= details.keys()


def test_signup_success(client):
    # Arrange
    activity = "Chess Club"

    # Act
    response = client.post(f"/activities/{activity}/signup", params={"email": EMAIL})

    # Assert
    assert response.status_code == 200
    assert EMAIL in activities[activity]["participants"]


def test_signup_unknown_activity(client):
    # Arrange
    activity = "Nope"

    # Act
    response = client.post(f"/activities/{activity}/signup", params={"email": EMAIL})

    # Assert
    assert response.status_code == 404


def test_signup_duplicate(client):
    # Arrange
    activity = "Chess Club"
    existing = activities[activity]["participants"][0]

    # Act
    response = client.post(f"/activities/{activity}/signup", params={"email": existing})

    # Assert
    assert response.status_code == 400


def test_unregister_success(client):
    # Arrange
    activity = "Chess Club"
    existing = activities[activity]["participants"][0]

    # Act
    response = client.delete(f"/activities/{activity}/participants", params={"email": existing})

    # Assert
    assert response.status_code == 200
    assert existing not in activities[activity]["participants"]


def test_unregister_unknown_activity(client):
    # Arrange
    activity = "Nope"

    # Act
    response = client.delete(f"/activities/{activity}/participants", params={"email": EMAIL})

    # Assert
    assert response.status_code == 404


def test_unregister_participant_not_found(client):
    # Arrange
    activity = "Chess Club"

    # Act
    response = client.delete(f"/activities/{activity}/participants", params={"email": EMAIL})

    # Assert
    assert response.status_code == 404


def test_signup_then_unregister(client):
    # Arrange
    activity = "Art Studio"
    client.post(f"/activities/{activity}/signup", params={"email": EMAIL})

    # Act
    client.delete(f"/activities/{activity}/participants", params={"email": EMAIL})

    # Assert
    assert EMAIL not in client.get("/activities").json()[activity]["participants"]
