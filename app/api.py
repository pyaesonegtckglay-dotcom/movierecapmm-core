"""
FastAPI Application - Myanmar Movie Short Script Generator
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import os
import logging

from app.models import ScriptRequest, ScriptResponse, ErrorResponse, HealthResponse
from app.generator import generate_myanmar_script, get_default_model

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Myanmar Movie Short Script Generator",
    description="Generate viral Myanmar TikTok/Shorts movie recap scripts using AI",
    version="1.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files and templates
_base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
static_path = os.path.join(_base_dir, "static")
templates_path = os.path.join(_base_dir, "templates")

if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")

templates = Jinja2Templates(directory=templates_path)


@app.get("/", response_class=HTMLResponse, tags=["UI"])
async def home(request: Request):
    """Serve the main UI page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.1.0",
        service="myanmar-movie-script-generator",
    )


@app.post(
    "/api/generate",
    response_model=ScriptResponse,
    tags=["Script Generator"],
    summary="Generate Myanmar TikTok Script",
    description="Generate a viral Myanmar TikTok/Shorts movie recap script from a movie title",
)
async def generate_script(request: ScriptRequest):
    """
    Generate a Myanmar viral movie recap script.

    - **movie_title**: The title of the movie (required)
    - **movie_summary**: Optional summary to improve script quality
    - **model**: LLM model to use (default: from DEFAULT_MODEL env, falls back to gpt-4o-mini)
    """
    try:
        # Use model from request; if it's the old "gpt-5" placeholder, reset to None
        model = request.model
        if model == "gpt-5":
            model = None

        logger.info(f"Generating script for: {request.movie_title!r}, model={model or get_default_model()}")

        script = await generate_myanmar_script(
            movie_title=request.movie_title,
            movie_summary=request.movie_summary,
            model=model,
        )
        return script
    except ValueError as e:
        logger.warning(f"ValueError generating script: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Error generating script: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Script generation failed: {str(e)}",
        )


@app.get("/api/examples", tags=["Script Generator"])
async def get_examples():
    """Get example movie titles for testing."""
    return {
        "examples": [
            {
                "movie_title": "Train to Busan",
                "genre": "Horror/Thriller",
                "description": "Korean zombie apocalypse on a train",
            },
            {
                "movie_title": "Parasite",
                "genre": "Thriller/Drama",
                "description": "Korean class struggle thriller",
            },
            {
                "movie_title": "Avengers: Endgame",
                "genre": "Action/Superhero",
                "description": "Marvel's epic finale",
            },
            {
                "movie_title": "Titanic",
                "genre": "Romance/Drama",
                "description": "Classic love story on a sinking ship",
            },
            {
                "movie_title": "The Conjuring",
                "genre": "Horror",
                "description": "Paranormal investigators face real evil",
            },
        ]
    }
