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
    Tries GSK_API_KEY first (genspark proxy), then OPENAI_API_KEY fallback.
    """
    base_url = os.environ.get("OPENAI_BASE_URL", "https://www.genspark.ai/api/llm_proxy/v1")
    
    # Try GSK_API_KEY first (proper JWT token for genspark proxy)
    api_key = os.environ.get("GSK_API_KEY")
    
    # Fallback to OPENAI_API_KEY
    if not api_key:
        api_key = os.environ.get("OPENAI_API_KEY")
    
    if not api_key:
        raise ValueError("No API key found. Set GSK_API_KEY or OPENAI_API_KEY environment variable.")
    
    return AsyncOpenAI(api_key=api_key, base_url=base_url)


async def generate_myanmar_script(
    movie_title: str,
    movie_summary: str = None,
    model: str = "gpt-5",
    max_retries: int = 3
) -> dict:
    """
    Generate a Myanmar viral TikTok/Shorts movie recap script.
    
    Args:
        movie_title: The title of the movie
        movie_summary: Optional movie summary for better context
        model: OpenAI model to use
        max_retries: Number of retries on failure
        
    Returns:
        dict: Structured script with sections
    """
    client = get_openai_client()
    user_prompt = build_user_prompt(movie_title, movie_summary)
    
    # Combine system + user prompt for reasoning models (gpt-5, o-series)
    # These models work best without system role separation
    combined_prompt = f"{SYSTEM_PROMPT}\n\n---\n\n{user_prompt}"
    
    last_error = None
    api_quota_exceeded = False
    
    for attempt in range(max_retries):
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": combined_prompt}
                ],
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
            
            # Check for error messages from proxy
            if content.startswith("Your Genspark credits") or "exhausted" in content.lower():
                api_quota_exceeded = True
                raise ValueError(f"API quota exceeded: {content}")
            
            # Parse JSON response
            script_data = parse_script_response(content)
            
            # If we got a parse error but have raw content, it means LLM didn't return JSON
            if script_data.get("parse_error") and attempt < max_retries - 1:
                await asyncio.sleep(2)
                continue
                
            script_data["input_title"] = movie_title
            if movie_summary:
                script_data["movie_summary_provided"] = True
            
            return script_data
            
        except ValueError as e:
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
            if attempt < max_retries - 1:
                await asyncio.sleep(2)
            continue
    
    # Final fallback to mock scripts
    mock = get_mock_script(movie_title)
    if mock:
        mock["input_title"] = movie_title
        mock["is_demo"] = True
        return mock
    
    raise Exception(f"Failed after {max_retries} attempts. Last error: {last_error}")


def parse_script_response(content: str) -> dict:
    """Parse and validate the LLM response."""
    # Try direct JSON parse first
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass
    
    # Try to extract JSON from markdown code blocks
    json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', content)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass
    
    # Try to find JSON object in text
    json_match = re.search(r'\{[\s\S]*\}', content)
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
            "hook": {"duration": "5-8 sec", "text": content[:200] if content else "", "style_note": ""},
            "setup": {"duration": "10-15 sec", "text": "", "style_note": ""},
            "conflict": {"duration": "10-15 sec", "text": "", "style_note": ""},
            "twist": {"duration": "5-10 sec", "text": "", "style_note": ""},
            "cliffhanger": {"duration": "5-8 sec", "text": "", "style_note": ""}
        },
        "hashtags": [],
        "viral_score": "N/A",
        "parse_error": True
    }
