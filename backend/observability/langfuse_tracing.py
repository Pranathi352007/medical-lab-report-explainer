"""Privacy-conscious, optional Langfuse tracing for LabWise.

No report text, PDF contents, patient measurements, or chat message bodies are
sent to Langfuse. Only operation names, timing, status, model name and token
counts are recorded. The application continues to work when Langfuse is not
configured or the SDK is unavailable.
"""

from contextlib import contextmanager, nullcontext
import logging
import os

logger = logging.getLogger(__name__)
from dotenv import load_dotenv

load_dotenv()

def _client():
    if not (os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY")):
        return None
    try:
        from langfuse import get_client
        return get_client()
    except Exception as error:
        logger.warning("Langfuse is unavailable; tracing is disabled: %s", error)
        return None


@contextmanager
def trace_request(name, session_id=None, tags=None, metadata=None):
    """Create a request-level trace without recording sensitive request data."""
    client = _client()
    if client is None:
        with nullcontext():
            yield None
        return

    try:
        from langfuse import propagate_attributes
        with client.start_as_current_observation(
            as_type="span",
            name=name,
            input={"operation": name},
            metadata=metadata or {},
        ) as span:
            with propagate_attributes(
                session_id=session_id or "labwise-anonymous-session",
                tags=tags or ["labwise", "backend"],
            ):
                try:
                    yield span
                except Exception as error:
                    span.update(level="ERROR", status_message=type(error).__name__)
                    raise
    except Exception:
        raise
    finally:
        try:
            client.flush()
        except Exception:
            pass


@contextmanager
def trace_step(name, metadata=None):
    """Create a child span; safely becomes a no-op without Langfuse config."""
    client = _client()
    if client is None:
        yield None
        return
    with client.start_as_current_observation(
        as_type="span", name=name, metadata=metadata or {}
    ) as span:
        yield span


@contextmanager
def trace_generation(name, model, metadata=None):
    """Record model timing and usage without recording prompts or completions."""
    client = _client()
    if client is None:
        yield None
        return
    with client.start_as_current_observation(
        as_type="generation",
        name=name,
        model=model,
        model_parameters={"provider": "ollama", "stream": False},
        input={"operation": name},
        metadata=metadata or {},
    ) as generation:
        yield generation


def record_generation_usage(generation, response_json):
    """Attach Ollama's actual token counters to a generation observation."""
    if generation is None or not isinstance(response_json, dict):
        return
    usage = {}
    if isinstance(response_json.get("prompt_eval_count"), int):
        usage["input"] = response_json["prompt_eval_count"]
    if isinstance(response_json.get("eval_count"), int):
        usage["output"] = response_json["eval_count"]
    if usage:
        generation.update(usage_details=usage)


def mark_safety_refusal(span):
    """Tag a request trace when a diagnostic request is safely refused."""
    if span is not None:
        try:
            span.update(tags=["labwise", "safety_refusal"])
        except Exception as error:
            logger.warning("Could not apply Langfuse safety tag: %s", error)
