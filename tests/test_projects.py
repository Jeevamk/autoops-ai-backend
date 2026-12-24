import uuid

from app.models.project import Project

PROJECTS_URL = "/api/v1/projects"


def create_project(client, headers, name="Payments API"):
    response = client.post(PROJECTS_URL, json={
        "name": name,
        "description": "Handles payments",
        "environment": "production",
    }, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


# ---------- Get project by ID ----------

def test_get_own_project(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.get(f"{PROJECTS_URL}/{project['id']}", headers=company_a_headers)

    assert response.status_code == 200
    assert response.json()["name"] == "Payments API"
    assert "company_id" not in response.json()


def test_get_unknown_project_returns_404(client, company_a_headers):
    response = client.get(f"{PROJECTS_URL}/{uuid.uuid4()}", headers=company_a_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


def test_get_project_with_invalid_uuid_returns_422(client, company_a_headers):
    response = client.get(f"{PROJECTS_URL}/not-a-uuid", headers=company_a_headers)

    assert response.status_code == 422


def test_get_project_without_token_returns_401(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.get(f"{PROJECTS_URL}/{project['id']}")

    assert response.status_code == 401


# ---------- Update project ----------

def test_update_only_sent_fields(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.patch(
        f"{PROJECTS_URL}/{project['id']}",
        json={"name": "Payments API v2"},
        headers=company_a_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Payments API v2"
    # Fields that were not sent stay unchanged
    assert body["description"] == "Handles payments"
    assert body["environment"] == "production"


def test_update_can_clear_description(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.patch(
        f"{PROJECTS_URL}/{project['id']}",
        json={"description": None},
        headers=company_a_headers,
    )

    assert response.status_code == 200
    assert response.json()["description"] is None


def test_update_rejects_null_name(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.patch(
        f"{PROJECTS_URL}/{project['id']}",
        json={"name": None},
        headers=company_a_headers,
    )

    assert response.status_code == 422


def test_update_rejects_too_short_name(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.patch(
        f"{PROJECTS_URL}/{project['id']}",
        json={"name": "x"},
        headers=company_a_headers,
    )

    assert response.status_code == 422


def test_update_unknown_project_returns_404(client, company_a_headers):
    response = client.patch(
        f"{PROJECTS_URL}/{uuid.uuid4()}",
        json={"name": "Whatever"},
        headers=company_a_headers,
    )

    assert response.status_code == 404


# ---------- Replace project (PUT) ----------

def test_put_replaces_all_fields(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.put(
        f"{PROJECTS_URL}/{project['id']}",
        json={
            "name": "Billing Service",
            "description": None,
            "environment": "staging",
        },
        headers=company_a_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == project["id"]
    assert body["name"] == "Billing Service"
    assert body["description"] is None
    assert body["environment"] == "staging"


def test_put_missing_field_returns_422(client, company_a_headers):
    project = create_project(client, company_a_headers)

    # environment and description are missing
    response = client.put(
        f"{PROJECTS_URL}/{project['id']}",
        json={"name": "Billing Service"},
        headers=company_a_headers,
    )

    assert response.status_code == 422


def test_put_invalid_environment_returns_422(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.put(
        f"{PROJECTS_URL}/{project['id']}",
        json={
            "name": "Billing Service",
            "description": None,
            "environment": "qa",
        },
        headers=company_a_headers,
    )

    assert response.status_code == 422


def test_put_without_token_returns_401(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.put(
        f"{PROJECTS_URL}/{project['id']}",
        json={
            "name": "Billing Service",
            "description": None,
            "environment": "staging",
        },
    )

    assert response.status_code == 401


def test_put_unknown_project_returns_404(client, company_a_headers):
    response = client.put(
        f"{PROJECTS_URL}/{uuid.uuid4()}",
        json={
            "name": "Billing Service",
            "description": None,
            "environment": "staging",
        },
        headers=company_a_headers,
    )

    assert response.status_code == 404


# ---------- Environment validation ----------

def test_create_with_invalid_environment_returns_422(client, company_a_headers):
    response = client.post(PROJECTS_URL, json={
        "name": "Payments API",
        "environment": "qa",
    }, headers=company_a_headers)

    assert response.status_code == 422


def test_patch_with_invalid_environment_returns_422(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.patch(
        f"{PROJECTS_URL}/{project['id']}",
        json={"environment": "qa"},
        headers=company_a_headers,
    )

    assert response.status_code == 422


# ---------- Delete project ----------

def test_delete_own_project(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.delete(f"{PROJECTS_URL}/{project['id']}", headers=company_a_headers)

    assert response.status_code == 204
    assert response.content == b""

    # It is really gone
    response = client.get(f"{PROJECTS_URL}/{project['id']}", headers=company_a_headers)
    assert response.status_code == 404


def test_delete_is_soft_and_keeps_the_row(client, company_a_headers, db_session):
    project = create_project(client, company_a_headers)

    response = client.delete(f"{PROJECTS_URL}/{project['id']}", headers=company_a_headers)
    assert response.status_code == 204

    # The row still exists in the database, only marked as deleted
    row = db_session.get(Project, uuid.UUID(project["id"]))
    assert row is not None
    assert row.deleted_at is not None


def test_deleted_project_is_hidden_from_every_api(client, company_a_headers):
    deleted = create_project(client, company_a_headers, name="Old Project")
    create_project(client, company_a_headers, name="Active Project")
    client.delete(f"{PROJECTS_URL}/{deleted['id']}", headers=company_a_headers)

    url = f"{PROJECTS_URL}/{deleted['id']}"

    names = [p["name"] for p in client.get(PROJECTS_URL, headers=company_a_headers).json()]
    assert names == ["Active Project"]

    assert client.get(url, headers=company_a_headers).status_code == 404
    assert client.patch(url, json={"name": "Revived"}, headers=company_a_headers).status_code == 404
    assert client.put(url, json={
        "name": "Revived",
        "description": None,
        "environment": "development",
    }, headers=company_a_headers).status_code == 404


def test_deleting_twice_returns_404(client, company_a_headers):
    project = create_project(client, company_a_headers)
    url = f"{PROJECTS_URL}/{project['id']}"

    assert client.delete(url, headers=company_a_headers).status_code == 204
    assert client.delete(url, headers=company_a_headers).status_code == 404


def test_delete_without_token_returns_401(client, company_a_headers):
    project = create_project(client, company_a_headers)

    response = client.delete(f"{PROJECTS_URL}/{project['id']}")

    assert response.status_code == 401


def test_delete_unknown_project_returns_404(client, company_a_headers):
    response = client.delete(f"{PROJECTS_URL}/{uuid.uuid4()}", headers=company_a_headers)

    assert response.status_code == 404


# ---------- Company data isolation ----------

def test_company_b_cannot_see_company_a_projects_in_list(
    client, company_a_headers, company_b_headers
):
    create_project(client, company_a_headers, name="Alpha Secret Project")
    create_project(client, company_b_headers, name="Beta Project")

    response = client.get(PROJECTS_URL, headers=company_b_headers)

    assert response.status_code == 200
    names = [project["name"] for project in response.json()]
    assert names == ["Beta Project"]


def test_company_b_cannot_get_company_a_project(
    client, company_a_headers, company_b_headers
):
    project = create_project(client, company_a_headers)

    response = client.get(f"{PROJECTS_URL}/{project['id']}", headers=company_b_headers)

    # Same 404 as a missing project, so B can't even tell the ID exists
    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


def test_company_b_cannot_update_company_a_project(
    client, company_a_headers, company_b_headers
):
    project = create_project(client, company_a_headers)

    response = client.patch(
        f"{PROJECTS_URL}/{project['id']}",
        json={"name": "Hacked"},
        headers=company_b_headers,
    )
    assert response.status_code == 404

    # Company A's project is unchanged
    response = client.get(f"{PROJECTS_URL}/{project['id']}", headers=company_a_headers)
    assert response.json()["name"] == "Payments API"


def test_company_b_cannot_replace_company_a_project(
    client, company_a_headers, company_b_headers
):
    project = create_project(client, company_a_headers)

    response = client.put(
        f"{PROJECTS_URL}/{project['id']}",
        json={
            "name": "Hacked",
            "description": None,
            "environment": "development",
        },
        headers=company_b_headers,
    )
    assert response.status_code == 404

    # Company A's project is unchanged
    response = client.get(f"{PROJECTS_URL}/{project['id']}", headers=company_a_headers)
    assert response.json()["name"] == "Payments API"
    assert response.json()["environment"] == "production"


def test_company_b_cannot_delete_company_a_project(
    client, company_a_headers, company_b_headers
):
    project = create_project(client, company_a_headers)

    response = client.delete(f"{PROJECTS_URL}/{project['id']}", headers=company_b_headers)
    assert response.status_code == 404

    # Company A's project still exists and is NOT marked as deleted
    response = client.get(f"{PROJECTS_URL}/{project['id']}", headers=company_a_headers)
    assert response.status_code == 200


def test_company_id_sent_by_client_is_ignored(
    client, company_a_headers, company_b_headers
):
    # Find company B's id from its login response
    login = client.post("/api/v1/auth/login", json={
        "email": "beta.owner@company.com",
        "password": "StrongPass123",
    })
    company_b_id = login.json()["company_id"]

    # Company A tries to create a project inside company B
    response = client.post(PROJECTS_URL, json={
        "name": "Sneaky Project",
        "company_id": company_b_id,
    }, headers=company_a_headers)
    assert response.status_code == 201
    project_id = response.json()["id"]

    # ...and tries to move a project into company B via update
    client.patch(
        f"{PROJECTS_URL}/{project_id}",
        json={"company_id": company_b_id},
        headers=company_a_headers,
    )

    # The project still belongs to company A only
    assert client.get(f"{PROJECTS_URL}/{project_id}", headers=company_a_headers).status_code == 200
    assert client.get(f"{PROJECTS_URL}/{project_id}", headers=company_b_headers).status_code == 404
