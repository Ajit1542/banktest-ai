
import pytest

from ai.requirement_engine.schemas import TestCase
from app.repositories.test_case_repository import (
    save_test_case,
    save_test_cases,
    get_test_case,
    get_all_test_cases,
    update_test_case_status,
    get_approved_test_cases
)


@pytest.fixture
def sample_test_case():
    return TestCase(
        test_case_id="TC-001",
        requirement_id="FR-001",
        scenario_id="FR-001-TS-001",
        title="Verify successful transfer",
        description="Validate successful fund transfer.",
        preconditions=["Sender account exists"],
        test_data={
            "from_account": "ACC1001",
            "to_account": "ACC1002",
            "amount": 5000
        },
        steps=["Submit transfer", "Verify response"],
        expected_result="Transfer succeeds."
    )


def test_save_and_retrieve_test_case(sample_test_case):
    save_test_case(sample_test_case)

    result = get_test_case("TC-001")

    assert result is not None
    assert result.test_case_id == "TC-001"
    assert result.test_data["amount"] == 5000
    assert result.preconditions == ["Sender account exists"]
    assert result.status == "pending"
    assert result.execution_status == "not_run"


def test_get_nonexistent_test_case():
    result = get_test_case("TC-UNKNOWN")

    assert result is None


def test_save_multiple_test_cases(sample_test_case):
    second_case = sample_test_case.model_copy(
        update={"test_case_id": "TC-002"}
    )

    count = save_test_cases([sample_test_case, second_case])

    assert count == 2


def test_save_empty_test_case_list():
    assert save_test_cases([]) == 0


def test_update_test_case_status(sample_test_case):
    save_test_case(sample_test_case)

    result = update_test_case_status("TC-001", "approved")

    assert result is True

    saved_case = get_test_case("TC-001")
    assert saved_case.status == "approved"


def test_invalid_approval_status():
    with pytest.raises(ValueError):
        update_test_case_status("TC-001", "pending")


def test_get_approved_test_cases(sample_test_case):
    save_test_case(sample_test_case)

    update_test_case_status("TC-001", "approved")

    result = get_approved_test_cases()

    assert len(result) == 1
    assert result[0].test_case_id == "TC-001"
