import os
from src.logger import get_logger

logger = get_logger("file_loader")

SUPPORTED_EXTENSIONS = {".pdf", ".txt"}

def load_files(folder_path: str) -> list[dict]:
    """
    Scans the given folder and returns a list of supported files.
    Each item is a dict with 'file_name' and 'file_path'.
    Unsupported or unreadable files are logged and skipped.
    """

    if not os.path.exists(folder_path):
        logger.error(f"Folder not found: {folder_path}")
        return []

    if not os.path.isdir(folder_path):
        logger.error(f"Path is not a folder: {folder_path}")
        return []

    files = []

    all_entries = os.listdir(folder_path)

    if not all_entries:
        logger.warning(f"Folder is empty: {folder_path}")
        return []

    for entry in all_entries:
        full_path = os.path.join(folder_path, entry)

        # Skip subfolders
        if not os.path.isfile(full_path):
            logger.info(f"Skipping non-file entry: {entry}")
            continue

        extension = os.path.splitext(entry)[1].lower()

        if extension in SUPPORTED_EXTENSIONS:
            files.append({
                "file_name": entry,
                "file_path": full_path
            })
            logger.info(f"Queued for processing: {entry}")
        else:
            logger.warning(f"Unsupported file type, skipping: {entry}")

    logger.info(f"Total files queued: {len(files)}")
    return files