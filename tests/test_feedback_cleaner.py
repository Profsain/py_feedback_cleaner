import os
import json
from src.feedback_cleaner import (
    clean_message,
    clean_messages_batch,
    run_pipeline,
)

def test_clean_message_basic():
    assert clean_message(" Hello!! ") == "hello"
    assert clean_message("THIS is GREAT!!!") == "this is great"
    assert clean_message(None) == "invalid"
    assert clean_message(123) == "123"

def test_clean_messages_batch():
    inputs = ["Hi!", None, "EMAIL test@domain.com"]
    cleaned = clean_messages_batch(inputs)
    assert cleaned[0] == "hi"
    assert cleaned[1] == "invalid"
    assert "<email>" in cleaned[2] or "email" in cleaned[2]

def test_run_pipeline(tmp_path):
    # create temp input file
    in_path = tmp_path / "in.json"
    out_path = tmp_path / "out.json"
    data = {"messages": ["Hello!!", None, 42]}
    in_path.write_text(json.dumps(data), encoding="utf-8")
    summary = run_pipeline(str(in_path), str(out_path))
    assert summary["n_input"] == 3
    assert os.path.exists(str(out_path))
    out_data = json.loads(out_path.read_text(encoding="utf-8"))
    assert "cleaned_messages" in out_data
    assert out_data["cleaned_messages"][0] == "hello"
