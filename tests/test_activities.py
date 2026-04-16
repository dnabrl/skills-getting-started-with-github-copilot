import pytest


def test_get_activities(client):
    """Test GET /activities returns all activities successfully."""
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "Programming Class" in data
    # Verify structure of a sample activity
    chess_club = data["Chess Club"]
    assert "description" in chess_club
    assert "schedule" in chess_club
    assert "max_participants" in chess_club
    assert "participants" in chess_club
    assert isinstance(chess_club["participants"], list)


def test_signup_success(client):
    """Test successful signup for an activity."""
    response = client.post("/activities/Chess Club/signup", params={"email": "newstudent@mergington.edu"})
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "Signed up newstudent@mergington.edu for Chess Club" in data["message"]
    # Verify the participant was added
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert "newstudent@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_activity_not_found(client):
    """Test signup for a non-existent activity."""
    response = client.post("/activities/Nonexistent Activity/signup", params={"email": "test@mergington.edu"})
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert data["detail"] == "Activity not found"


def test_signup_already_signed_up(client):
    """Test signup when the student is already signed up."""
    # First, sign up
    client.post("/activities/Programming Class/signup", params={"email": "duplicate@mergington.edu"})
    # Attempt to sign up again
    response = client.post("/activities/Programming Class/signup", params={"email": "duplicate@mergington.edu"})
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "already signed up" in data["detail"]


def test_signup_activity_full(client):
    """Test signup when max participants are reached."""
    # Basketball Team has max 15, currently 1 participant. Add more to reach limit.
    for i in range(14):
        client.post(f"/activities/Basketball Team/signup", params={"email": f"player{i}@mergington.edu"})
    # Now at max (15), attempt one more
    response = client.post("/activities/Basketball Team/signup", params={"email": "overflow@mergington.edu"})
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Activity is full" in data["detail"]


def test_remove_signup_success(client):
    """Test successful removal from an activity."""
    # First, sign up
    client.post("/activities/Tennis Club/signup", params={"email": "remove@mergington.edu"})
    # Then remove
    response = client.delete("/activities/Tennis Club/signup", params={"email": "remove@mergington.edu"})
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "Removed remove@mergington.edu from Tennis Club" in data["message"]
    # Verify the student was removed
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert "remove@mergington.edu" not in activities["Tennis Club"]["participants"]


def test_remove_signup_activity_not_found(client):
    """Test removal from non-existent activity."""
    response = client.delete("/activities/Nonexistent Activity/signup", params={"email": "test@mergington.edu"})
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert data["detail"] == "Activity not found"


def test_remove_signup_not_signed_up(client):
    """Test removal when student is not signed up."""
    response = client.delete("/activities/Chess Club/signup", params={"email": "notsigned@mergington.edu"})
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "not signed up" in data["detail"]
