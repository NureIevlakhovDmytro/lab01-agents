# lab01-agents

Лабораторна робота № 1 з дисципліни «Штучний інтелект у програмній інженерії» (ХНУРЕ).
Варіант 5, предметна область «Техніки тест-дизайну».

Виконав: Євлахов Дмитро Юрійович, група ПЗПІз-23-1.

## Склад репозиторію

| Каталог | Вміст |
| --- | --- |
| `manual-agent/` | Власний агент без фреймворку: цикл Observe, Reason, Act, Evaluate, валідатор, диспетчер, трасування, базова лінія one-shot, тести |
| `adk-agent/` | Той самий агент на Google ADK (створено `agents-cli create adk-agent --prototype --yes`) |
| `experiment/` | Запити A–E, скрипти запуску і сирі результати для трьох систем |
| `report/` | Звіт, перевірка середовища, витяги з джерел, виводи перевірок ADK |
| `AGENT-CARD.md` | Паспорт агента |

## Запуск

```bash
cd manual-agent
cp .env.example .env          # вставити ключ Gemini API у .env
uv run python main.py "Порівняй класи еквівалентності, граничні значення і таблиці рішень"
uv run python main.py "Що таке тест-дизайн?" --mode oneshot
uv run pytest -q

cd ../adk-agent               # у .env задати GEMINI_API_KEY, рядки GOOGLE_* закоментовано
agents-cli playground
agents-cli run "Опиши техніку дерева класифікації"
agents-cli lint
uv run pytest tests/unit tests/integration
```

Файли `.env` не входять до репозиторію (див. `.gitignore`).
