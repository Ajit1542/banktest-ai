import pytest

from ai.requirement_engine.schemas import TestCase
from ai.test_generator.approval_service import (
    approve_test_case,
    reject_test_case,
    get_approved_test_cases
)


@pytest.fixture
def sample_test_case():
    return TestCase(
        test_case_id="TC-FR-001-TS-001",
        requirement_id="FR-001",
        scenario_id="FR-001-TS-001",
        title="Verify successful account validation",
        description="Validate account existence.",
        steps=["Submit transfer", "Verify response"],
        expected_result="Transfer should succeed."
    )


def test_approve_test_case(sample_test_case):
    result = approve_test_case(sample_test_case)

    assert result.status == "approved"
    assert result.execution_status == "not_run"
    assert sample_test_case.status == "pending"


def test_reject_test_case(sample_test_case):
    result = reject_test_case(sample_test_case)

    assert result.status == "rejected"
    assert result.execution_status == "not_run"


def test_cannot_approve_already_rejected_test_case(sample_test_case):
    rejected = reject_test_case(sample_test_case)

    with pytest.raises(ValueError):
        approve_test_case(rejected)


def test_cannot_reject_already_approved_test_case(sample_test_case):
    approved = approve_test_case(sample_test_case)

    with pytest.raises(ValueError):
        reject_test_case(approved)


def test_get_approved_test_cases():
    test_cases = [
        TestCase(
            test_case_id="TC-001",
            requirement_id="FR-001",
            scenario_id="FR-001-TS-001",
            title="Positive test",
            description="Positive scenario",
            steps=["Execute"],
            expected_result="Success",
            status="approved"
        ),
        TestCase(
            test_case_id="TC-002",
            requirement_id="FR-002",
            scenario_id="FR-002-TS-001",
            title="Negative test",
            description="Negative scenario",
            steps=["Execute"],
            expected_result="Failure",
            status="rejected"
        ),
        TestCase(
            test_case_id="TC-003",
            requirement_id="FR-003",
            scenario_id="FR-003-TS-001",
            title="Boundary test",
            description="Boundary scenario",
            steps=["Execute"],
            expected_result="Correct handling"
        )
    ]

    result = get_approved_test_cases(test_cases)

    assert len(result) == 1
    assert result[0].test_case_id == "TC-001"