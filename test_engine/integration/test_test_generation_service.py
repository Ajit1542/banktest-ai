from ai.requirement_engine.schemas import TestGenerationResult
from ai.test_generator.test_generation_service import (
    generate_test_cases_from_fsd
)


def test_generate_test_cases_from_fsd():
    result = generate_test_cases_from_fsd()

    assert isinstance(result, TestGenerationResult)
    assert len(result.analysis.requirements) == 7
    assert len(result.analysis.scenarios) > 0
    assert len(result.test_cases) == len(result.analysis.scenarios)
    assert result.total_test_cases == len(result.test_cases)


def test_generated_test_cases_have_valid_references():
    result = generate_test_cases_from_fsd()

    requirement_ids = {
        requirement.requirement_id
        for requirement in result.analysis.requirements
    }

    scenario_ids = {
        scenario.scenario_id
        for scenario in result.analysis.scenarios
    }

    for test_case in result.test_cases:
        assert test_case.requirement_id in requirement_ids
        assert test_case.scenario_id in scenario_ids