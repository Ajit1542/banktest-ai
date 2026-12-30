from pathlib import Path
from ai.requirement_engine.document_loader import load_document
from ai.requirement_engine.requirement_extractor import extract_requirements

BASE_DIR = Path(__file__).resolve().parents[0]
file_path = BASE_DIR / "documents" / "sample_fsd" / "fund_transfer_fsd.txt"

document_text = load_document(str(file_path))
result = extract_requirements(document_text)
print(result)