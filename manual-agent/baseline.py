"""Базова лінія: один виклик LLM без циклу, дій і середовища."""

from google.genai import types

from agent.reasoning import THINKING, generate


def one_shot_answer(goal: str) -> str:
    return generate(goal, types.GenerateContentConfig(thinking_config=THINKING))
