import os
import json
from src.logger import get_logger

logger = get_logger("output_writer")

def write_output(results: list[dict], output_path: str) -> None:
    """
    Writes the list of processed document results to a JSON file.
    """

    try:
        # Make sure output folder exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        logger.info(f"Output written to: {output_path}")

    except Exception as e:
        logger.error(f"Failed to write output file: {e}")