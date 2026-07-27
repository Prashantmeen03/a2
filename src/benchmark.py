from .agent_pipeline_baseline import build_baseline_prompt, load_fixtures
from .agent_pipeline_optimized import build_optimized_prompt
from .token_utils import count_tokens


def main():
    docs, history, tools = load_fixtures()
    query = "I want to return an order I placed 45 days ago. Can I get a cash refund or store credit?"

    print("Running benchmark...")

    # 1. Baseline
    baseline_prompt = build_baseline_prompt(docs, history, tools)
    baseline_tokens = count_tokens(baseline_prompt)

    # 2. Optimized
    prefix, dynamic = build_optimized_prompt(query, docs, history, tools)
    prefix_tokens = count_tokens(prefix)
    dynamic_tokens = count_tokens(dynamic)

    optimized_first_call = prefix_tokens + dynamic_tokens
    optimized_cached_call = dynamic_tokens

    reduction_first = ((baseline_tokens - optimized_first_call) / baseline_tokens) * 100
    reduction_cached = (
        (baseline_tokens - optimized_cached_call) / baseline_tokens
    ) * 100

    print("\n" + "=" * 50)
    print(" TOKEN OPTIMIZATION BENCHMARK RESULTS")
    print("=" * 50)
    print(f"{'Metric':<30} | {'Tokens':<15}")
    print("-" * 50)
    print(f"{'Baseline':<30} | {baseline_tokens:,}")
    print(
        f"{'Optimized (first call)':<30} | {optimized_first_call:,} ({reduction_first:.1f}% reduction)"
    )
    print(
        f"{'Optimized (cached repeat call)':<30} | {optimized_cached_call:,} ({reduction_cached:.1f}% reduction)"
    )
    print("=" * 50)


if __name__ == "__main__":
    main()
