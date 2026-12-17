"""Експеримент: one-shot і власний агент на запитах A-E, по одному прогону.

Запуск з кореня репозиторію:
  uv run --project manual-agent python experiment/run_manual.py
Сирі результати: experiment/oneshot/*.json, experiment/manual/*.json.
"""

import contextlib
import io
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "manual-agent"))

from agent.loop import run_agent  # noqa: E402
from baseline import one_shot_answer  # noqa: E402

PAUSE = 15  # пауза між запусками, с: безкоштовний рівень обмежує кількість запитів


def save(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    queries = json.loads((ROOT / "queries.json").read_text(encoding="utf-8"))
    for q in queries:
        out = ROOT / "oneshot" / f"{q['id']}.json"
        if not out.exists():
            console = io.StringIO()
            started = time.perf_counter()
            with contextlib.redirect_stdout(console):
                answer = one_shot_answer(q["text"])
            seconds = round(time.perf_counter() - started, 2)
            save(out, {**q, "system": "one-shot", "llm_calls": 1, "actions": 0,
                       "seconds": seconds, "console": console.getvalue(), "answer": answer})
            print(f"[{q['id']} one-shot] {seconds} s", flush=True)
            time.sleep(PAUSE)

        out = ROOT / "manual" / f"{q['id']}.json"
        if not out.exists():
            console = io.StringIO()
            started = time.perf_counter()
            with contextlib.redirect_stdout(console):
                state = run_agent(q["text"])
            seconds = round(time.perf_counter() - started, 2)
            actions = sum(1 for r in state.trace if r["action"] == "lookup_test_technique")
            save(out, {**q, "system": "manual", "stop_reason": state.stop_reason,
                       "steps": state.step, "llm_calls": state.llm_calls,
                       "actions": actions, "seconds": seconds,
                       "final_answer": state.final_answer, "trace": state.trace,
                       "console": console.getvalue()})
            print(f"[{q['id']} manual] {state.stop_reason}, steps {state.step}, "
                  f"{seconds} s", flush=True)
            time.sleep(PAUSE)


if __name__ == "__main__":
    main()
