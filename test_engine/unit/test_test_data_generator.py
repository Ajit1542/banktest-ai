import pytest

from ai.requirement_engine.schemas import TestScenario
from ai.test_generator.test_data_generator import generate_test_data


@pytest.mark.parametrize(
    "scenario_type, expected_amount",
    [
        ("positive", 5000),
        ("negative", -500),
        ("boundary", 1),
    ]
)
def test_generate_test_data_by_scenario_type(
    scenario_type,
    expected_amount
):
    scenario = TestScenario(
        requirement_id="FR-001",
        scenario_id=f"FR-001-TS-001",
        scenario_type=scenario_type,
        scenario="Verify account validation"
    )

    result = generate_test_data(scenario)

    assert result["amount"] == expected_amount
    assert result["from_account"] == "ACC1001"
    assert result["to_account"] == "ACC1002"


def test_generate_test_data_uses_unique_idempotency_key():
    scenario = TestScenario(
        requirement_id="FR-001",
        scenario_id="FR-001-TS-002",
        scenario_type="positive",
        scenario="Verify successful account validation"
    )

    result = generate_test_data(scenario)

    assert result["idempotency_key"] == "BANKTEST-FR-001-TS-002"