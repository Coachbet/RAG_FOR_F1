"""PitWall AI: Gradio demo (the deliverable hosted on the Hugging Face Space). Decision support, not a ruling.

    uv run python app.py            # local, http://127.0.0.1:7860

Tab 1 "Ask the rules": RAG answer with citations, the retrieved chunks and their scores, and refusals.
Tab 2 "Analyse an incident": the fine-tuned classifier (incident description -> likely stewards' outcome).
Tab 3 "How it works": pipeline, settings and the final evaluation numbers reported in the project report.
"""
from __future__ import annotations

import json
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import gradio as gr  # noqa: E402

from pitwall import container  # noqa: E402
from pitwall.application.answer import normalise_citations  # noqa: E402
from pitwall.config import settings  # noqa: E402
from pitwall.domain.labels import LABELS  # noqa: E402

DISCLAIMER = "*Decision support, not a ruling: stewarding is subjective and the stewards decide.*"

EXAMPLES = [
    "What is the difference between a drive-through and a stop-and-go penalty?",
    "What did the stewards decide about the erratic driving at Turn 14 in FP3 of the 2026 Las Vegas Grand Prix, "
    "and why?",
    "How many penalty points lead to a race ban, and how long do penalty points last?",
    "What is the 2026 cost cap for teams?",                          # not in the documents: must be refused
    "What is the maximum power of the MGU-K in 2026?",               # not in the documents: must be refused
]

CLASSIFIER_EXAMPLES = [
    "In the race, Driver A hits Driver B at Turn 4 with a late dive. B loses two positions.",
    "Driver A left the track at Turn 1 and gained a lasting advantage over Driver B.",
    "Driver A and Driver B touched wheels at the exit of Turn 5, both continued without losing a position.",
]

# Final numbers of the report (RAG: the 4 runs of 9 December after the data fix; classifier: final run of
# 6 December). Every run is in eval/results/ in the repository.
FINAL_RESULTS = """
### Evaluation (held-out TEST sets, never used to tune anything)

**Ask the rules (RAG)**: 20 test questions, 15 with an answer in the documents and 5 without.
Mean of 4 runs (the LLM is not fully deterministic), range in brackets.

| | PitWall AI (RAG) | Same LLM, no documents |
|---|---|---|
| Correct answers | **72%** (67 to 80%) | 20% |
| Correct or partially correct | **83%** | 33% |
| Answers citing an expected document | **85%** | 0% |
| Questions without an answer that are refused | **100%** (5 / 5) | 60 to 80% |
| Questions with an answer wrongly refused | 13% (2 / 15) | 0% |

Retrieval finds a relevant passage in the top 4 for **93%** of the questions with hybrid search
(80% with embeddings alone). The refusal threshold alone avoids 7 LLM calls out of 20.

**Analyse an incident (classifier)**: 43 held-out incidents, 4 classes.

| Model | Accuracy | Macro-F1 |
|---|---|---|
| Fine-tuned DistilBERT (this demo) | 42% | **0.33** |
| Plain LLM prompt (gpt-oss-120b) | 42% | 0.32 |
| Majority class | 37% | 0.14 |
| Base model, no fine-tuning | 30% | 0.17 |
| Zero-shot embeddings | 23% | 0.14 |

Read with care: one test incident is worth 2.3 points, and a second training of the same model gave 33%.
The classifier never predicts *heavier sanction* correctly on the test set (0 / 4). It is a first indication,
not a prediction of the stewards' decision.
"""

_ready = threading.Event()


def _warm_up() -> None:
    """Load the embedding model, the index, BM25 and the classifier once at start-up, not at the first click."""
    try:
        container.retriever()
        container.embedder().embed_query("warm up")
    except Exception as e:  # e.g. no index: ask() will report it
        print(f"[pitwall] RAG warm-up failed: {type(e).__name__}: {e}", flush=True)
    try:
        container.classifier()
    except Exception as e:  # e.g. no trained model: analyse() will report it
        print(f"[pitwall] classifier warm-up failed: {type(e).__name__}: {e}", flush=True)
    _ready.set()


threading.Thread(target=_warm_up, daemon=True).start()


def _status(a) -> str:
    if a.refused and a.refusal_reason == "low_score":
        return (f"🟠 **Refused before calling the LLM**: the best retrieved passage scored "
                f"{max((r.score for r in a.retrieved), default=0):.2f} < threshold {settings.min_score:.2f}. "
                f"({a.latency_ms:.0f} ms)")
    if a.refused:
        return f"🟠 **Refused by the LLM**: the retrieved passages do not contain the answer. ({a.latency_ms:.0f} ms)"
    return (f"🟢 **Answered from {len(a.citations)} cited document(s)** with {settings.llm_model}. "
            f"({a.latency_ms:.0f} ms)")


