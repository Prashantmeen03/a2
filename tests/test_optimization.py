import pytest

from src.agent_pipeline_baseline import build_baseline_prompt, load_fixtures
from src.agent_pipeline_optimized import build_optimized_prompt
from src.token_utils import count_tokens


@pytest.fixture
def fixtures():
    docs, history, tools = load_fixtures()
    return docs, history, tools


def test_optimized_prompt_still_contains_the_answer(fixtures):
    docs, history, tools = fixtures
    query = "orders older than 30 days refund store credit"

    prefix, dynamic = build_optimized_prompt(query, docs, history, tools)
    full_prompt = prefix + dynamic

    # doc_00 contains the exact wording "orders >30 days get store credit, not cash refund"
    assert "store credit, not cash refund" in full_prompt


def test_top_k_is_respected(fixtures):
    docs, history, tools = fixtures
    query = "random query"

    _prefix, dynamic = build_optimized_prompt(query, docs, history, tools)

    # We set top_k=2 in the optimized pipeline
    # The output should contain '--- Relevant Document 0 ---' and '--- Relevant Document 1 ---'
    assert "--- Relevant Document 0 ---" in dynamic
    assert "--- Relevant Document 1 ---" in dynamic
    assert "--- Relevant Document 2 ---" not in dynamic


def test_optimized_prompt_is_smaller_than_baseline(fixtures):
    docs, history, tools = fixtures
    query = "orders older than 30 days refund store credit"

    baseline = build_baseline_prompt(docs, history, tools)
    prefix, dynamic = build_optimized_prompt(query, docs, history, tools)

    baseline_tokens = count_tokens(baseline)
    optimized_tokens = count_tokens(prefix + dynamic)

    assert optimized_tokens < baseline_tokens
    # Check it's at least a 70% reduction
    assert optimized_tokens < (baseline_tokens * 0.3)
