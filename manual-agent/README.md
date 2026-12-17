# manual-agent

Мінімальний AI-агент з технік тест-дизайну без agent framework.

| Модуль | Відповідальність |
| --- | --- |
| `agent/environment.py` | Середовище: 6 технік, дія `lookup_test_technique`, маркер `NOT_FOUND`, джерела фактів |
| `agent/state.py` | `AgentState` |
| `agent/reasoning.py` | Спостереження, інструкція, виклик Gemini API, розбір JSON-рішення |
| `agent/validator.py` | Білий список дій і перевірка аргументів |
| `agent/loop.py` | Диспетчер, цикл агента, ліміт `MAX_STEPS = 6` |
| `baseline.py` | Базова лінія `one_shot_answer()` |
| `main.py` | Командний рядок, збереження трасування в `traces/*.json` |

```bash
uv run python main.py "<запит>" [--mode oneshot]
uv run pytest -q
```
