from app.core.config import FSD_PATH
from ai.requirement_engine.requirement_service import process_fsd


def test_process_fsd():
    result = process_fsd()

    assert len(result) == 7
    assert result[0]["requirement_id"] == "FR-001"
    assert result[-1]["requirement_id"] == "FR-007"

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
    assert result[0]["requirement_id"] == "FR-001"