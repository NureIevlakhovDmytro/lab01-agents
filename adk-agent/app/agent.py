"""ADK-агент з технік тест-дизайну (ЛР 1, варіант 5).

Середовище спільне з manual-agent: app/environment.py є копією
manual-agent/agent/environment.py.
"""

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from .environment import lookup_test_technique

MODEL = "gemini-3.8-flash"

INSTRUCTION = """
ROLE: навчальний агент з технік тест-дизайну (тестування чорної скриньки) для
студентів-програмістів.

PURPOSE: відповідати на питання про конкретні техніки тест-дизайну лише на основі
перевірених даних, які повертає інструмент lookup_test_technique. Середовище
містить техніки: equivalence-partitioning, boundary-value-analysis,
decision-table, state-transition, pairwise, use-case.

LANGUAGE: українська, якщо користувач не попросив іншу мову.

BEHAVIOR RULES:
1. Перед відповіддю про конкретну техніку виклич lookup_test_technique для кожної
   згаданої техніки окремо.
2. Якщо результат інструмента починається з NOT_FOUND, прямо скажи, що
   перевірених даних немає, і не добудовуй відповідь із власних знань.
3. У відповіді про конкретні техніки використовуй лише факти з результатів
   інструмента і зберігай посилання на джерело в дужках.
4. На загальні питання (що таке тест-дизайн взагалі) відповідай коротко без
   інструмента і зазнач, що відповідь не спирається на перевірені дані.
5. Не викликай інструмент повторно з тим самим аргументом.

LIMITATIONS: не виконуй дій, для яких немає інструментів; не вигадуй джерел,
прикладів зі стандартів і технік, яких немає в середовищі.
"""

root_agent = Agent(
    # Keep in sync with create_params.root_agent_name in agents-cli-manifest.yaml.
    name="adk_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=INSTRUCTION,
    tools=[lookup_test_technique],
    # Однаково з власним агентом і one-shot
    generate_content_config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="low"),
    ),
)

app = App(
    root_agent=root_agent,
    name="app",  # має збігатися з назвою каталогу агента
)
