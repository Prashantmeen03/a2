# Debugging Triaging Process

This document describes the structured triage process for debugging the broken agent pipeline.

## Step 0: Make it observable first
If there's no trace ID threading through every step, no per-step logging of input/output size and latency, and no raw (unparsed) LLM response being logged, I add that before touching anything else. You can't debug what you can't see, and "silently wrong data" specifically is invisible after the fact unless the raw output was kept.

## Step 1: Triage by symptom, don't assume one bug
Timeout, malformed output, and silently-wrong-data are three different failure classes with usually three different causes. I bucket recent failures by symptom before writing any fix.

## Step 2: Isolate timeouts
Check if it's one specific step (p50 vs p99 latency), an unbounded retry loop, a slow downstream tool call, or correlated with large context size.

## Step 3: Isolate malformed output
Almost always: the code assumed strict JSON and didn't get it. Pull the raw model output for failures specifically — usually reveals extra prose around the JSON, truncation (check `stop_reason`), or a schema mismatch.

## Step 4: Isolate silently-wrong-data (the dangerous one)
This is highest priority because it never throws. I look for shared mutable state across concurrent requests, mis-keyed caches serving another request's data, or a swallowed exception silently falling back to an empty/default value.

## Step 5: Reproduce the suspect step in isolation
Run the step outside the full pipeline, against the exact failing input.

## Step 6: Fix, add a regression test, and a guardrail
Not just a patch — e.g., an assertion layer between steps so "silently wrong" throws loudly next time.
