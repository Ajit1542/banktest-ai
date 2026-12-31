
import pytest


from ai.requirement_engine.schemas import TestCase
from app.repositories.test_case_repository import save_test_case




def create_sample_test_case(
    test_case_id="TC-FR-001-TS-001",
    status="pending"
):
    test_case = TestCase(
        test_case_id=test_case_id,
        requirement_id="FR-001",
        scenario_id="FR-001-TS-001",
        title="Validate sender account",
        description="Verify sender account exists.",
        preconditions=["Banking application is available."],
        test_data={
            "from_account": "ACC1001",
            "to_account": "ACC1002",
            "amount": 5000
        },
        steps=[
            "Prepare test accounts.",
            "Submit transfer request.",
            "Verify API response."
        ],
        expected_result="Transfer should complete successfully.",
        priority="high",
        status=status
    )

    save_test_case(test_case)
    return test_case


def test_list_all_test_cases(client):
    create_sample_test_case()

    response = client.get("/test-cases/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_retrieve_existing_test_case(client):
    test_case = create_sample_test_case()

    response = client.get(
        f"/test-cases/{test_case.test_case_id}"
    )

    assert response.status_code == 200
    assert response.json()["test_case_id"] == test_case.test_case_id


def test_retrieve_nonexistent_test_case(client):
    response = client.get("/test-cases/TC-INVALID")

    assert response.status_code == 404


def test_list_approved_test_cases(client):
    create_sample_test_case("TC-001", status="approved")
    create_sample_test_case("TC-002", status="pending")

    response = client.get("/test-cases/approved")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "approved"


def test_approve_pending_test_case(client):
    test_case = create_sample_test_case()

    response = client.post(
        f"/test-cases/{test_case.test_case_id}/approve"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "approved"


def test_reject_pending_test_case(client):
    test_case = create_sample_test_case()

    response = client.post(
        f"/test-cases/{test_case.test_case_id}/reject"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "rejected"


def test_cannot_approve_already_approved_test_case(client):
    test_case = create_sample_test_case(status="approved")

    response = client.post(
        f"/test-cases/{test_case.test_case_id}/approve"
    )

    assert response.status_code == 409


def test_cannot_reject_already_rejected_test_case(client):
    test_case = create_sample_test_case(status="rejected")

    response = client.post(
        f"/test-cases/{test_case.test_case_id}/reject"
    )

    assert response.status_code == 409


def test_cannot_approve_rejected_test_case(client):
    test_case = create_sample_test_case(status="rejected")

    response = client.post(
        f"/test-cases/{test_case.test_case_id}/approve"
    )

    assert response.status_code == 409


def test_approve_nonexistent_test_case(client):
    response = client.post("/test-cases/TC-INVALID/approve")

    assert response.status_code == 404
