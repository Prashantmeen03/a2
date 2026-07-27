import glob
import json
import os

from .token_utils import count_tokens

SYSTEM_PROMPT = """
You are a helpful customer support agent for our e-commerce platform.
You must adhere to the policies provided in your knowledge base.
Always remain polite and concise.
"""


def load_fixtures():
    fixtures_dir = os.path.join(os.path.dirname(__file__), "..", "fixtures")

    # Load docs
    docs = []
    doc_paths = sorted(glob.glob(os.path.join(fixtures_dir, "docs", "*.txt")))
    for path in doc_paths:
        with open(path, "r", encoding="utf-8") as f:
            docs.append(f.read())

    # Load history
    with open(
        os.path.join(fixtures_dir, "conversation.json"), "r", encoding="utf-8"
    ) as f:
        history = json.load(f)

    # Load tools
    with open(os.path.join(fixtures_dir, "tools.json"), "r", encoding="utf-8") as f:
        tools = json.load(f)

    return docs, history, tools


def build_baseline_prompt(docs, history, tools):
    """
    Simulates a bloated prompt by concatenating everything verbatim.
    """
    prompt = SYSTEM_PROMPT + "\n\n"

    prompt += "=== TOOL SCHEMAS ===\n"
    prompt += json.dumps(tools, indent=2) + "\n\n"

    prompt += "=== POLICY KNOWLEDGE BASE ===\n"
    for i, doc in enumerate(docs):
        prompt += f"--- Document {i} ---\n"
        prompt += doc + "\n"
    prompt += "\n"

    prompt += "=== CONVERSATION HISTORY ===\n"
    for turn in history:
        prompt += f"{turn['role'].upper()}: {turn['content']}\n"

    return prompt


def main():
    docs, history, tools = load_fixtures()
    prompt = build_baseline_prompt(docs, history, tools)
    tokens = count_tokens(prompt)
    print(f"Baseline tokens: {tokens}")


if __name__ == "__main__":
    main()
