"""
FastAPI Application - Myanmar Movie Short Script Generator
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import os
import time

from app.models import ScriptRequest, ScriptResponse, ErrorResponse, HealthResponse
from app.generator import generate_myanmar_script

app = FastAPI(
    title="Myanmar Movie Short Script Generator",
    description="Generate viral Myanmar TikTok/Shorts movie recap scripts using AI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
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
static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
templates_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")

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
        version="1.0.0",
        service="myanmar-movie-script-generator"
    )


@app.post(
    "/api/generate",
    response_model=ScriptResponse,
    tags=["Script Generator"],
    summary="Generate Myanmar TikTok Script",
    description="Generate a viral Myanmar TikTok/Shorts movie recap script from a movie title"
)
async def generate_script(request: ScriptRequest):
    """
    Generate a Myanmar viral movie recap script.
    
    - **movie_title**: The title of the movie (required)
    - **movie_summary**: Optional summary to improve script quality
    - **model**: LLM model to use (default: gpt-5)
    """
    try:
        script = await generate_myanmar_script(
            movie_title=request.movie_title,
            movie_summary=request.movie_summary,
            model=request.model or "gpt-5"
        )
        return script
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Script generation failed: {str(e)}"
        )


@app.get("/api/examples", tags=["Script Generator"])
async def get_examples():
    """Get example movie titles for testing."""
    return {
        "examples": [
            {
                "movie_title": "Train to Busan",
                "genre": "Horror/Thriller",
                "description": "Korean zombie apocalypse on a train"
            },
            {
                "movie_title": "Parasite",
                "genre": "Thriller/Drama",
                "description": "Korean class struggle thriller"
            },
            {
                "movie_title": "Avengers: Endgame",
                "genre": "Action/Superhero",
                "description": "Marvel's epic finale"
            },
            {
                "movie_title": "Titanic",
                "genre": "Romance/Drama",
                "description": "Classic love story on a sinking ship"
            },
            {
                "movie_title": "The Conjuring",
                "genre": "Horror",
                "description": "Paranormal investigators face real evil"
            }
        ]
    }
