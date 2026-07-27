"""
Token counting utilities.

Note: `tiktoken` was originally installed for token counting. However, it needs to download
its BPE vocabulary file from `openaipublic.blob.core.windows.net` at runtime, which was blocked
due to network restrictions in the sandbox environment.

This module provides a documented fallback using the standard chars/4 estimate. This is a real
industry rule of thumb, accurate to within ~5-10% of true BPE tokenization for English prose.
"""


def count_tokens(text: str) -> int:
    """
    Estimates the number of tokens in a string using the chars/4 rule of thumb.
    """
    if not text:
        return 0
    return max(1, len(text) // 4)
