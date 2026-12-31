from app.core.config import FSD_PATH
from ai.requirement_engine.document_loader import load_document
from ai.requirement_engine.requirement_extractor import extract_requirements
from ai.requirement_engine.scenario_generator import (
    generate_scenarios,
    identify_uncovered_requirements
)
from ai.requirement_engine.schemas import( 
    Requirement,
    RequirementAnalysisResult,
    CoverageSummary
)
from ai.requirement_engine.scenario_service import (
    generate_scenarios_for_requirement
)

def process_fsd(file_path: str = str(FSD_PATH)) -> list[Requirement]:
    document_text = load_document(file_path)
    requirements = extract_requirements(document_text)
    return requirements

def process_fsd_with_scenarios(file_path: str = str(FSD_PATH))->RequirementAnalysisResult:
    requirements = process_fsd(file_path)
    scenarios = []

    for requirement in requirements:
        generated = generate_scenarios_for_requirement(requirement)
        scenarios.extend(generated)
        
    uncovered_requirements = identify_uncovered_requirements(requirements,scenarios)

    total_requirements = len(requirements)
    covered_requirements = total_requirements - len(uncovered_requirements)
    if total_requirements > 0 :
        coverage_percentage = (covered_requirements / total_requirements) * 100
    else : 
        coverage_percentage = 0.0
    coverage_summary = CoverageSummary(
        total_requirements= total_requirements,
        covered_requirements=covered_requirements,
        uncovered_requirements=len(uncovered_requirements),
        coverage_percentage=round(coverage_percentage, 2)
    )
    return RequirementAnalysisResult(
        requirements= requirements,
        scenarios=scenarios,
        uncovered_requirements=uncovered_requirements,
        coverage_summary= coverage_summary
    )