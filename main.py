import argparse
import os
from src.file_loader import load_files
from src.text_extractor import extract_text
from src.llm_processor import process_document
from src.validator import validate_result
from src.output_writer import write_output
from src.logger import get_logger

logger = get_logger("main")

def run_pipeline(input_folder: str, output_path: str) -> None:

    logger.info("=" * 50)
    logger.info("AI Document Processing Pipeline Started")
    logger.info("=" * 50)

    # Step 1: Load files
    files = load_files(input_folder)
    if not files:
        logger.error("No valid files found. Exiting.")
        return

    results = []
    processed = 0
    failed = 0
    skipped = 0

    # Step 2: Process each file
    for file in files:
        file_name = file["file_name"]
        file_path = file["file_path"]

        logger.info(f"Processing: {file_name}")

        # Step 2a: Extract text
        text = extract_text(file_path, file_name)

        if text is None:
            logger.warning(f"Skipping {file_name} — could not extract text.")
            results.append({
                "file": file_name,
                "doc_type": None,
                "extracted_fields": {},
                "summary": None,
                "confidence": None,
                "errors": ["Could not extract text from file"],
                "status": "skipped"
            })
            skipped += 1
            continue

        # Step 2b: LLM processing
        llm_result = process_document(text, file_name)

        if llm_result is None:
            logger.error(f"LLM processing failed for: {file_name}")
            results.append({
                "file": file_name,
                "doc_type": None,
                "extracted_fields": {},
                "summary": None,
                "confidence": "low",
                "errors": ["LLM processing failed"],
                "status": "failed"
            })
            failed += 1
            continue

        # Step 2c: Validate fields
        validation_errors = validate_result(llm_result, file_name)

        # Step 2d: Build final result object
        results.append({
            "file": file_name,
            "doc_type": llm_result.get("doc_type"),
            "extracted_fields": llm_result.get("extracted_fields", {}),
            "summary": llm_result.get("summary"),
            "confidence": llm_result.get("confidence"),
            "errors": validation_errors,
            "status": "processed"
        })
        processed += 1

    # Step 3: Write output
    write_output(results, output_path)

    # Step 4: Final summary
    logger.info("=" * 50)
    logger.info(f"Pipeline Complete")
    logger.info(f"Processed : {processed}")
    logger.info(f"Skipped   : {skipped}")
    logger.info(f"Failed    : {failed}")
    logger.info(f"Total     : {len(files)}")
    logger.info(f"Output    : {output_path}")
    logger.info("=" * 50)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Document Processing Pipeline")
    parser.add_argument(
        "--input",
        type=str,
        default="./docs",
        help="Path to folder containing documents (default: ./docs)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="./output/results.json",
        help="Path for output JSON file (default: ./output/results.json)"
    )

    args = parser.parse_args()
    run_pipeline(args.input, args.output)