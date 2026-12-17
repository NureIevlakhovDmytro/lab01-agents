"""Експеримент: ADK-агент на запитах A-E через Runner, по одному прогону.

Запуск з кореня репозиторію:
  uv run --project adk-agent python experiment/run_adk.py
Кожна подія ADK з content.role == "model" відповідає одному виклику LLM (режим
без стримінгу); виклики інструмента рахуються за function_call.
Сирі результати: experiment/adk/*.json.
"""

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ADK_DIR = ROOT.parent / "adk-agent"
sys.path.insert(0, str(ADK_DIR))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ADK_DIR / ".env")

from google.adk.runners import Runner  # noqa: E402
from google.adk.sessions import InMemorySessionService  # noqa: E402
from google.genai import types  # noqa: E402

from app.agent import root_agent  # noqa: E402

PAUSE = 15


def run_once(text: str) -> dict:
    service = InMemorySessionService()
    session = service.create_session_sync(user_id="student", app_name="app")
    runner = Runner(agent=root_agent, session_service=service, app_name="app")
    message = types.Content(role="user", parts=[types.Part.from_text(text=text)])
    events, tool_calls, answer, llm_calls = [], [], [], 0
    started = time.perf_counter()
    for event in runner.run(new_message=message, user_id="student", session_id=session.id):
        role = event.content.role if event.content else None
        record = {"t": round(time.perf_counter() - started, 2), "role": role}
        if role == "model":
            llm_calls += 1
        for part in event.content.parts if event.content and event.content.parts else []:
            if part.function_call:
                call = {"name": part.function_call.name, "args": dict(part.function_call.args)}
                tool_calls.append(call)
                record.setdefault("function_call", []).append(call)
            elif part.function_response:
                record.setdefault("function_response", []).append(part.function_response.response)
            elif part.text and not part.thought and role == "model":
                answer.append(part.text)
                record["text"] = part.text
        events.append(record)
    return {"seconds": round(time.perf_counter() - started, 2), "llm_calls": llm_calls,
            "actions": len(tool_calls), "tool_calls": tool_calls,
            "final_answer": "".join(answer), "events": events}


def main() -> None:
    queries = json.loads((ROOT / "queries.json").read_text(encoding="utf-8"))
    for q in queries:
        out = ROOT / "adk" / f"{q['id']}.json"
        if out.exists():
            continue
        failures = []
        for _ in range(5):
            try:
                result = run_once(q["text"])
                break
            except Exception as exc:  # 429/503 після вбудованих повторів ADK
                failures.append(f"{type(exc).__name__}: {str(exc)[:200]}")
                print(f"[{q['id']} adk] {failures[-1]}, пауза 60 с", flush=True)
                time.sleep(60)
        else:
            raise SystemExit("ADK run failed 5 times")
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = {**q, "system": "adk", "failed_attempts": failures, **result}
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str),
                       encoding="utf-8")
        print(f"[{q['id']} adk] llm {result['llm_calls']}, tools {result['actions']}, "
              f"{result['seconds']} s", flush=True)
        time.sleep(PAUSE)


if __name__ == "__main__":
    main()
