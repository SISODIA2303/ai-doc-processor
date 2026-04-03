import pdfplumber
from src.logger import get_logger

logger = get_logger("text_extractor")

def extract_text(file_path: str, file_name: str) -> str | None:
    """
    Extracts raw text from a PDF or TXT file.
    Returns the text as a string, or None if extraction fails.
    """

    extension = file_name.split(".")[-1].lower()

    if extension == "txt":
        return extract_from_txt(file_path, file_name)
    elif extension == "pdf":
        return extract_from_pdf(file_path, file_name)
    else:
        logger.warning(f"No extractor available for: {file_name}")
        return None


def extract_from_txt(file_path: str, file_name: str) -> str | None:
    """Reads a plain text file and returns its contents."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read().strip()

        if not text:
            logger.warning(f"Empty text file: {file_name}")
            return None

        logger.info(f"Text extracted from TXT: {file_name}")
        return text

    except Exception as e:
        logger.error(f"Failed to read TXT file {file_name}: {e}")
        return None


def extract_from_pdf(file_path: str, file_name: str) -> str | None:
    """Extracts text from all pages of a PDF using pdfplumber."""
    try:
        full_text = []

        with pdfplumber.open(file_path) as pdf:
            if len(pdf.pages) == 0:
                logger.warning(f"PDF has no pages: {file_name}")
                return None

            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text()

                if page_text:
                    full_text.append(page_text.strip())
                else:
                    logger.warning(f"No text on page {i+1} of {file_name} (possibly scanned)")

        if not full_text:
            logger.warning(f"No text extracted from PDF: {file_name}")
            return None

        logger.info(f"Text extracted from PDF: {file_name}")
        return "\n".join(full_text)

    except Exception as e:
        logger.error(f"Failed to read PDF {file_name}: {e}")
        return None