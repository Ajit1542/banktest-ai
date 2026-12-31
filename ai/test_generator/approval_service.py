from ai.requirement_engine.schemas import TestCase


def approve_test_case(test_case: TestCase) -> TestCase:
    if test_case.status != "pending":
        raise ValueError(
            f"Cannot approve test case with status: {test_case.status}"
        )

    return test_case.model_copy(
        update={"status": "approved"}
    )


def reject_test_case(test_case: TestCase) -> TestCase:
    if test_case.status != "pending":
        raise ValueError(
            f"Cannot reject test case with status: {test_case.status}"
        )

    return test_case.model_copy(
        update={"status": "rejected"}
    )


def get_approved_test_cases(
    test_cases: list[TestCase]
) -> list[TestCase]:

    return [
        test_case
        for test_case in test_cases
        if test_case.status == "approved"
    ]