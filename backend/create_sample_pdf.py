from pathlib import Path
import fitz

Path("sample_documents").mkdir(exist_ok=True)

pdf = fitz.open()
page = pdf.new_page()

page.insert_text(
    (72, 72),
    "NEXUS GraphRAG Test Document\n\n"
    "Artificial Intelligence combines machine learning "
    "and knowledge representation.\n\n"
    "GraphRAG uses knowledge graphs to improve retrieval "
    "and provide explainable evidence paths."
)

pdf.save("sample_documents/test_document.pdf")
pdf.close()

print("Sample PDF created successfully!")
