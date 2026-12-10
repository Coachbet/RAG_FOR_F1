"""PitWall AI: JSON API behind the React front end (app/web). Decision support, not a ruling.

    make api        # uv run uvicorn --app-dir app api:api --port 8000
    make web        # React dev server on http://localhost:5173, proxies /api to the port above

Once `npm run build` has produced app/web/dist, this server also serves the front end itself on port 8000.
"""
from __future__ import annotations

import re
import sys
import threading
from contextlib import asynccontextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from pitwall import container  # noqa: E402
from pitwall.config import settings  # noqa: E402

_ready = threading.Event()


def _warm_up() -> None:
    """Load the embedding model, the FAISS index and BM25 once, at start-up, instead of at the first question."""
    try:
        container.retriever()
        container.embedder().embed_query("warm up")
    except Exception as e:  # e.g. no index yet: /api/ask will report it
        print(f"[pitwall] warm-up failed: {type(e).__name__}: {e}", flush=True)
    finally:
        _ready.set()


@asynccontextmanager
async def lifespan(_app):
    # in a thread, so the server answers (and Cloud Run sees it start) while the model loads
    threading.Thread(target=_warm_up, daemon=True).start()
    yield


api = FastAPI(title="PitWall AI", lifespan=lifespan)
api.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])


class Question(BaseModel):
    question: str


_BRACKETS = re.compile(r"【([^】]*)】")
_DASHES = str.maketrans({"‐": "-", "‑": "-", "‒": "-", "–": "-", "−": "-", " ": " "})


def clean(text: str) -> str:
    """gpt-oss writes citations as 【doc】 and uses typographic hyphens: show plain [doc] and '-' instead."""
    return _BRACKETS.sub(lambda m: f"[{m.group(1).strip()}]", text).translate(_DASHES)


@api.get("/api/health")
def health():
    return {"ok": True, "ready": _ready.is_set(), "llm": settings.llm_model, "embeddings": settings.embedding_model,
            "retrieval": settings.retrieval_mode, "top_k": settings.top_k, "min_score": settings.min_score}


@api.post("/api/ask")
def ask(q: Question):
    question = q.question.strip()
    if not question:
        return {"error": "Type a question about the F1 rules or a past incident."}
    try:
        a = container.answer_service()(question)
    except Exception as e:  # keep the page alive (missing index, API down, no key...) and say why
        return {"error": f"The assistant is unavailable: {type(e).__name__}: {e}"}
    return {
        "text": clean(a.text),
        "refused": bool(a.refused),
        "refusal_reason": a.refusal_reason,
        "best_score": round(float(max((r.score for r in a.retrieved), default=0.0)), 3),
        "threshold": float(settings.min_score),
        "latency_ms": round(float(a.latency_ms)),
        "citations": [{"doc_id": c.doc_id, "title": c.title, "url": c.url, "score": round(float(c.score), 3)}
                      for c in a.citations],
    }


_DIST = Path(__file__).parent / "web" / "dist"
if _DIST.exists():
    api.mount("/", StaticFiles(directory=_DIST, html=True), name="web")
