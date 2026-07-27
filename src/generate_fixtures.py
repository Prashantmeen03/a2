import json
import os
import shutil

# Number of tokens to pad policy docs to (approx 3k chars ~ 750 tokens each for 20 docs = 15k tokens)
# Wait, user said baseline was 98k tokens.
# System prompt: say 1k tokens.
# 8 tool schemas: 3 few-shot examples + verbose docstrings ~ maybe 1k tokens each (8k tokens).
# 30-turn conversation history: each turn has maybe 200 tokens (6k tokens).
# 20 policy docs: the rest. 98k - 1k - 8k - 6k = 83k tokens.
# 83k / 20 = 4150 tokens per doc on average.
# 4150 tokens = 16,600 characters per doc padding.

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "..", "fixtures")


def generate_policy_docs():
    docs_dir = os.path.join(FIXTURES_DIR, "docs")
    os.makedirs(docs_dir, exist_ok=True)

    # 16,600 chars is roughly 4150 tokens using chars/4
    # Let's generate a bit more to be safe, say 20000 chars padding ~ 5000 tokens
    # 20 docs * 5000 = 100,000 tokens. This will put us right in the ~98K-100K range.
    padding_block = (
        "This is a standard policy clause that applies to all customer service interactions. Please ensure compliance with standard operating procedures when advising the customer. "
        * 110
    )

    for i in range(20):
        content = f"# Policy Document {i:02d}\n\n"

        if i == 0:
            content += "CRITICAL POLICY UPDATE: orders >30 days get store credit, not cash refund.\n\n"
        else:
            content += f"Standard operating procedure {i:02d}.\n\n"

        content += padding_block

        with open(
            os.path.join(docs_dir, f"doc_{i:02d}.txt"), "w", encoding="utf-8"
        ) as f:
            f.write(content)


def generate_conversation_history():
    history = []
    # 30 turns (15 user, 15 assistant)
    for i in range(15):
        history.append(
            {
                "role": "user",
                "content": f"Can you help me with issue number {i} regarding my previous order? It has been quite some time and I need assistance.",
            }
        )
        history.append(
            {
                "role": "assistant",
                "content": f"I understand you are having issue {i}. Let me check our records and policy documents to find the best resolution for you. Please hold on for a moment.",
            }
        )

    # The last turn should be relevant to doc_00
    history[-2] = {
        "role": "user",
        "content": "I want to return an order I placed 45 days ago. Can I get a cash refund?",
    }
    history[-1] = {
        "role": "assistant",
        "content": "Let me check our refund policy for orders older than 30 days.",
    }

    with open(
        os.path.join(FIXTURES_DIR, "conversation.json"), "w", encoding="utf-8"
    ) as f:
        json.dump(history, f, indent=2)


def generate_tools():
    tools = []
    for i in range(8):
        tool = {
            "name": f"customer_service_tool_{i}",
            "description": f"This tool performs action {i} for the customer. "
            * 20,  # Verbose docstring
            "parameters": {
                "type": "object",
                "properties": {
                    "param1": {"type": "string", "description": "A required parameter"},
                    "param2": {
                        "type": "integer",
                        "description": "An optional parameter",
                    },
                },
                "required": ["param1"],
            },
            "examples": [
                {"input": {"param1": f"test{i}a", "param2": 1}, "output": "success"},
                {"input": {"param1": f"test{i}b", "param2": 2}, "output": "success"},
                {"input": {"param1": f"test{i}c"}, "output": "error"},
            ],
        }
        tools.append(tool)

    with open(os.path.join(FIXTURES_DIR, "tools.json"), "w", encoding="utf-8") as f:
        json.dump(tools, f, indent=2)


def main():
    if os.path.exists(FIXTURES_DIR):
        shutil.rmtree(FIXTURES_DIR)
    os.makedirs(FIXTURES_DIR)

    generate_policy_docs()
    generate_conversation_history()
    generate_tools()
    print(f"Fixtures generated successfully in {os.path.abspath(FIXTURES_DIR)}")


if __name__ == "__main__":
    main()
