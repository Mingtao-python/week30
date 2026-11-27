# Week 30 engineering report

## What I built

I made a small tool hub with 13 approved mock tools and one deliberately blocked entry. It has a registry lifecycle, a top-three keyword search, schema checks, role checks, confirmation for high-risk calls and a structured audit record. Product A is a local web demo. Product B uses the same core for a fictional school support team.

## Architecture

    School user → candidate search → user selects tool → schema validation
                → approved-state and role policy → confirmation for high-risk calls
                → local handler with timeout → result and audit record

Discovery, authorization and execution each have their own check. A description helps locate a tool; it cannot give access or change program behavior.

## Benchmark

Product B has 20 fixed requests with known expected tools. client_demo.py writes the detailed results to Product B/benchmark.json. The report separates top-1 accuracy and recall@3. It counts words in descriptions as a rough context-cost proxy, not an exact tokenizer measurement.

The scorer is intentionally simple. On the eight-tool client pilot, the plain Jaccard baseline scored 70% top-1; the refined ranker scored 100% top-1 and recall@3 on the same 20 authored queries. The estimated description-word count fell from 1,560 to 450 (71.2%). Product A's separate 13-tool run scored 95% top-1 and 95% recall@3, with an 81.9% reduction in description words. These hand-written cases show how this scorer behaves on these examples; they do not establish live model accuracy or replace held-out school queries.

## Safety and errors

The gateway validates arguments before a handler can run. Only registered local functions run; an input is never treated as Python, a shell command, URL or file path. The gateway checks actor role at call time. High-risk mock actions need short-lived approval bound to the actor, operation and exact arguments. The user can decline it, and it cannot be reused. A timeout is not retried because a remote operation may have completed even if its reply was late.

Audit rows have a request ID, tool/version, role, decision, error category and argument hash. They do not contain raw arguments. Product A writes the log beside the app for this demo.

## Tests

The suite covers registry rules; blocked and unknown tools; discovery matches, misses and role filtering; valid and invalid arguments; authorization; confirmation, cancellation and one-time binding; audit records; timeout behavior; and the 20-query benchmark. Run it from this folder with python -m unittest discover -s tests -v.

## MCP comparison

The core is not an MCP implementation. Implementation 5/MCP_COMPARISON.md maps local concepts to the current 2026-07-28 specification. Local search is not server/discover, the catalog is not tools/list, and a Python call is not JSON-RPC tools/call. An MCP adapter would be a separate integration.

Implementation 5/registry_observation.md records a public Registry observation and separates listing metadata from verified server behavior. I did not install or call that server.

## Limits

This is a local teaching prototype. It has no real sign-in, durable database, school integration, credential store, rate limiter or production approval workflow. The demo lets a browser choose its role, so policy checks do not establish identity. Mock actions change no external system. A Python thread cannot be forcibly stopped after it begins running. Do not treat this code as a deployable school service.

