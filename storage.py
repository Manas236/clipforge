import json
import os
import uuid
from datetime import datetime

class StorageManager:
    """
    Manages the storage and retrieval of snippets using a flat-file JSON structure.
    It handles loading, saving, adding, updating, and deleting snippets,
    ensuring data integrity and robust file operations.
    """

    def __init__(self, file_path: str):
        """
        Initializes the StorageManager with the path to the JSON storage file.
        Ensures the directory exists and loads existing snippets from the file.

        Args:
            file_path (str): The absolute or relative path to the JSON storage file.
        """
        self._file_path = os.path.abspath(file_path)
        self._snippets = []
        self._initialize_storage_directory()
        self._load_snippets()

    def _initialize_storage_directory(self):
        """
        Ensures that the directory for the storage file exists.
        If the directory does not exist, it will be created.
        """
        storage_dir = os.path.dirname(self._file_path)
        if storage_dir and not os.path.exists(storage_dir):
            os.makedirs(storage_dir, exist_ok=True)

    def _load_snippets(self):
        """
        Loads snippets from the JSON file into the in-memory list (`self._snippets`).
        Handles cases where the file does not exist, is empty, or contains malformed JSON
        by initializing `self._snippets` as an empty list and attempting to save an
        empty valid JSON file.
        """
        if not os.path.exists(self._file_path):
            self._snippets = []
            self._save_snippets()  # Create an empty, valid JSON file
            return

        try:
            with open(self._file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:  # Handle completely empty file
                    self._snippets = []
                else:
                    loaded_data = json.loads(content)
                    if not isinstance(loaded_data, list):
                        # Root element is not a list, which is expected for a list of snippets
                        raise json.JSONDecodeError("Root JSON element is not a list", content, 0)
                    # Basic validation for each snippet: must be a dict and have an 'id'
                    for snippet in loaded_data:
                        if not isinstance(snippet, dict) or 'id' not in snippet:
                            raise json.JSONDecodeError("Snippet object malformed or missing ID", content, 0)
                    self._snippets = loaded_data
        except FileNotFoundError:
            # This case should ideally be caught by os.path.exists, but included for robustness
            self._snippets = []
        except json.JSONDecodeError as e:
            # If JSON is corrupted or malformed, log a warning and re-initialize
            # This will overwrite the corrupted file on the next save operation.
            print(f"Warning: Storage file '{self._file_path}' is corrupted or malformed ({e}). "
                  "Initializing with an empty list of snippets.")
            self._snippets = []
            self._save_snippets() # Overwrite corrupted file with empty data
        except Exception as e:
            # Catch any other unexpected errors during file reading
            print(f"An unexpected error occurred while loading storage file '{self._file_path}': {e}. "
                  "Initializing with an empty list of snippets.")
            self._snippets = []
            self._save_snippets()

    def _save_snippets(self):
        """
        Saves the current in-memory list of snippets (`self._snippets`) to the JSON file.
        The file is formatted with an indent of 4 spaces for readability.
        """
        try:
            with open(self._file_path, 'w', encoding='utf-8') as f:
                json.dump(self._snippets, f, indent=4, ensure_ascii=False)
        except Exception as e:
            # Catch potential errors during file writing (e.g., permissions, disk full)
            print(f"Error: Could not save snippets to '{self._file_path}': {e}")

    def get_all_snippets(self) -> list[dict]:
        """
        Retrieves all stored snippets.

        Returns:
            list[dict]: A list containing all snippet dictionaries.
                        A copy of the internal list is returned to prevent direct
                        external modification of the manager's state.
        """
        return list(self._snippets)

    def add_snippet(self, content: str, description: str, tags: list[str] | None = None) -> dict:
        """
        Adds a new snippet to the storage. A unique ID, creation timestamp,
        and update timestamp are automatically generated.

        Args:
            content (str): The actual text content of the snippet.
            description (str): A descriptive text for the snippet.
            tags (list[str] | None, optional): A list of tags associated with the snippet.
                                               Tags will be made unique and stored as a list.
                                               Defaults to None, resulting in an empty list.

        Returns:
            dict: The newly created snippet dictionary, including its generated ID and timestamps.
        """
        now = datetime.now().isoformat()
        snippet = {
            "id": str(uuid.uuid4()),
            "content": content,
            "description": description,
            "tags": list(set(tags)) if tags else [],  # Ensure unique tags and a list type
            "created_at": now,
            "updated_at": now
        }
        self._snippets.append(snippet)
        self._save_snippets()
        return snippet

    def find_snippet_by_id(self, snippet_id: str) -> dict | None:
        """
        Finds a snippet by its unique identifier.

        Args:
            snippet_id (str): The ID of the snippet to find.

        Returns:
            dict | None: The snippet dictionary if a matching ID is found, otherwise None.
        """
        for snippet in self._snippets:
            if snippet.get("id") == snippet_id:
                return snippet
        return None

    def update_snippet(self, snippet_id: str, content: str | None = None,
                       description: str | None = None, tags: list[str] | None = None) -> dict | None:
        """
        Updates an existing snippet identified by its ID. Only provided fields will be updated.
        The `updated_at` timestamp will always be refreshed if any update occurs.

        Args:
            snippet_id (str): The ID of the snippet to update.
            content (str | None, optional): New content for the snippet. If None, content is unchanged.
            description (str | None, optional): New description for the snippet. If None, description is unchanged.
            tags (list[str] | None, optional): New list of tags for the snippet. If None, tags are unchanged.
                                               Tags will be made unique and stored as a list.

        Returns:
            dict | None: The updated snippet dictionary if found and modified, otherwise None.
        """
        for i, snippet in enumerate(self._snippets):
            if snippet.get("id") == snippet_id:
                updated = False
                if content is not None:
                    self._snippets[i]["content"] = content
                    updated = True
                if description is not None:
                    self._snippets[i]["description"] = description
                    updated = True
                if tags is not None:
                    self._snippets[i]["tags"] = list(set(tags))  # Ensure unique tags and list type
                    updated = True

                if updated:
                    self._snippets[i]["updated_at"] = datetime.now().isoformat()
                    self._save_snippets()
                return self._snippets[i]
        return None

    def delete_snippet(self, snippet_id: str) -> bool:
        """
        Deletes a snippet from the storage based on its unique ID.

        Args:
            snippet_id (str): The ID of the snippet to delete.

        Returns:
            bool: True if the snippet was found and successfully deleted, False otherwise.
        """
        initial_count = len(self._snippets)
        # Filter out the snippet to be deleted
        self._snippets = [s for s in self._snippets if s.get("id") != snippet_id]

        if len(self._snippets) < initial_count:
            # If the count changed, a snippet was deleted, so save the changes
            self._save_snippets()
            return True
        return False