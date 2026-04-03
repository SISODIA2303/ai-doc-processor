import os
import json
from groq import Groq
from dotenv import load_dotenv
from src.logger import get_logger

load_dotenv()
logger = get_logger("llm_processor")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a document analysis AI. Your job is to:
1. Detect the document type (invoice, contract, report, or generic)
2. Extract relevant structured fields based on the document type
3. Generate a concise 2-4 sentence summary

You must ALWAYS respond with valid JSON only. No explanation, no markdown, no backticks.
For any missing field, use null. Never use "N/A" or empty strings for missing values.

Return this exact structure:
{
    "doc_type": "invoice | contract | report | generic",
    "extracted_fields": {},
    "summary": "2-4 sentence summary here",
    "confidence": "high | medium | low"
}

Field schemas by document type:

invoice:
{
    "vendor_name": null,
    "invoice_date": null,
    "due_date": null,
    "total_amount": null,
    "line_items": []
}

contract:
{
    "parties": [],
    "effective_date": null,
    "termination_date": null,
    "key_obligations": []
}

report:
{
    "title": null,
    "author": null,
    "date": null,
    "key_findings": []
}

generic:
{
    "title": null,
    "date": null,
    "key_points": []
}
"""

def process_document(text: str, file_name: str) -> dict | None:
    """
    Sends extracted text to Groq (Llama 3) and returns structured data.
    Retries once with a stricter prompt if response is malformed.
    """

    for attempt in range(1, 3):
        try:
            logger.info(f"Sending to Groq (attempt {attempt}): {file_name}")

            user_prompt = f"""Analyze this document and return the JSON structure.
Document filename: {file_name}

--- DOCUMENT START ---
{text[:4000]}
--- DOCUMENT END ---

Remember: Return ONLY valid JSON. No extra text. No markdown. No backticks."""

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1
            )

            raw = response.choices[0].message.content.strip()

            # Strip markdown fences if model adds them
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
                raw = raw.strip()

            parsed = json.loads(raw)

            required_keys = {"doc_type", "extracted_fields", "summary", "confidence"}
            if not required_keys.issubset(parsed.keys()):
                raise ValueError(f"Missing keys: {required_keys - parsed.keys()}")

            logger.info(f"Successfully processed: {file_name} | type: {parsed['doc_type']} | confidence: {parsed['confidence']}")
            return parsed

        except json.JSONDecodeError as e:
            logger.warning(f"Malformed JSON on attempt {attempt} for {file_name}: {e}")

        except ValueError as e:
            logger.warning(f"Invalid structure on attempt {attempt} for {file_name}: {e}")

        except Exception as e:
            logger.error(f"Unexpected error on attempt {attempt} for {file_name}: {e}")
            break

    logger.error(f"All attempts failed for: {file_name}. Marking as low_confidence.")
    return {
        "doc_type": "unknown",
        "extracted_fields": {},
        "summary": None,
        "confidence": "low"
    }