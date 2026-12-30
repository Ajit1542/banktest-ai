from pathlib import Path


def load_document(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not path.is_file():
        raise ValueError(f"Path is not a file: {file_path}")

    ext = path.suffix.lower()

    if ext == ".txt":
        return path.read_text(
            encoding="utf-8",
            errors="replace"
        ).strip()

    raise ValueError(f"Unsupported file format: {ext}")