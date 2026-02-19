import logging
import os
import openai
from app.models.expense import Category

logger = logging.getLogger(__name__)

VALID_CATEGORIES = {c.value for c in Category}

SYSTEM_PROMPT = """You are an expense categorization assistant.
Given an expense description, respond with exactly one category from this list:
Food, Transport, Entertainment, Health, Shopping, Utilities, Other

Rules:
- Respond with the category name only. No explanation, no punctuation.
- If unsure, respond with: Other
"""


def categorize(description):
    """
    Ask GPT to categorize an expense description.
    Returns a (Category, ai_categorized) tuple.
    Falls back to (Category.OTHER, False) on any failure.
    """
    if not os.environ.get("OPENAI_API_KEY"):
        logger.warning("OPENAI_API_KEY not set — skipping AI categorization")
        return Category.OTHER, False

    try:
        client = openai.OpenAI(timeout=5.0)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            max_tokens=10,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": description},
            ],
        )
        raw = response.choices[0].message.content.strip()
        logger.info("AI categorization: '%s' → '%s'", description, raw)

        if raw not in VALID_CATEGORIES:
            logger.warning(
                "AI returned invalid category '%s' for '%s' — falling back to Other",
                raw,
                description,
            )
            return Category.OTHER, False

        return Category(raw), True

    except Exception as exc:
        logger.error(
            "AI categorization failed for '%s': %s — falling back to Other",
            description,
            exc,
        )
        return Category.OTHER, False
