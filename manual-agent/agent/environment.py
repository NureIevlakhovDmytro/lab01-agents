"""Середовище агента: перевірені відомості про техніки тест-дизайну.

Детермінований код без LLM. Джерела фактів:
- ISTQB Certified Tester Foundation Level Syllabus v4.0.1 (2024), розділ 4.2
  "Black-Box Test Techniques": 4.2.1 Equivalence Partitioning, 4.2.2 Boundary
  Value Analysis, 4.2.3 Decision Table Testing, 4.2.4 State Transition Testing;
  Release Notes: use case testing вилучено з v4.0.
- SWEBOK Guide V4.0a (IEEE Computer Society), розділ 5 "Software Testing",
  3.1 Specification-Based Techniques: 3.1.4 Combinatorial Test Techniques
  (pair-wise testing), 3.1.8 Scenario-Based Testing.
Витяги з цих розділів збережено у report/sources-extract.txt.
"""

TECHNIQUES: dict[str, str] = {
    "equivalence-partitioning": (
        "Класи еквівалентності (EP): дані поділяють на класи, усі елементи "
        "кожного з яких тестований об'єкт має обробляти однаково, тому "
        "достатньо одного тесту на клас; класи не перетинаються і бувають "
        "валідними та невалідними. Елементи покриття – класи еквівалентності, "
        "100 % покриття вимагає хоча б раз виконати кожен клас, зокрема невалідні "
        "(ISTQB CTFL v4.0.1, 4.2.1)."
    ),
    "boundary-value-analysis": (
        "Аналіз граничних значень (BVA): перевіряє межі класів еквівалентності, "
        "тобто мінімальне і максимальне значення класу, тому застосовний лише "
        "до впорядкованих класів; розробники частіше помиляються саме на межах. "
        "У 2-значному варіанті елементи покриття – граничне значення і найближчий "
        "сусід із суміжного класу, у 3-значному – граничне значення і обидва "
        "сусіди (ISTQB CTFL v4.0.1, 4.2.2)."
    ),
    "decision-table": (
        "Таблиці рішень: тестують реалізацію вимог, за якими різні комбінації "
        "умов дають різні результати, наприклад бізнес-правил; рядки таблиці – "
        "умови та дії, кожен стовпець – правило з унікальною комбінацією умов. "
        "Елементи покриття – стовпці з досяжними комбінаціями умов, а кількість "
        "правил зростає експоненційно з кількістю умов (ISTQB CTFL v4.0.1, 4.2.3)."
    ),
    "state-transition": (
        "Тестування переходів станів: поведінку системи моделюють діаграмою або "
        "таблицею станів, перехід ініціює подія (можливі умова guard і дія), а "
        "таблиця станів явно показує невалідні переходи. Критерії покриття: усі "
        "стани, валідні переходи (0-switch, найпоширеніший) і всі переходи "
        "зі спробами невалідних (ISTQB CTFL v4.0.1, 4.2.4)."
    ),
    "pairwise": (
        "Попарне тестування: комбінаторна техніка, у якій тестові випадки "
        "отримують, комбінуючи значення кожної пари вхідних параметрів; до "
        "комбінаторних технік належать також All combinations, Each Choice і "
        "Base Choice, їх відомо і як тестування ортогональними масивами (OAT) "
        "(SWEBOK V4.0a, розд. 5, п. 3.1.4)."
    ),
    "use-case": (
        "Сценарії використання (тестування на основі сценаріїв): використовують "
        "для валідації вимог, перевірки їх узгодженості та генерування тестів "
        "поведінки системи; кожна послідовність дій моделі робочого процесу "
        "утворює один сценарій, і тестують як типові, так і альтернативні "
        "сценарії (SWEBOK V4.0a, розд. 5, п. 3.1.8). У ISTQB CTFL v4.0 use case testing "
        "вилучено з базового рівня, воно залишилося в Advanced Test Analyst."
    ),
}

# Поширені синоніми і скорочення, якими модель або користувач називають техніки
ALIASES: dict[str, str] = {
    "ep": "equivalence-partitioning",
    "ecp": "equivalence-partitioning",
    "equivalence-class": "equivalence-partitioning",
    "equivalence-classes": "equivalence-partitioning",
    "equivalence-class-partitioning": "equivalence-partitioning",
    "класи-еквівалентності": "equivalence-partitioning",
    "клас-еквівалентності": "equivalence-partitioning",
    "розбиття-на-класи-еквівалентності": "equivalence-partitioning",
    "bva": "boundary-value-analysis",
    "boundary-values": "boundary-value-analysis",
    "boundary-value": "boundary-value-analysis",
    "граничні-значення": "boundary-value-analysis",
    "аналіз-граничних-значень": "boundary-value-analysis",
    "decision-tables": "decision-table",
    "decision-table-testing": "decision-table",
    "dtt": "decision-table",
    "таблиці-рішень": "decision-table",
    "таблиця-рішень": "decision-table",
    "state-transitions": "state-transition",
    "state-transition-testing": "state-transition",
    "stt": "state-transition",
    "переходи-станів": "state-transition",
    "тестування-переходів-станів": "state-transition",
    "pairwise-testing": "pairwise",
    "pair-wise": "pairwise",
    "all-pairs": "pairwise",
    "попарне-тестування": "pairwise",
    "use-cases": "use-case",
    "use-case-testing": "use-case",
    "scenario-based-testing": "use-case",
    "сценарії-використання": "use-case",
    "варіанти-використання": "use-case",
}

NOT_FOUND = "NOT_FOUND"


def normalize_name(name: str) -> str:
    """Зводить ' Boundary Value_Analysis ', 'BVA', 'граничні значення' до ключа середовища."""
    key = name.strip().lower().replace(" ", "-").replace("_", "-")
    return ALIASES.get(key, key)


def lookup_test_technique(name: str) -> str:
    """Return verified information about one test design technique.

    Use it when the user asks about a specific black-box test design technique
    such as equivalence partitioning (EP), boundary value analysis (BVA),
    decision table testing, state transition testing, pairwise testing or
    use case (scenario-based) testing.

    Args:
        name: identifier of the technique, for example "equivalence-partitioning",
            "boundary-value-analysis", "decision-table", "state-transition",
            "pairwise" or "use-case". Common abbreviations like "EP" or "BVA"
            are accepted.

    Returns:
        "<id>: <description>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    if key not in TECHNIQUES:
        return f"{NOT_FOUND}: no verified information about '{name}'."
    return f"{key}: {TECHNIQUES[key]}"


def list_test_techniques() -> str:
    """Return identifiers of all test design techniques known to the environment."""
    return ", ".join(sorted(TECHNIQUES))
