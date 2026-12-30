from pathlib import Path
import fitz
from docx import Document


class DocumentParser:

    def extract_pdf(self, file_path: str) -> str:
        text = []

        with fitz.open(file_path) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                page_text = page.get_text("text")

                if page_text.strip():
                    text.append(
                        f"\n[Page {page_number}]\n{page_text}"
                    )

        return "\n".join(text).strip()

    def extract_docx(self, file_path: str) -> str:
        document = Document(file_path)

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(paragraphs).strip()

    def extract_txt(self, file_path: str) -> str:
        return Path(file_path).read_text(
            encoding="utf-8",
            errors="replace"
        ).strip()

    def extract(self, file_path: str) -> str:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        extension = path.suffix.lower()

        if extension == ".pdf":
            return self.extract_pdf(file_path)

        elif extension == ".docx":
            return self.extract_docx(file_path)

        elif extension == ".txt":
            return self.extract_txt(file_path)

        else:
            raise ValueError(
                f"Unsupported file format: {extension}"
            )


document_parser = DocumentParser()
