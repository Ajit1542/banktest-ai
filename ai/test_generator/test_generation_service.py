from app.core.config import FSD_PATH

from ai.requirement_engine.requirement_service import (
    process_fsd_with_scenarios
)

from ai.test_generator.test_case_generator import generate_test_cases

from ai.requirement_engine.schemas import TestGenerationResult


def generate_test_cases_from_fsd(
    file_path: str = str(FSD_PATH)
) -> TestGenerationResult:

    # Step 1: Analyse the FSD and generate scenarios
    analysis = process_fsd_with_scenarios(file_path)

    # Step 2: Generate detailed test cases
    test_cases = generate_test_cases(analysis.scenarios)

    # Step 3: Return structured result
    return TestGenerationResult(
        analysis=analysis,
        test_cases=test_cases,
        total_test_cases=len(test_cases)
    )