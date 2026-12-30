
from ai.requirement_engine.requirement_service import (
    process_fsd,
    process_fsd_with_scenarios
)
from ai.requirement_engine.schemas import RequirementAnalysisResult

def test_process_fsd():
    result = process_fsd()

    assert len(result) == 7
    assert result[0].requirement_id == "FR-001"
    assert result[-1].requirement_id == "FR-007"

def test_process_fsd_with_custom_path(tmp_path):
    fsd_file = tmp_path / "custom_fsd.txt"

    fsd_file.write_text(
        """
### 2. Functional Requirements

**FR-001: Balance Check**
The system must validate account balance.

### 3. Expected Error Scenarios
- Insufficient balance.
""",
        encoding="utf-8"
    )

    result = process_fsd(str(fsd_file))

    assert len(result) == 1
    assert result[0].requirement_id == "FR-001"

def test_process_fsd_with_scenarios():
    
    result = process_fsd_with_scenarios()

    assert isinstance(result, RequirementAnalysisResult)

    requirements = result.requirements
    scenarios = result.scenarios
    coverage_summary = result.coverage_summary

    total_requirements = len(requirements)
    assert coverage_summary.uncovered_requirements == len(result.uncovered_requirements)
    assert (coverage_summary.covered_requirements
            + coverage_summary.uncovered_requirements
            == coverage_summary.total_requirements
        )

    assert 0 <= coverage_summary.coverage_percentage <= 100

    assert total_requirements == 7

    for scenario in scenarios:
        assert scenario.requirement_id in {
            req.requirement_id for req in requirements
        }

