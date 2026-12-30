import pytest
import re
from ai.requirement_engine.scenario_generator import (
    identify_scenario_types,
    generate_scenarios,
    identify_uncovered_requirements
)
from ai.requirement_engine.schemas import (
    Requirement,
    TestScenario
)

@pytest.mark.parametrize(
    "scenarios, expected_scenario_types",
    [
        ("Valid account requirement", ["positive"]),
        ("Account does not exist", ["negative"]),
        ("Greater-than-zero requirement", ["positive", "boundary"]),
        ("Insufficient balance", ["negative"]),
        ("Description without matching keywords", [])
    ]
)
def test_identify_scenario_types(scenarios,expected_scenario_types):
    result = identify_scenario_types(scenarios)
    assert result == expected_scenario_types

def test_generate_scenarios():
    requirements = [
        Requirement(
            requirement_id="FR-001",
            title="Account Validation",
            description="The system must verify that both sender and receiver accounts exist before processing a transfer."
        ),
        Requirement(
            requirement_id="FR-002",
            title="Formatting Note",
            description="Purely informational text with no triggers."
        )
    ]
    scenarios = generate_scenarios(requirements)
    req1_scenarios = [s for s in scenarios if s.requirement_id == "FR-001"]
    req2_scenarios = [s for s in scenarios if s.requirement_id == "FR-002"]

    assert len(req1_scenarios) == 1
    assert req1_scenarios[0].scenario_type == "positive"
    assert req1_scenarios[0].scenario == ("Verify successful Account Validation")

    assert req2_scenarios == []

    scenario_ids = [s.scenario_id for s in scenarios]

    assert len(scenario_ids) == len(set(scenario_ids))

    for scenario in req1_scenarios:
        assert re.fullmatch(r"FR-001-TS-\d{3}", scenario.scenario_id)

def test_identify_all_requirements_covereds():
    requirements = [
        Requirement(
            requirement_id = 'FR-001',
            title = 'Account Validation', 
            description = 'The system must verify that both sender and receiver accounts exist before processing a transfer.'
        ), 
        Requirement(
            requirement_id = 'FR-002',
            title = 'Transfer Amount Validation', 
            description = 'The transfer amount must be a positive integer greater than zero. Decimal and negative amounts must be rejected.'
            
        )
    ]
    scenarios = generate_scenarios(requirements)
    result = identify_uncovered_requirements(requirements,scenarios)
    
    #test for All requirements have scenarios → empty list.
    assert result == []

def test_partially_covered_requirements():
    #Some requirements have no scenarios → return only uncovered requirements.
    requirements = [
        Requirement(
            requirement_id = 'FR-001',
            title = 'Account Validation', 
            description = 'The system must verify that both sender and receiver accounts exist before processing a transfer.'
        ), 
        Requirement(
            requirement_id = 'FR-002',
            title = "Formatting Note",
            description = "Purely informational text with no triggers."
        )
    ]
    scenarios = generate_scenarios(requirements)
    
    result = identify_uncovered_requirements(requirements,scenarios)

    assert [req.requirement_id for req in result] == ["FR-002"]

def test_no_scenarios_generated():
    requirements = [
        Requirement(
            requirement_id = 'FR-001',
            title = 'Operation Validation', 
            description = 'Transfer operations must maintain data consistency'
        ), 
        Requirement(
            requirement_id = 'FR-002',
            title = "Formatting Note",
            description = "Purely informational text with no triggers."
        )
    ]  
    scenarios = generate_scenarios(requirements)
        
    result = identify_uncovered_requirements(requirements,scenarios)

    assert scenarios == []
    assert result == requirements
