from unittest.mock import patch, MagicMock
from app.models.expense import Category
from app.services import ai_categorizer


def _mock_openai_response(text):
    """Build a minimal mock that looks like an OpenAI chat completion."""
    message = MagicMock()
    message.content = text
    choice = MagicMock()
    choice.message = message
    response = MagicMock()
    response.choices = [choice]
    return response


def test_returns_valid_category_from_ai():
    """AI returns a valid category string → parsed into Category enum."""
    with patch("app.services.ai_categorizer.openai") as mock_openai:
        mock_client = MagicMock()
        mock_openai.OpenAI.return_value = mock_client
        mock_client.chat.completions.create.return_value = _mock_openai_response("Food")

        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
            category, ai_categorized = ai_categorizer.categorize("Bought groceries")

    assert category == Category.FOOD
    assert ai_categorized is True


def test_falls_back_to_other_on_invalid_ai_response():
    """AI returns a string not in the Category enum → falls back to Other."""
    with patch("app.services.ai_categorizer.openai") as mock_openai:
        mock_client = MagicMock()
        mock_openai.OpenAI.return_value = mock_client
        mock_client.chat.completions.create.return_value = _mock_openai_response("Groceries")

        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
            category, ai_categorized = ai_categorizer.categorize("Bought groceries")

    assert category == Category.OTHER
    assert ai_categorized is False


def test_falls_back_to_other_on_exception():
    """AI call raises any exception → falls back to Other, does not crash."""
    with patch("app.services.ai_categorizer.openai") as mock_openai:
        mock_client = MagicMock()
        mock_openai.OpenAI.return_value = mock_client
        mock_client.chat.completions.create.side_effect = Exception("network error")

        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
            category, ai_categorized = ai_categorizer.categorize("Taxi to airport")

    assert category == Category.OTHER
    assert ai_categorized is False


def test_falls_back_to_other_when_no_api_key():
    """No API key set → skips AI, returns Other immediately."""
    import os
    env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    with patch.dict("os.environ", env, clear=True):
        category, ai_categorized = ai_categorizer.categorize("Some expense")

    assert category == Category.OTHER
    assert ai_categorized is False


def test_all_valid_categories_are_recognized():
    """Every Category enum value is accepted when returned by AI."""
    for cat in Category:
        with patch("app.services.ai_categorizer.openai") as mock_openai:
            mock_client = MagicMock()
            mock_openai.OpenAI.return_value = mock_client
            mock_client.chat.completions.create.return_value = _mock_openai_response(cat.value)

            with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
                category, ai_categorized = ai_categorizer.categorize("test")

        assert category == cat
        assert ai_categorized is True
