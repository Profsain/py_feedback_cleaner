import re # Regular expressions module for pattern matching
import json # JSON module for handling JSON data
from typing import List, Dict, Any, Optional


# Regex to remove non-alphanumeric characters except spaces.
# Keep basic punctuation? For now we remove emojis and special symbols.
_NON_ALPHANUMERIC_RE = re.compile(r"[^0-9a-zA-Z\s]+")

def safe_to_str(value: Any) -> Optional[str]:
    """
    Convert value to string if reasonable, otherwise return None.
    Examples:
      - numeric values -> converted to string
      - None or empty-like -> None
    """
    if value is None:
        return None
    # If it's already a string, keep it
    if isinstance(value, str):
        # treat purely whitespace as empty
        if value.strip() == "":
            return None
        return value
    # For numbers or other primitives, convert to str
    if isinstance(value, (int, float, bool)):
        return str(value)
    # For other types (list/dict/object), return None (avoid dumping complex objects)
    return None

def normalize_whitespace(text: str) -> str:
    """Collapse any sequence of whitespace characters into a single space and strip ends."""
    return re.sub(r"\s+", " ", text).strip()

def remove_special_chars(text: str) -> str:
    """
    Remove special characters (including emojis) but keep alphanumerics and spaces.
    This is conservative: if you need punctuation, adjust the regex.
    """
    return _NON_ALPHANUMERIC_RE.sub("", text)

def clean_message(raw_value: Any) -> str:
    """
    Full cleaning pipeline for a single message.
    Returns a cleaned lowercase string or the literal "invalid" if message can't be processed.
    """
    s = safe_to_str(raw_value)
    if s is None:
        return "invalid"

    # Lowercase
    s = s.lower()

    # Trim and normalize whitespace
    s = normalize_whitespace(s)

    # Remove email-like tokens (optional): replace with <email>
    s = re.sub(r"\b[\w\.-]+@[\w\.-]+\.\w+\b", "<email>", s)

    # Remove special chars (emojis, punctuation, $ etc.)
    s = remove_special_chars(s)

    # Final whitespace normalization
    s = normalize_whitespace(s)

    return s if s else "invalid"

def clean_messages_batch(messages: List[Any]) -> List[str]:
    """Clean a list of raw messages."""
    return [clean_message(m) for m in messages]

def load_json(path: str) -> Dict[str, Any]:
    """Load JSON file, raise informative errors if file/format is wrong."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("Expected top-level JSON object with a 'messages' key.")
    return data

def save_cleaned_messages(cleaned: List[str], out_path: str) -> None:
    """Save cleaned messages as JSON to out_path."""
    payload = {"cleaned_messages": cleaned}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

def run_pipeline(input_path: str, output_path: str) -> Dict[str, Any]:
    """
    Run an end-to-end pipeline: load -> clean -> save.
    Returns a dict with summary info for logging or tests.
    """
    data = load_json(input_path)
    raw_messages = data.get("messages", [])
    if not isinstance(raw_messages, list):
        raise ValueError("'messages' field must be a list.")

    cleaned = clean_messages_batch(raw_messages)
    save_cleaned_messages(cleaned, output_path)

    return {
        "n_input": len(raw_messages),
        "n_cleaned": len(cleaned),
        "output_path": output_path
    }
