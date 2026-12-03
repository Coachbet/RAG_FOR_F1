import sys
from types import SimpleNamespace as NS

import pytest

from pitwall.infrastructure.llm.groq_llm import GroqLLM


@pytest.fixture(autouse=True)
def fake_groq(monkeypatch):
    monkeypatch.setitem(sys.modules, "groq", NS(RateLimitError=type("RateLimitError", (Exception,), {})))


def make(model, content="ok", finish="stop"):
    llm = GroqLLM.__new__(GroqLLM)  # skip __init__: no API key, no network
    llm.name, llm.model, llm.temperature, llm.max_retries = model, model, 0.0, 1
    sent = {}

    def create(**kw):
        sent.update(kw)
        return NS(choices=[NS(message=NS(content=content), finish_reason=finish)])

    llm.client = NS(chat=NS(completions=NS(create=create)))
    return llm, sent


def test_reasoning_effort_only_for_gpt_oss():
    llm, sent = make("openai/gpt-oss-120b")
    llm.generate("s", "u", max_tokens=8)
    assert sent["extra_body"] == {"reasoning_effort": "low"} and sent["max_tokens"] == 1024

    llm, sent = make("llama-3.3-70b-versatile")
    llm.generate("s", "u", max_tokens=8)
    assert "extra_body" not in sent and sent["max_tokens"] == 8


def test_empty_truncated_answer_raises():
    llm, _ = make("openai/gpt-oss-120b", content="", finish="length")
    with pytest.raises(RuntimeError):
        llm.generate("s", "u")
