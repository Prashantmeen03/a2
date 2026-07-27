# Agent Token Optimization & CI/CD Project

This project demonstrates a realistic token optimization process for an LLM agent, debugging methodologies, and a basic CI/CD pipeline.

## Token Counting

Originally, `tiktoken` was installed for exact token counting. However, it requires downloading its BPE vocabulary file from `openaipublic.blob.core.windows.net` at runtime. Because this domain was not in the allowed network list for my sandbox environment, it failed to initialize.

**Fallback Solution:**
Instead of hiding this limitation, I implemented a documented fallback in `src/token_utils.py` using the standard `chars/4` estimate. This is an industry rule of thumb that is typically accurate to within ~5-10% of true BPE tokenization for English prose.

## Secrets Handling

The GitHub Actions workflow includes a deploy step to a staging environment. Security best practices for handling secrets are applied here:

- Secrets are stored as **GitHub Environment secrets** scoped specifically to the `staging` environment, not at the repository level.
- They are injected as environment variables directly at the step level. They are never written to disk, nor are they passed as CLI arguments where they could be logged.
- Nothing sensitive is committed to the repository.
- *Future Recommendation*: OIDC federation is the better long-term answer compared to static keys.
- Tokens used in staging should be strictly scoped so they have zero access to production infrastructure.

## Incident Rollback Plan

If a bad deployment occurs (e.g., silently wrong data or widespread timeouts):

1. **Revert First, Debug Later:** Use `git revert <merge_commit>` on the main branch. This is much safer than `git reset` on a shared branch, or redeploy the last known-good build.
2. **Manual Redeploy:** I added a `workflow_dispatch` trigger to the workflow specifically so a manual redeploy doesn't require waiting on a new push. You can manually run the pipeline with the reverted code.
3. **Confirm Fix:** Ensure the smoke checks pass and the staging environment is stable.
4. **Communicate:** Notify stakeholders that the rollback is complete and status is restored.
5. **Root-Cause Analysis:** After stability is restored, investigate *why* the bug occurred using the methods outlined in `DEBUGGING.md`.
