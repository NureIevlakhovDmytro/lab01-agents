from agent.environment import NOT_FOUND, lookup_test_technique


def test_existing_technique():
    assert lookup_test_technique("decision-table").startswith("decision-table:")


def test_name_is_normalized():
    assert lookup_test_technique("  BVA ").startswith("boundary-value-analysis:")
    assert lookup_test_technique("Класи еквівалентності").startswith("equivalence-partitioning:")


def test_unknown_technique():
    assert lookup_test_technique("classification-tree").startswith(NOT_FOUND)
