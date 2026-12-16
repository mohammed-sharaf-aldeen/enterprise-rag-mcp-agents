from enterprise_assistant.chunking import chunk_text


def test_chunking_short_text():
    result = chunk_text("A short paragraph.")
    assert len(result) == 1
    assert result[0].text == "A short paragraph."


def test_chunking_splits_long_text():
    text = "A" * 600
    result = chunk_text(text)
    assert len(result) >= 2
    assert all(chunk.text for chunk in result)
