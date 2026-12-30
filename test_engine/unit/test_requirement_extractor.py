import pytest
from app.core.config import FSD_PATH
from ai.requirement_engine.document_loader import load_document
from ai.requirement_engine.requirement_extractor import extract_requirements
    


def test_extract_requirements():
    file_path = FSD_PATH

    document_text = load_document(str(file_path))
    requirements = extract_requirements(document_text)
    assert len(requirements) == 7
    assert requirements[0]["requirement_id"] == "FR-001"
    assert requirements[0]["title"] == "Account Validation"
    assert requirements[6]["requirement_id"] == "FR-007"
    assert requirements[6]["title"] == "Duplicate Transaction Prevention"

    assert "Expected Error Scenarios" not in requirements[6]["description"]

def test_missing_functional_requirements_section():
    document_text = """
    # Functional Specification Document

    ### 3. Expected Error Scenarios
    - Invalid account
    """
    with pytest.raises(ValueError, match="Functional Requirements"):
        extract_requirements(document_text)

def test_missing_expected_error_section():
    document_text = """
    ### 2. Functional Requirements

    **FR-001: Account Validation**
    Both accounts must exist.
    """
    with pytest.raises(ValueError, match="Expected Error"):
        extract_requirements(document_text)

def test_invalid_section_order():
    document_text = """
    ### 3. Expected Error Scenarios
    - Invalid account

    ### 2. Functional Requirements
    **FR-001: Account Validation**
    Both accounts must exist.
    """
    with pytest.raises(ValueError, match="section order"):
            extract_requirements(document_text)
            
def test_no_functional_requirements():
    document_text = """
    ### 2. Functional Requirements

    No requirements have been documented.

    ### 3. Expected Error Scenarios
    - Invalid account
    """

    requirements = extract_requirements(document_text)

    assert requirements == []