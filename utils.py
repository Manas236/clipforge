import json
from pathlib import Path
import os

# --- Constants ---
# Name of the directory to store ClipForge data within the user's home directory.
STORAGE_DIR_NAME = ".clipforge"
# Name of the JSON file where snippets will be stored.
STORAGE_FILE_NAME = "snippets.json"

# --- Utility Functions ---

def get_storage_filepath() -> Path:
    """
    Determines and returns the absolute path to the ClipForge snippets storage file.
    The file is typically located in `~/.clipforge/snippets.json` (or equivalent
    on Windows/other OS).

    Returns:
        Path: An absolute Path object representing the storage file location.
    """
    home_dir = Path.home()
    clipforge_dir = home_dir / STORAGE_DIR_NAME
    storage_filepath = clipforge_dir / STORAGE_FILE_NAME
    return storage_filepath

def load_snippets(filepath: Path) -> list:
    """
    Loads snippet data from the specified JSON file.

    Args:
        filepath (Path): The path to the JSON file from which to load data.

    Returns:
        list: A list of snippet dictionaries. Returns an empty list if the
              file does not exist, is empty, or contains malformed JSON.
    """
    if not filepath.exists():
        return []
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Ensure the loaded data is a list, as expected for snippets
            if not isinstance(data, list):
                # If the JSON isn't a list, treat it as malformed or corrupted
                return []
            return data
    except json.JSONDecodeError:
        # Handle cases where the file content is not valid JSON.
        # For a CLI tool, returning an empty list and allowing it to be
        # overwritten on the next save is often an acceptable recovery mechanism.
        return []
    except IOError as e:
        # Handle other file-related errors (e.g., permission denied, disk error).
        # In a more robust application, this error might be logged or raised.
        # For now, returning an empty list indicates failure to load.
        # print(f"Error loading snippets from {filepath}: {e}") # For debugging
        return []

def save_snippets(filepath: Path, snippets: list):
    """
    Saves the list of snippet data to the specified JSON file.
    Ensures the parent directory exists before saving.

    Args:
        filepath (Path): The path to the JSON file where data will be saved.
        snippets (list): A list of snippet dictionaries to save.
    """
    # Ensure the parent directory for the storage file exists.
    # `parents=True` creates any necessary intermediate directories.
    # `exist_ok=True` prevents an error if the directory already exists.
    filepath.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            # `indent=4` makes the JSON file human-readable.
            # `ensure_ascii=False` allows non-ASCII characters (e.g., emojis, foreign languages)
            # to be written directly without escaping, improving readability in the file.
            json.dump(snippets, f, indent=4, ensure_ascii=False)
    except IOError as e:
        # Handle file writing errors (e.g., permission denied, disk full).
        # In a real application, this error should be logged or propagated to the user.
        # print(f"Error saving snippets to {filepath}: {e}") # For debugging
        pass # Fail silently as a common utility pattern if not explicitly required to raise/log.