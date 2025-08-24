import json
from typing import Optional

from app.models import LearningBundle, Resource, Practice
from app.config import get_settings

# Portia imports guarded to keep mock mode working without the package/keys
try:
    from portia import Config, Portia, PortiaToolRegistry, StorageClass, open_source_tool_registry
    from portia.cli import CLIExecutionHooks
except Exception:  # pragma: no cover
    Config = Portia = PortiaToolRegistry = StorageClass = open_source_tool_registry = CLIExecutionHooks = None  # type: ignore

def _portia_available() -> bool:
    st = get_settings()
    return st.portia_enabled and Portia is not None

def _build_task(topic: str, level: str, minutes: int) -> str:
    # The agent prompt guides planning to use Search/Extract and produce a compact JSON.
    return f'''
You are "Learning Companion", a micro-lesson curator.
Goal: For the topic "{topic}" (level: {level}), curate a tiny learning bundle that fits in {minutes} minutes max.

Use available tools:
- "Search" (Tavily) to find 1 SHORT video (<= 10 min) and 1 concise doc/reference.
- "Extract" to pull key details if needed.
- Use an LLM step to draft a tiny practice challenge.

Return ONLY valid JSON with this exact schema:
{{
  "topic": "...",
  "level": "...",
  "minutes": {minutes},
  "video": {{
    "title": "...",
    "url": "https://...",
    "note": "why this video",
    "duration_min": 8,
    "type": "video"
  }},
  "doc": {{
    "title": "...",
    "url": "https://...",
    "note": "what to skim",
    "type": "doc"
  }},
  "practice": {{
    "title": "...",
    "description": "1-2 sentences with clear task",
    "starter_code": "optional, small",
    "expected_output": "what success looks like"
  }},
  "extras": [{{ "title": "...", "url": "https://...", "type": "article" }}]
}}

Rules:
- Prefer recent, beginner-friendly material if level is beginner.
- If you can't confirm duration, estimate in "note".
- Use HTTPS links. Keep notes short.
- Absolutely no prose before/after JSON.
'''

def generate_with_portia(topic: str, level: str, minutes: int) -> Optional[LearningBundle]:
    if not _portia_available():
        return None

    st = get_settings()
    # Build Portia config; StorageClass.CLOUD enables run storage and clarifications
    my_config = Config.from_default(storage_class=StorageClass.CLOUD)

    # Combine Portia Cloud tools and open-source tools (Search/Extract live here)
    tools = PortiaToolRegistry(my_config) + open_source_tool_registry

    # CLI hooks are safe in server context; if a clarification is raised (e.g., auth),
    # Portia will surface a NEED_CLARIFICATION state. We'll just fail gracefully here.
    portia = Portia(config=my_config, tools=tools, execution_hooks=CLIExecutionHooks())

    task = _build_task(topic, level, minutes)
    plan_run = portia.run(task)  # plan + execute

    # We expect the final_output to be the JSON bundle
    final_text = plan_run.outputs.final_output if plan_run and plan_run.outputs else None
    if not final_text:
        return None

    # Attempt to parse to our Pydantic model for strong typing
    try:
        data = json.loads(final_text)
        bundle = LearningBundle(**data)
        return bundle
    except Exception:
        # Fallback: return None so the API can surface a friendly error
        return None

def generate_mock(topic: str, level: str, minutes: int) -> LearningBundle:
    # Deterministic mock for demos
    video_minutes = min(10, max(5, minutes))
    return LearningBundle(
        topic=topic,
        level=level,
        minutes=minutes,
        video=Resource(
            title=f"{topic.title()} in {video_minutes} minutes",
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            note="Short, high-level overview. Replace with Portia-picked link.",
            duration_min=video_minutes,
            type="video",
        ),
        doc=Resource(
            title=f"{topic.title()} — concise guide",
            url="https://developer.mozilla.org/",
            note="Skim the key sections relevant to the topic.",
            type="doc",
        ),
        practice=Practice(
            title=f"{topic.title()} micro‑challenge",
            description="Build a tiny example using the concept and add one twist.",
            starter_code="/* your starter here */",
            expected_output="A small demo that runs without errors.",
        ),
        extras=[
            Resource(title="Deep dive article", url="https://dev.to/", type="article")
        ]
    )