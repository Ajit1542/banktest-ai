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

    assert len(req1_scenarios) == 3
    assert req1_scenarios[0].scenario_type == "positive"
    assert req1_scenarios[0].scenario == ("Verify transfer using existing sender and receiver accounts")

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

def test_scenario_generator_banking_requirements():
    requirements = [
        Requirement(
            requirement_id="FR-001",
            title="Account Validation",
            description="The system must verify that both sender and receiver accounts exist before processing a transfer.",
        ),
        Requirement(
            requirement_id="FR-002",
            title="Amount Validation",
            description="The transfer amount must be a positive integer greater than zero. Decimal and negative amounts must be rejected.",
        ),
        Requirement(
            requirement_id="FR-004",
            title="Same Account Restriction",
            description="Transfers to the same account must be rejected.",
        ),
        Requirement(
            requirement_id="FR-007",
            title="Duplicate Prevention",
            description="Duplicate requests must be rejected as invalid.",
        ),
        Requirement(
            requirement_id="FR-099",
            title="Formatting Note",
            description="Purely informational text with no triggers.",
        ),
    ]

    scenarios = generate_scenarios(requirements)

    # 1. Account validation generates three scenarios.
    assert len([s for s in scenarios if s.requirement_id == "FR-001"]) == 3
    # 2. Amount validation generates five scenarios.
    assert len([s for s in scenarios if s.requirement_id == "FR-002"]) == 5
    # 3. Same-account restriction generates two scenarios.
    assert len([s for s in scenarios if s.requirement_id == "FR-004"]) == 2
    # 4. Duplicate prevention generates two scenarios.
    assert len([s for s in scenarios if s.requirement_id == "FR-007"]) == 2

    # 5. Different requirement IDs with identical content generate identical scenario types.
    req_a = Requirement(
        requirement_id="FR-201",
        title="Balance Check",
        description="Account must exist with sufficient balance; negative amounts are invalid.",
    )
    req_b = Requirement(
        requirement_id="FR-202",
        title="Balance Check",
        description="Account must exist with sufficient balance; negative amounts are invalid.",
    )
    types_a = [s.scenario_type for s in generate_scenarios([req_a])]
    types_b = [s.scenario_type for s in generate_scenarios([req_b])]
    assert types_a == types_b
    assert types_a == types_b
    assert len(types_a) > 0

    # 6. Unrelated requirements remain uncovered.
    uncovered = identify_uncovered_requirements(requirements, scenarios)
    assert [req.requirement_id for req in uncovered] == ["FR-099"]

    # 7. Scenario IDs remain unique.
    all_scenarios = scenarios + generate_scenarios([req_a, req_b])
    scenario_ids = [s.scenario_id for s in all_scenarios]
    assert len(scenario_ids) == len(set(scenario_ids))
