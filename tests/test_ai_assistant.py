"""Unit tests for ai_assistant.py — mocked Anthropic client."""

from __future__ import annotations

from unittest.mock import MagicMock, patch


# ── explain_fit ────────────────────────────────────────────────────────────────

def _make_text_block(text: str):
    block = MagicMock()
    block.type = "text"
    block.text = text
    return block


def _make_thinking_block():
    block = MagicMock()
    block.type = "thinking"
    block.thinking = "reasoning..."
    return block


@patch("src.ai_assistant._get_client")
def test_explain_fit_returns_text(mock_get_client):
    from src.ai_assistant import explain_fit

    mock_response = MagicMock()
    mock_response.content = [_make_thinking_block(), _make_text_block("You are a strong fit.")]

    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_response
    mock_get_client.return_value = mock_client

    result = explain_fit(
        resume_text="Python developer, 5 years AWS",
        job_title="Backend Engineer",
        job_company="Stripe",
        job_description="We need Python and AWS expertise.",
        skill_overlap=0.85,
        role_similarity=0.72,
        seniority_fit=1.0,
    )

    assert result == "You are a strong fit."
    mock_client.messages.create.assert_called_once()


@patch("src.ai_assistant._get_client")
def test_explain_fit_uses_prompt_cache(mock_get_client):
    from src.ai_assistant import explain_fit

    mock_response = MagicMock()
    mock_response.content = [_make_text_block("Good fit.")]
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_response
    mock_get_client.return_value = mock_client

    explain_fit("resume text", "Engineer", "Co", "desc", 0.5, 0.5, 1.0)

    call_kwargs = mock_client.messages.create.call_args[1]
    system = call_kwargs["system"]
    # Second system block (resume) should have cache_control
    resume_block = system[1]
    assert resume_block["cache_control"] == {"type": "ephemeral"}
    assert "resume text" in resume_block["text"]


@patch("src.ai_assistant._get_client")
def test_explain_fit_returns_empty_on_no_text_block(mock_get_client):
    from src.ai_assistant import explain_fit

    mock_response = MagicMock()
    mock_response.content = [_make_thinking_block()]  # no text block
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_response
    mock_get_client.return_value = mock_client

    result = explain_fit("resume", "Job", "Co", "desc", 0.5, 0.5, 1.0)
    assert result == ""


# ── stream_cover_letter ────────────────────────────────────────────────────────

@patch("src.ai_assistant._get_client")
def test_stream_cover_letter_yields_chunks(mock_get_client):
    from src.ai_assistant import stream_cover_letter

    chunks = ["Dear ", "hiring ", "team,"]
    mock_stream = MagicMock()
    mock_stream.__enter__ = MagicMock(return_value=mock_stream)
    mock_stream.__exit__ = MagicMock(return_value=False)
    mock_stream.text_stream = iter(chunks)

    mock_client = MagicMock()
    mock_client.messages.stream.return_value = mock_stream
    mock_get_client.return_value = mock_client

    result = list(stream_cover_letter(
        resume_text="resume",
        job_title="Engineer",
        job_company="Acme",
        job_description="desc",
    ))

    assert result == chunks


@patch("src.ai_assistant._get_client")
def test_stream_cover_letter_uses_prompt_cache(mock_get_client):
    from src.ai_assistant import stream_cover_letter

    mock_stream = MagicMock()
    mock_stream.__enter__ = MagicMock(return_value=mock_stream)
    mock_stream.__exit__ = MagicMock(return_value=False)
    mock_stream.text_stream = iter([])

    mock_client = MagicMock()
    mock_client.messages.stream.return_value = mock_stream
    mock_get_client.return_value = mock_client

    list(stream_cover_letter("my resume", "Engineer", "Acme", "job desc"))

    call_kwargs = mock_client.messages.stream.call_args[1]
    system = call_kwargs["system"]
    resume_block = next(b for b in system if "my resume" in b.get("text", ""))
    assert resume_block["cache_control"] == {"type": "ephemeral"}


@patch("src.ai_assistant._get_client")
def test_stream_cover_letter_uses_correct_model(mock_get_client):
    from src import ai_assistant
    from src.ai_assistant import stream_cover_letter

    mock_stream = MagicMock()
    mock_stream.__enter__ = MagicMock(return_value=mock_stream)
    mock_stream.__exit__ = MagicMock(return_value=False)
    mock_stream.text_stream = iter([])

    mock_client = MagicMock()
    mock_client.messages.stream.return_value = mock_stream
    mock_get_client.return_value = mock_client

    list(stream_cover_letter("resume", "Eng", "Co", "desc"))

    call_kwargs = mock_client.messages.stream.call_args[1]
    assert call_kwargs["model"] == ai_assistant._MODEL
