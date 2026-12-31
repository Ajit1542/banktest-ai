from ai.requirement_engine.schemas import TestScenario, TestCase
from ai.test_generator.test_data_generator import generate_test_data


def generate_test_case(scenario: TestScenario) -> TestCase:
    """
    Convert one test scenario into a detailed test case.
    """

    test_data = generate_test_data(scenario)

    expected_results = {
        "positive": "The transaction should complete successfully.",
        "negative": "The transaction should be rejected with an appropriate error.",
        "boundary": "The system should handle the boundary value correctly."
    }

    steps = [
        "Prepare the required test accounts.",
        "Submit the banking transaction using the generated test data.",
        "Verify the API response.",
        "Verify the account balances and transaction history."
    ]

    priority = {
        "positive": "high",
        "negative": "high",
        "boundary": "medium"
    }

    return TestCase(
        test_case_id=f"TC-{scenario.scenario_id}",
        requirement_id=scenario.requirement_id,
        scenario_id=scenario.scenario_id,
        title=scenario.scenario,
        description=f"Validate the requirement through a {scenario.scenario_type} test scenario.",
        preconditions=[
            "Banking application is available.",
            "Required test accounts are configured."
        ],
        test_data=test_data,
        steps=steps,
        expected_result=expected_results[scenario.scenario_type],
        priority=priority[scenario.scenario_type],
        status="pending"
    )


def generate_test_cases(scenarios: list[TestScenario]) -> list[TestCase]:
    """
    Generate test cases for all supplied scenarios.
    """

    return [
        generate_test_case(scenario)
        for scenario in scenarios
    ]