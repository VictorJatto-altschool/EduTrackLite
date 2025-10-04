from fastapi.testclient import TestClient
from main import app
from services.user_service import reset_users_state
from services.course_service import reset_courses_state
from services.enrollment_service import reset_enrollments_state

client = TestClient(app)


def reset_all():
    reset_enrollments_state()
    reset_users_state()
    reset_courses_state()


def test_user_crud_and_deactivate():
    reset_all()
    # create user
    r = client.post('/users/', json={"name": "Alice", "email": "alice@example.com"})
    assert r.status_code == 201
    user = r.json()
    assert user["is_active"] is True

    # read
    r = client.get(f"/users/{user['id']}")
    assert r.status_code == 200

    # update
    r = client.put(f"/users/{user['id']}", json={"name": "Alice B", "email": "alice@example.com"})
    assert r.status_code == 200
    assert r.json()["name"] == "Alice B"

    # deactivate
    r = client.post(f"/users/{user['id']}/deactivate")
    assert r.status_code == 200
    assert r.json()["is_active"] is False

    # delete
    r = client.delete(f"/users/{user['id']}")
    assert r.status_code == 204


def test_course_crud_close_and_enrolled_users():
    reset_all()
    # create course
    r = client.post('/courses/', json={"title": "Python Basics", "description": "Learn Python"})
    assert r.status_code == 201
    course = r.json()

    # list users enrolled should be empty
    r = client.get(f"/courses/{course['id']}/users")
    assert r.status_code == 200
    assert r.json() == []

    # close enrollment
    r = client.post(f"/courses/{course['id']}/close")
    assert r.status_code == 200
    assert r.json()["is_open"] is False


def test_enrollment_rules_and_listing():
    reset_all()
    # create user and course
    r = client.post('/users/', json={"name": "Alice", "email": "alice@example.com"})
    user = r.json()
    r = client.post('/courses/', json={"title": "Python Basics", "description": "Learn Python"})
    course = r.json()

    # enroll
    r = client.post('/enrollments/', json={
        "user_id": user['id'],
        "course_id": course['id'],
        "enrolled_date": "2025-09-16"
    })
    assert r.status_code == 201
    enrollment = r.json()

    # cannot enroll twice
    r = client.post('/enrollments/', json={
        "user_id": user['id'],
        "course_id": course['id'],
        "enrolled_date": "2025-09-16"
    })
    assert r.status_code == 409

    # list by user
    r = client.get(f"/enrollments/user/{user['id']}")
    assert r.status_code == 200
    assert len(r.json()) == 1

    # complete
    r = client.post(f"/enrollments/{enrollment['id']}/complete")
    assert r.status_code == 200
    assert r.json()["completed"] is True

    # all enrollments
    r = client.get('/enrollments/')
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_enrollment_validations_inactive_user_or_closed_course():
    reset_all()
    # user inactive
    u = client.post('/users/', json={"name": "Bob", "email": "bob@example.com"}).json()
    client.post(f"/users/{u['id']}/deactivate")
    c = client.post('/courses/', json={"title": "Data", "description": "Data"}).json()

    r = client.post('/enrollments/', json={
        "user_id": u['id'],
        "course_id": c['id'],
        "enrolled_date": "2025-09-16"
    })
    assert r.status_code == 400

    # closed course
    u2 = client.post('/users/', json={"name": "Ana", "email": "ana@example.com"}).json()
    client.post(f"/courses/{c['id']}/close")
    r = client.post('/enrollments/', json={
        "user_id": u2['id'],
        "course_id": c['id'],
        "enrolled_date": "2025-09-16"
    })
    assert r.status_code == 400
