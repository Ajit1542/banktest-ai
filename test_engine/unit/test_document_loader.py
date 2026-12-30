import pytest
from ai.requirement_engine.document_loader import load_document


def test_load_document_valid_text_file(tmp_path):
    sample_file = tmp_path/"sample_fsd.txt"
    expected_content = "Hello, this is a test document."
    sample_file.write_text(expected_content, encoding="utf-8")
    result = load_document(str(sample_file))
    assert result == expected_content

def test_load_document_missing_file(tmp_path):
    missing_file = tmp_path / "does_not_exist.txt"

    with pytest.raises(FileNotFoundError, match="File not found"):
        load_document(str(missing_file))


def test_load_document_directory_path_raises_value_error(tmp_path):
    sub_dir = tmp_path / "nested_folder"
    sub_dir.mkdir()

    with pytest.raises(ValueError, match="Path is not a file"):
        load_document(str(sub_dir))


def test_load_document_unsupported_pdf_raises_value_error(tmp_path):
    pdf_file = tmp_path / "document.pdf"
    pdf_file.write_bytes(b"%PDF-1.4 dummy content")

    with pytest.raises(ValueError, match="Unsupported file format: .pdf"):
        load_document(str(pdf_file))