import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Any

# --- Constants ---

# Default filename for the JSON storage.
STORAGE_FILENAME = "snippets.json"

# Determines the default storage path.
# By default, it uses the current working directory.
# This path can be overridden by the CLIPFORGE_STORAGE_PATH environment variable.
DEFAULT_STORAGE_PATH = os.environ.get("CLIPFORGE_STORAGE_PATH", os.path.join(os.getcwd(), STORAGE_FILENAME))

# --- Internal Helpers ---

def _get_storage_path() -> str:
    """
    Determines the absolute path to the storage file and ensures its directory exists.

    Returns:
        The absolute path to the ClipForge snippets JSON file.
    """
    storage_dir = os.path.dirname(DEFAULT_STORAGE_PATH)
    if storage_dir and not os.path.exists(storage_dir):
        os.makedirs(storage_dir)
    return DEFAULT_STORAGE_PATH

def _load_snippets() -> List[Dict[str, Any]]:
    """
    Loads all snippets from the JSON storage file.

    Handles cases where the file does not exist, is empty, or contains invalid JSON.

    Returns:
        A list of dictionaries, where each dictionary represents a snippet.
        Returns an empty list if no snippets are found or an error occurs.
    """
    storage_path = _get_storage_path()
    if not os.path.exists(storage_path):
        return []

    try:
        with open(storage_path, 'r', encoding='utf-8') as f:
            content = f.read()
            if not content.strip():  # Handle empty file or file with only whitespace
                return []
            return json.loads(content)
    except json.JSONDecodeError:
        print(f"Warning: The storage file '{storage_path}' contains invalid JSON. Starting with an empty snippet list.")
        return []
    except Exception as e:
        print(f"Error loading snippets from '{storage_path}': {e}. Starting with an empty snippet list.")
        return []

