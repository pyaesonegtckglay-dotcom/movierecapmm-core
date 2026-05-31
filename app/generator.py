"""
Myanmar Movie Short Script Generator - Core Logic
"""
import json
import os
import re
import asyncio
from openai import AsyncOpenAI
from app.prompt import SYSTEM_PROMPT, build_user_prompt
from app.mock_scripts import get_mock_script


def get_openai_client() -> AsyncOpenAI:
    """Initialize OpenAI client from environment.
    Supports both Genspark proxy and standard OpenAI API.
    """
    # Get base URL - strip trailing /chat/completions if mistakenly set
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    # Normalize: remove trailing slash and /chat/completions suffix
    base_url = base_url.rstrip("/")
    if base_url.endswith("/chat/completions"):
        base_url = base_url[: -len("/chat/completions")]
    if base_url.endswith("/chat"):
        base_url = base_url[: -len("/chat")]

    # Try GSK_API_KEY first (Genspark proxy JWT token)
    api_key = os.environ.get("GSK_API_KEY")

    # Fallback to OPENAI_API_KEY
    if not api_key:
        api_key = os.environ.get("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "No API key found. Set GSK_API_KEY or OPENAI_API_KEY environment variable."
        )

    return AsyncOpenAI(api_key=api_key, base_url=base_url)


def get_default_model() -> str:
    """Get the default model name from env or fallback."""
    return os.environ.get("DEFAULT_MODEL", "gpt-4o-mini")


async def generate_myanmar_script(
    movie_title: str,
    movie_summary: str = None,
    model: str = None,
    max_retries: int = 3,
) -> dict:
    """
    Generate a Myanmar viral TikTok/Shorts movie recap script.

    Args:
        movie_title: The title of the movie
        movie_summary: Optional movie summary for better context
        model: LLM model to use (defaults to DEFAULT_MODEL env or gpt-4o-mini)
        max_retries: Number of retries on failure

    Returns:
        dict: Structured script with sections
    """
    if not model or model in ("gpt-5", ""):
        model = get_default_model()

    client = get_openai_client()
    user_prompt = build_user_prompt(movie_title, movie_summary)

    # Combine system + user prompt into a single user message
    # (works reliably with all model types including o-series)
    combined_prompt = f"{SYSTEM_PROMPT}\n\n---\n\n{user_prompt}"

    last_error = None
    api_quota_exceeded = False

    for attempt in range(max_retries):
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": combined_prompt}],
                max_tokens=4000,
            )

            content = response.choices[0].message.content
            if content:
                content = content.strip()

            if not content:
                if attempt < max_retries - 1:
                    await asyncio.sleep(2)
                    continue
                raise ValueError("Empty response from model")

            # Check for quota/credit exhaustion messages from proxy
            content_lower = content.lower()
            if (
                "your genspark credits" in content_lower
                or "exhausted" in content_lower
                or "quota exceeded" in content_lower
                or "insufficient_quota" in content_lower
            ):
                api_quota_exceeded = True
                raise ValueError(f"API quota exceeded: {content}")

            # Parse JSON response
            script_data = parse_script_response(content)

            # If parse failed and we have retries left, retry
            if script_data.get("parse_error") and attempt < max_retries - 1:
                await asyncio.sleep(2)
                continue

            script_data["input_title"] = movie_title
            if movie_summary:
                script_data["movie_summary_provided"] = True

            return script_data

        except ValueError as e:
            last_error = e
            if api_quota_exceeded:
                # Try mock scripts as fallback
                mock = get_mock_script(movie_title)
                if mock:
                    mock["input_title"] = movie_title
                    mock["is_demo"] = True
                    if movie_summary:
                        mock["movie_summary_provided"] = True
                    return mock
            raise

        except Exception as e:
            last_error = e
            error_str = str(e).lower()
            # Detect quota/auth errors that won't benefit from retrying
            if any(
                kw in error_str
                for kw in ("insufficient_quota", "rate_limit", "invalid_api_key", "401", "403")
            ):
                # Try mock fallback
                mock = get_mock_script(movie_title)
                if mock:
                    mock["input_title"] = movie_title
                    mock["is_demo"] = True
                    if movie_summary:
                        mock["movie_summary_provided"] = True
                    return mock
                raise Exception(f"API error: {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(2 * (attempt + 1))
            continue

    # Final fallback to mock scripts
    mock = get_mock_script(movie_title)
    if mock:
        mock["input_title"] = movie_title
        mock["is_demo"] = True
        return mock

    raise Exception(f"Script generation failed after {max_retries} attempts. Last error: {last_error}")


def parse_script_response(content: str) -> dict:
    """Parse and validate the LLM response."""
    # Try direct JSON parse first
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # Try to extract JSON from markdown code blocks
    json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", content)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    # Try to find JSON object in text
    json_match = re.search(r"\{[\s\S]*\}", content)
    if json_match:
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass

    # Fallback: return raw content wrapped in structure
    return {
        "movie_title": "Unknown",
        "total_duration": "45",
        "raw_script": content,
        "sections": {
            "hook": {
                "duration": "5-8 sec",
                "text": content[:200] if content else "",
                "style_note": "",
            },
            "setup": {"duration": "10-15 sec", "text": "", "style_note": ""},
            "conflict": {"duration": "10-15 sec", "text": "", "style_note": ""},
            "twist": {"duration": "5-10 sec", "text": "", "style_note": ""},
            "cliffhanger": {"duration": "5-8 sec", "text": "", "style_note": ""},
        },
        "hashtags": [],
        "viral_score": "N/A",
        "parse_error": True,
    }
