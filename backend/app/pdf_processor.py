
import pymupdf
import re


def clean_text(text: str) -> str:
    """
    Clean extracted PDF text.
    """

    # Normalize line endings
    text = text.replace("\r\n", "\n")

    # Remove null characters
    text = text.replace("\x00", "")

    # Remove excessive spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_text_from_pdf(
    pdf_bytes: bytes,
    filename: str
) -> list:

    documents = []

    # Open PDF directly from memory
    pdf = pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    try:

        if pdf.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported yet")

        for page_number in range(pdf.page_count):

            # Extract individual page
            page = pdf.load_page(page_number)

            # Extract raw text
            extracted_text = page.get_text("text")

            # Clean extracted text
            cleaned_text = clean_text(extracted_text)

            # Skip pages without extractable text
            if not cleaned_text:
                continue

            # Store text and metadata
            documents.append({
                "text": cleaned_text,
                "metadata": {
                    "source": filename,
                    "page": page_number + 1
                }
            })

    finally:
        pdf.close()

    return documents
