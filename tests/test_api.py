"""
E2E Tests for Myanmar Movie Script Generator
Tests 5 different movie titles through the API
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.api import app

client = TestClient(app)

# ===== Test Movies =====
TEST_MOVIES = [
    {
        "title": "Train to Busan",
        "description": "Korean zombie thriller"
    },
    {
        "title": "Parasite",
        "description": "Korean class drama"
    },
    {
        "title": "Avengers: Endgame",
        "description": "Marvel superhero epic"
    },
    {
        "title": "Titanic",
        "description": "Classic romance tragedy"
    },
    {
        "title": "The Conjuring",
        "description": "Horror supernatural"
    }
]


# ===== Health Check =====
def test_health_check():
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "myanmar-movie-script-generator"
    print("✅ Health check passed")


# ===== Examples Endpoint =====
def test_get_examples():
    """Test examples endpoint returns 5 movies."""
    response = client.get("/api/examples")
    assert response.status_code == 200
    data = response.json()
    assert "examples" in data
    assert len(data["examples"]) == 5
    print(f"✅ Examples endpoint returned {len(data['examples'])} movies")


# ===== Home Page =====
def test_home_page():
    """Test home page loads."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Myanmar" in response.text or "script" in response.text.lower()
    print("✅ Home page loaded successfully")


# ===== Validation Tests =====
def test_empty_title_rejected():
    """Test that empty title returns error."""
    response = client.post("/api/generate", json={"movie_title": ""})
    assert response.status_code == 422  # Validation error
    print("✅ Empty title correctly rejected")


def test_missing_title_rejected():
    """Test that missing title field returns error."""
    response = client.post("/api/generate", json={})
    assert response.status_code == 422
    print("✅ Missing title correctly rejected")


# ===== Script Generation Tests - 5 Movies =====
@pytest.mark.parametrize("movie", TEST_MOVIES)
def test_generate_script(movie):
    """Test script generation for each of the 5 test movies."""
    print(f"\n🎬 Testing: {movie['title']} ({movie['description']})")
    
    response = client.post(
        "/api/generate",
        json={"movie_title": movie["title"]},
        timeout=60
    )
    
    assert response.status_code == 200, f"Failed for {movie['title']}: {response.text}"
    
    data = response.json()
    
    # Check top-level structure
    assert "sections" in data, "Response missing 'sections'"
    assert "movie_title" in data, "Response missing 'movie_title'"
    
    sections = data["sections"]
    
    # Check all 5 required sections exist
    required_sections = ["hook", "setup", "conflict", "twist", "cliffhanger"]
    for section in required_sections:
        assert section in sections, f"Missing section: {section}"
        assert sections[section].get("text"), f"Empty text in section: {section}"
    
    # Check text is in Myanmar language (contains Myanmar Unicode characters)
    all_text = " ".join([
        sections[s].get("text", "") 
        for s in required_sections
    ])
    
    has_myanmar = any('\u1000' <= c <= '\u109f' for c in all_text)
    assert has_myanmar, f"Script doesn't appear to contain Myanmar text for '{movie['title']}'"
    
    # Check duration
    assert data.get("total_duration"), "Missing total_duration"
    
    print(f"  ✅ Title: {data.get('movie_title')}")
    print(f"  ✅ Duration: ~{data.get('total_duration')} seconds")
    print(f"  ✅ All 5 sections present with Myanmar text")
    print(f"  📌 Hook preview: {sections['hook']['text'][:80]}...")


# ===== With Summary Test =====
def test_generate_with_summary():
    """Test script generation with optional summary provided."""
    response = client.post(
        "/api/generate",
        json={
            "movie_title": "Train to Busan",
            "movie_summary": "A father and daughter travel by train to Busan during a zombie outbreak in South Korea."
        },
        timeout=60
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data.get("movie_summary_provided") == True
    assert "sections" in data
    print("✅ Generation with summary works correctly")


# ===== API Docs =====
def test_api_docs_accessible():
    """Test that API documentation is accessible."""
    response = client.get("/docs")
    assert response.status_code == 200
    print("✅ API docs (/docs) accessible")


# ===== Script Quality Test =====
def test_script_quality_train_to_busan():
    """Deep quality test for Train to Busan script."""
    response = client.post(
        "/api/generate",
        json={"movie_title": "Train to Busan"},
        timeout=60
    )
    
    assert response.status_code == 200
    data = response.json()
    sections = data["sections"]
    
    # Hook should be short and punchy
    hook_text = sections["hook"]["text"]
    assert len(hook_text) > 10, "Hook text too short"
    assert len(hook_text) < 500, "Hook text too long for 5-8 seconds"
    
    # Each section should have duration info
    for sec_name in ["hook", "setup", "conflict", "twist", "cliffhanger"]:
        sec = sections[sec_name]
        assert sec.get("duration"), f"Missing duration for {sec_name}"
    
    # Total duration should be 30-60 seconds (as string)
    duration_str = str(data.get("total_duration", "0"))
    duration_num = int(''.join(filter(str.isdigit, duration_str.split('-')[0])))
    assert 20 <= duration_num <= 70, f"Duration out of range: {duration_str}"
    
    print(f"✅ Script quality test passed for Train to Busan")
    print(f"   Hook: {hook_text[:100]}...")
