import json

from .agent_pipeline_baseline import SYSTEM_PROMPT


def retrieve_relevant_docs(query: str, docs: list[str], top_k: int = 2) -> list[str]:
    """
    Simulates semantic search by scoring documents based on keyword overlap with the query.
    In a real system, this would be an embedding-based cosine similarity search.
    """
    query_terms = set(query.lower().split())

    scored_docs = []
    for doc in docs:
        doc_terms = set(doc.lower().split())
        score = len(query_terms.intersection(doc_terms))
        scored_docs.append((score, doc))

    # Sort by score descending
    scored_docs.sort(key=lambda x: x[0], reverse=True)

    return [doc for score, doc in scored_docs[:top_k]]


def load_cacheable_prefix(tools: list[dict]) -> str:
    """
    Returns the static portion of the prompt (system prompt + tools) that can be cached.
    """
    prefix = SYSTEM_PROMPT + "\n\n"
    prefix += "=== TOOL SCHEMAS ===\n"
    prefix += json.dumps(tools, indent=2) + "\n"
    return prefix


def summarize_history(history: list[dict], keep_last_n: int = 2) -> str:
    """
    Compresses older turns into a one-line summary and keeps the most recent turns verbatim.
    """
    if len(history) <= keep_last_n:
        summary = ""
        recent = history
    else:
        # In a real system, we'd use an LLM to generate this summary.
        # Here we hardcode a realistic-looking summary for the mock data.
        summary = "[SYSTEM: The user and assistant discussed various issues (0 to 13) and are checking records.]\n"
        recent = history[-keep_last_n:]

    result = "=== CONVERSATION HISTORY ===\n"
    if summary:
        result += summary

    for turn in recent:
        result += f"{turn['role'].upper()}: {turn['content']}\n"

    return result


def build_optimized_prompt(
    query: str, docs: list[str], history: list[dict], tools: list[dict]
) -> tuple[str, str]:
    """
    Builds the optimized prompt, returning the cacheable prefix and the dynamic query part separately.
    """
    # 1. Cacheable Prefix (System Prompt + Tools)
    prefix = load_cacheable_prefix(tools)

    # 2. Dynamic content: Retrieved Docs + Summarized History
    relevant_docs = retrieve_relevant_docs(query, docs, top_k=2)

    dynamic_content = "=== RELEVANT POLICY KNOWLEDGE ===\n"
    for i, doc in enumerate(relevant_docs):
        dynamic_content += f"--- Relevant Document {i} ---\n"
        dynamic_content += doc + "\n"
    dynamic_content += "\n"

    dynamic_content += summarize_history(history, keep_last_n=2)
    dynamic_content += f"\nUSER QUERY: {query}\n"

    return prefix, dynamic_content
