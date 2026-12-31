from ai.requirement_engine.schemas import TestScenario, TestCase
from ai.test_generator.test_case_generator import (
    generate_test_case,
    generate_test_cases
)


def test_generate_test_case():
    scenario = TestScenario(
        requirement_id="FR-001",
        scenario_id="FR-001-TS-001",
        scenario_type="positive",
        scenario="Verify successful account validation"
    )

    result = generate_test_case(scenario)

    assert isinstance(result, TestCase)
    assert result.test_case_id == "TC-FR-001-TS-001"
    assert result.requirement_id == "FR-001"
    assert result.scenario_id == "FR-001-TS-001"
    assert result.status == "pending"
    assert result.priority == "high"
    assert result.test_data["amount"] == 5000


def test_generate_test_cases_for_multiple_scenarios():
    scenarios = [
        TestScenario(
            requirement_id="FR-001",
            scenario_id="FR-001-TS-001",
            scenario_type="positive",
            scenario="Verify successful account validation"
        ),
        TestScenario(
            requirement_id="FR-002",
            scenario_id="FR-002-TS-001",
            scenario_type="negative",
            scenario="Verify rejection of invalid amount"
        ),
        TestScenario(
            requirement_id="FR-003",
            scenario_id="FR-003-TS-001",
            scenario_type="boundary",
            scenario="Verify minimum transfer amount"
        )
    ]

    results = generate_test_cases(scenarios)

    assert len(results) == 3
    assert all(isinstance(item, TestCase) for item in results)
    assert results[0].priority == "high"
    assert results[1].priority == "high"
    assert results[2].priority == "medium"
    assert all(item.status == "pending" for item in results)