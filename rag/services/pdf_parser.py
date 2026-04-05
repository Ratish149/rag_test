from pypdf import PdfReader


def extract_pdf_pages(file_path):
    reader = PdfReader(file_path)
    pages = []

    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append({
            "page_number": i,
            "text": text,
        })

    return pages
