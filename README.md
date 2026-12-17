# LyricLens

**LyricLens** is a lightweight, open-source AI lyrics analyzer built for music lovers, translators, and songwriters. Drop in any set of lyrics to get structured, visual insights in seconds.

## Features

- **Line-by-Line Bilingual Translation** — Auto-detects the source language and translates each line into your target language (Chinese, English, Japanese, Korean, and more).
- **Emotion & Mood Arc** — Breaks down the emotional tone per section, highlights core imagery and themes, and suggests a matching color palette with an interactive mood curve.
- **Rhyme Scheme & Structure** — Detects Verse, Chorus, and Bridge sections, groups end rhymes with color-coded badges, and adds rhythm and cadence notes.
- **Songwriting Inspiration** — Generates alternative line rewrites, similar theme directions, chord/vibe suggestions, and creative prompts.

## Tech Stack & Highlights

- **Zero-build frontend** (`static/index.html`) with dark/light studio themes and an interactive API config drawer (keys stay in memory only).
- **FastAPI backend** (`app.py`) with strict Pydantic JSON validation and structured prompt engineering (`prompts.py`).
- **Any OpenAI-compatible API** — Plug in OpenAI, DeepSeek, Gemini (OpenAI-compatible endpoint), Qwen, or local Ollama models.
- **Built-in Demo Mode** — Runs out of the box with sample tracks even when no API key is configured.
- **Cursor-ready & Docker-ready** — Includes `.cursorrules`, `.env.example`, and a `Dockerfile` for quick local development or deployment.

## Quick Start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Optional: set OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL
uvicorn app:app --reload --port 8000
