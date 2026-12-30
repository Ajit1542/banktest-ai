import re
from ai.requirement_engine.schemas import Requirement

def extract_requirements(document_text: str) -> list[Requirement]:
    requirements = []

    # 1. Validate section headings
    if "### 2. Functional Requirements" not in document_text:
        raise ValueError("Functional Requirements are missing")
    
    if "### 3. Expected Error Scenarios" not in document_text:
        raise ValueError("Expected Error Scenarios are missing")

    functional_position = document_text.find("### 2. Functional Requirements")
    error_position = document_text.find("### 3. Expected Error Scenarios")
    if functional_position > error_position:
        raise ValueError("Invalid section order")
    
    # 2. Extract functional requirements section
    parts = document_text.split("### 2. Functional Requirements", 1)
    functional_section = parts[1].split("### 3. Expected Error Scenarios", 1)[0]

    # 3. regex to functional_section
    pattern = r"\*\*(FR-\d+):\s*(.*?)\*\*"
    
    matches = list(re.finditer(pattern, functional_section))
    
    for index, match in enumerate(matches):
        requirement_id = match.group(1).strip()
        title = match.group(2).strip()
        start_position = match.end()
    
        if index + 1 < len(matches):
            next_match = matches[index + 1]
            end_position = next_match.start()
        else:
            end_position = len(functional_section)
    
        description = functional_section[start_position:end_position].strip()
        requirements.append(
            Requirement(
                requirement_id=requirement_id,
                title=title,
                description=description
                )
        )
    return requirements

