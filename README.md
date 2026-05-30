# 🎬 Myanmar Movie Short Script Generator

Generate viral Myanmar TikTok/Shorts movie recap scripts using AI.

## Features

- 🇲🇲 Natural Burmese language scripts
- 🎬 Structured 5-section format (Hook → Setup → Conflict → Twist → Cliffhanger)
- ⚡ FastAPI backend with async generation
- 🎨 Beautiful web UI
- 📋 One-click copy to clipboard
- 🔥 Viral score rating

## Quick Start

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=your_key
export OPENAI_BASE_URL=https://www.genspark.ai/api/llm_proxy/v1
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open http://localhost:8000

## CLI Usage

```bash
python cli.py "Train to Busan"
python cli.py "Parasite" --summary "A poor family infiltrates a rich household"
python cli.py "Titanic" --json
```

## API

```bash
POST /api/generate
{
  "movie_title": "Train to Busan",
  "movie_summary": "optional"
}
```

## Script Structure

| Section | Duration | Purpose |
|---------|----------|---------|
| Hook | 5-8 sec | Attention grab |
| Setup | 10-15 sec | Story intro |
| Conflict | 10-15 sec | Main tension |
| Twist | 5-10 sec | Shocking moment |
| Cliffhanger | 5-8 sec | Viral ending |

## Run Tests

```bash
pytest tests/ -v
```