def _save_snippets(snippets: List[Dict[str, Any]]):
    """
    Saves the current list of snippets to the JSON storage file.

    Args:
        snippets: The list of snippet dictionaries to save.
    """
    storage_path = _get_storage_path()
    try:
        with open(storage_path, 'w', encoding='utf-8') as f:
            json.dump(snippets, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving snippets to '{storage_path}': {e}")

def _get_next_id(snippets: List[Dict[str, Any]]) -> int:
    """
    Calculates the next available unique integer ID for a new snippet.

    Args:
        snippets: The current list of all snippet dictionaries.

    Returns:
        The next integer ID to be used.
    """
    if not snippets:
        return 1
    # Find the maximum ID among existing snippets and increment it
    max_id = max(s.get('id', 0) for s in snippets)
    return max_id + 1

def _normalize_tags(tags: Optional[List[str]]) -> List[str]:
    """
    Normalizes a list of tags: strips whitespace, converts to lowercase,
    removes duplicates, and sorts them.

    Args:
        tags: An optional list of tag strings.

    Returns:
        A sorted list of unique, lowercase tag strings.
    """
    if not tags:
        return []
    # Strip whitespace, convert to lowercase, remove empty tags, convert to set for uniqueness, then sort
    normalized = sorted(list(set(tag.strip().lower() for tag in tags if tag.strip())))
    return normalized

# --- Public API Functions ---

def add_snippet(content: str, description: str, tags: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Adds a new text snippet to the ClipForge collection.

    Args:
        content: The actual text, code, or command of the snippet.
        description: A brief, descriptive text for the snippet.
        tags: An optional list of strings to categorize the snippet.

    Returns:
        The newly created snippet dictionary, including its assigned ID and timestamps.
    """
    snippets = _load_snippets()
    new_id = _get_next_id(snippets)
    now = datetime.now().isoformat()
    normalized_tags = _normalize_tags(tags)

    new_snippet = {
        "id": new_id,
        "content": content,
        "description": description,
        "tags": normalized_tags,
        "created_at": now,
        "updated_at": now,
    }
    snippets.append(new_snippet)
    _save_snippets(snippets)
    return new_snippet

def list_snippets() -> List[Dict[str, Any]]:
    """
    Retrieves all stored snippets from the collection.

    Returns:
        A list of all snippet dictionaries. The list might be empty if no snippets
        are stored or an error occurred during loading.
    """
    return _load_snippets()

def search_snippets(keyword: Optional[str] = None, tags: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """
    Searches for snippets based on a keyword in their content or description,
    and/or by matching tags.

    Args:
        keyword: An optional string to search within the `content` and `description`
                 fields. The search is case-insensitive.
        tags: An optional list of tags. Snippets will match if they have *any*
              of the provided tags. The tag comparison is case-insensitive.

    Returns:
        A list of snippet dictionaries that match all specified search criteria.
        Returns an empty list if no matches are found.
    """
    snippets = _load_snippets()
    results = []

    # Normalize search criteria for consistent comparison
    normalized_search_tags = _normalize_tags(tags) if tags else []
    lower_keyword = keyword.lower() if keyword else None

    for snippet in snippets:
        match_keyword = False
        match_tags = False

        # Check for keyword match
        if lower_keyword:
            if lower_keyword in snippet.get("content", "").lower() or \
               lower_keyword in snippet.get("description", "").lower():
                match_keyword = True
        else:
            match_keyword = True  # If no keyword is provided, this criterion is met

        # Check for tags match
        if normalized_search_tags:
            snippet_tags = set(snippet.get("tags", []))  # Get snippet's tags as a set for efficient lookup
            if any(search_tag in snippet_tags for search_tag in normalized_search_tags):
                match_tags = True
        else:
            match_tags = True  # If no tags are provided, this criterion is met

        # A snippet is a match only if it satisfies all specified criteria
        if match_keyword and match_tags:
            results.append(snippet)

    return results

def get_snippet(snippet_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieves a single snippet by its unique integer ID.

    Args:
        snippet_id: The `id` of the snippet to retrieve.

    Returns:
        The snippet dictionary if a snippet with the given ID is found, otherwise None.
    """
    snippets = _load_snippets()
    for snippet in snippets:
        if snippet.get("id") == snippet_id:
            return snippet
    return None

def update_snippet(
    snippet_id: int,
    content: Optional[str] = None,
    description: Optional[str] = None,
    tags: Optional[List[str]] = None
) -> Optional[Dict[str, Any]]:
    """
    Updates an existing snippet's content, description, and/or tags.

    Only fields for which a non-None value is provided will be updated.
    The `updated_at` timestamp will be automatically refreshed.

    Args:
        snippet_id: The `id` of the snippet to update.
        content: The new content for the snippet. If None, content is not changed.
        description: The new description for the snippet. If None, description is not changed.
        tags: The new list of tags for the snippet. If None, tags are not changed.

    Returns:
        The updated snippet dictionary if found and successfully updated, otherwise None.
    """
    snippets = _load_snippets()
    updated_snippet = None
    for i, snippet in enumerate(snippets):
        if snippet.get("id") == snippet_id:
            if content is not None:
                snippets[i]["content"] = content
            if description is not None:
                snippets[i]["description"] = description
            if tags is not None:
                snippets[i]["tags"] = _normalize_tags(tags)
            snippets[i]["updated_at"] = datetime.now().isoformat()
            updated_snippet = snippets[i]
            break

    if updated_snippet:
        _save_snippets(snippets)
    return updated_snippet

def delete_snippet(snippet_id: int) -> bool:
    """
    Deletes a snippet from the collection based on its ID.

    Args:
        snippet_id: The `id` of the snippet to delete.

    Returns:
        True if the snippet was found and successfully deleted, False otherwise.
    """
    snippets = _load_snippets()
    initial_count = len(snippets)
    
    # Filter out the snippet to be deleted
    updated_snippets = [s for s in snippets if s.get("id") != snippet_id]

    if len(updated_snippets) < initial_count:  # Check if a snippet was actually removed
        _save_snippets(updated_snippets)
        return True
    return False

def get_storage_path() -> str:
    """
    Returns the absolute file path where ClipForge stores its snippets.

    This can be useful for users who want to know where their data is located.

    Returns:
        The absolute path to the ClipForge snippets JSON file.
    """
    return _get_storage_path()