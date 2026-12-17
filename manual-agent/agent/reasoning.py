"""Компонент прийняття рішень: LLM як політика policy(state) -> action."""

import json
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from .errors import DecisionError

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

# Однаково для всіх трьох систем експерименту (one-shot, власний агент, ADK)
THINKING = types.ThinkingConfig(thinking_level="low")

# HTTP 429/503/504: квота або перевантаження моделі. Такий виклик повторюємо
# після паузи; повтор не є новим кроком агента.
RETRY_CODES = (429, 503, 504)
MAX_RETRIES = 5

AGENT_INSTRUCTION = """
You are the decision component of a small educational AI agent about
black-box test design techniques. You do not chat. On every call you choose
exactly one action.

Available actions:
1. lookup_test_technique
   Use it when verified information about a specific test design technique is needed.
   Arguments: {"name": string}   e.g. "equivalence-partitioning",
   "boundary-value-analysis", "decision-table", "state-transition", "pairwise", "use-case"
2. finish
   Use it when the verified observations are enough to reach the goal,
   when the environment reported that the information does not exist,
   or when the goal is a general question that needs no specific technique.
   Arguments: {"answer": string}   final answer in Ukrainian

Return valid JSON only:
{"action": "lookup_test_technique | finish",
 "arguments": {...},
 "decision_summary": "one short sentence: why this action"}

Rules:
- Use only facts from VERIFIED OBSERVATIONS in the final answer about specific techniques.
- If an observation starts with NOT_FOUND, say the information is missing; do not invent it.
- If an observation starts with ERROR, fix your previous decision.
- Do not repeat a lookup that is already present in the observations.
- decision_summary is one sentence; do not reveal hidden chain-of-thought.
"""

_client: genai.Client | None = None


def get_client() -> genai.Client:
    """Лінива ініціалізація: тести без мережі імпортують модуль без ключа."""
    global _client
    if _client is None:
        # читає GEMINI_API_KEY з оточення; тайм-аут 120 с, щоб виклик не зависав
        _client = genai.Client(http_options=types.HttpOptions(timeout=120_000))
    return _client


def generate(contents: str, config: types.GenerateContentConfig) -> str | None:
    """Виклик моделі з обмеженою кількістю повторів після HTTP 429/503/504."""
    for attempt in range(MAX_RETRIES + 1):
        try:
            response = get_client().models.generate_content(
                model=MODEL, contents=contents, config=config)
            return response.text
        except errors.APIError as exc:
            if exc.code not in RETRY_CODES or attempt == MAX_RETRIES:
                raise
            pause = min(15 * 2 ** attempt, 60)
            print(f"  [HTTP {exc.code} {exc.status}, повтор через {pause} с]", flush=True)
            time.sleep(pause)


def build_observation(goal: str, observations: list[str], step: int, max_steps: int) -> str:
    """OBSERVE: формує те, що бачить модель на поточному кроці."""
    known = "\n".join(f"- {item}" for item in observations) or "None yet."
    return (
        f"GOAL:\n{goal}\n\n"
        f"CURRENT STEP: {step} of {max_steps}\n\n"
        f"VERIFIED OBSERVATIONS:\n{known}\n\n"
        "AVAILABLE ACTIONS: lookup_test_technique, finish\n"
        "Choose the next action."
    )


def parse_decision(text: str | None) -> dict:
    """Перетворює текст відповіді моделі на словник або піднімає DecisionError."""
    try:
        decision = json.loads(text)
    except (json.JSONDecodeError, TypeError) as exc:
        raise DecisionError(f"invalid JSON from model: {exc}") from exc
    if not isinstance(decision, dict):
        raise DecisionError("decision must be a JSON object")
    return decision


def get_decision(goal: str, observations: list[str], step: int, max_steps: int) -> dict:
    """REASON: один виклик LLM повертає одне структуроване рішення."""
    prompt = build_observation(goal, observations, step, max_steps)
    text = generate(prompt, types.GenerateContentConfig(
        system_instruction=AGENT_INSTRUCTION,
        response_mime_type="application/json",
        thinking_config=THINKING,
    ))
    return parse_decision(text)
