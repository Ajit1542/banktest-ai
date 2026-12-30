from app.core.config import FSD_PATH
from ai.requirement_engine.document_loader import load_document
from ai.requirement_engine.requirement_extractor import extract_requirements


def process_fsd(file_path: str = str(FSD_PATH)) -> list[dict]:
    document_text = load_document(file_path)
    requirements = extract_requirements(document_text)
    return requirements