def ask(question: str):
    if not question or not question.strip():
        return "Type a question about the F1 rules or a past incident.", "", "", []
    try:
        a = container.answer_service()(question)
    except FileNotFoundError as e:
        return f"⚠️ {e}", "", "", []
    except Exception as e:  # keep the demo alive (API down, missing key...) and say why
        return f"⚠️ The assistant is unavailable: {type(e).__name__}: {e}", "", "", []

    sources = "\n".join(f"- [{c.title}]({c.url}) `[{c.doc_id}]` (similarity {c.score:.2f})" for c in a.citations)
    if sources:
        sources = "**Sources** (public FIA documents, drivers anonymised):\n" + sources
    rows = [[round(r.score, 3), r.chunk.doc_id, r.chunk.title, ", ".join(r.chunk.section_titles)[:120]]
            for r in a.retrieved]
    # gpt-oss writes citations as 【doc-id】 with typographic hyphens: show them as [doc-id]
    return normalise_citations(a.text), sources, _status(a), rows


def analyse(text: str):
    if not text or not text.strip():
        return {}
    try:
        clf = container.classifier()
    except Exception as e:
        return {f"classifier unavailable ({type(e).__name__})": 1.0}
    probs = clf.predict_proba([text])[0]
    return {label: float(p) for label, p in zip(clf.labels, probs)}


def _n_docs() -> str:
    meta = settings.index_dir / "meta.json"
    return str(json.loads(meta.read_text()).get("n_documents", "?")) if meta.exists() else "?"


def about_markdown() -> str:
    return f"""
### Pipeline
**Indexing (offline):** {_n_docs()} FIA documents (2026 Sporting Regulations, Driving Standards Guidelines, Penalty
Guidelines and anonymised stewards' decisions of 2025 and 2026) → chunks of ≤{settings.chunk_words} words cut at
section boundaries (overlap {settings.chunk_overlap}) → `{settings.embedding_model}` embeddings → FAISS index.

**Answering:** question → **{settings.retrieval_mode}** retrieval (embeddings{' + BM25 keywords, fused with RRF'
if settings.retrieval_mode == 'hybrid' else ''}) → top {settings.top_k} chunks → if the best similarity is below
**{settings.min_score:.2f}** (calibrated on separate DEV questions), refuse without calling the LLM → otherwise
prompt "answer ONLY from the context, cite the document id, else say you don't have the information" →
`{settings.llm_model}` (temperature 0) → answer + sources.

**Classifier:** `{settings.classifier_base}` fine-tuned on 212 past on-track incidents (anonymised, verdict removed
from the input) labelled with one of {len(LABELS)} outcomes: {', '.join(f'`{lab}`' for lab in LABELS)}.
The stewards' decisions of its test set are excluded from the RAG index.
{FINAL_RESULTS}
### Data
Public documents from [fia.com](https://www.fia.com) (regulations, guidelines, stewards' decisions), linked and not
redistributed; drivers are anonymised as Driver A, Driver B. Every answer links the documents it used.
Student project (ESSEC AIDAMS, Business Data Science), not affiliated with the FIA or Formula 1.
{DISCLAIMER}
"""


THEME = gr.themes.Soft(primary_hue="red", secondary_hue="orange", neutral_hue="slate")

with gr.Blocks(title="PitWall AI: Formula 1 penalty analyst") as demo:
    gr.Markdown(f"# 🏁 PitWall AI\n**The FIA rulebooks and {_n_docs()} documents in one question.** Ask about the F1 "
                "rules or a past stewards' decision: answers come **only** from public FIA documents, with their "
                "sources, and PitWall AI says so when the documents don't cover it.\n\n" + DISCLAIMER)
    with gr.Tab("Ask the rules"):
        q = gr.Textbox(label="Your question",
                       placeholder="e.g. What is the difference between a drive-through and a stop-and-go penalty?",
                       lines=2)
        btn = gr.Button("Ask", variant="primary")
        gr.Markdown("<small>The first answer after the Space wakes up can take up to 30 seconds while the models "
                    "load.</small>")
        status = gr.Markdown()
        answer = gr.Markdown(label="Answer")
        sources = gr.Markdown()
        with gr.Accordion("Retrieved passages and similarity scores", open=False):
            table = gr.Dataframe(headers=["similarity", "document id", "document", "sections"],
                                 datatype=["number", "str", "str", "str"], wrap=True)
        gr.Examples(EXAMPLES, inputs=q)
        btn.click(ask, q, [answer, sources, status, table])
        q.submit(ask, q, [answer, sources, status, table])
    with gr.Tab("Analyse an incident"):
        gr.Markdown("Describe an on-track incident (use Driver A, Driver B): the fine-tuned classifier gives the "
                    "probability of each stewards' outcome. It is right about 4 times out of 10 on unseen "
                    "incidents, so read it as a first indication and check the rules and precedents in "
                    "**Ask the rules**.")
        msg = gr.Textbox(label="Incident", lines=3)
        out = gr.Label(label="Likely outcome", num_top_classes=4)
        gr.Button("Analyse", variant="primary").click(analyse, msg, out)
        gr.Examples(CLASSIFIER_EXAMPLES, inputs=msg)
    with gr.Tab("How it works"):
        gr.Markdown(about_markdown())

if __name__ == "__main__":
    demo.launch(theme=THEME)
