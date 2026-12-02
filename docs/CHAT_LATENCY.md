# Chat latency change — 2026-12-01

The old chat loop generated a complete non-streamed response with tools, discarded its text when no tools were requested, then generated another answer for streaming. Chat now streams each tool-capable model turn once. All tool deltas are accumulated before execution; an interrupted, erroneous or token-limited stream cannot execute pending calls. Existing permission checks, scope routing, tool limits, idempotency and audit records remain in place.

`OLLAMA_KEEP_ALIVE=30m` is the default for both structured and streamed model requests. This retains host GPU memory longer to reduce reloads between nearby requests; it can be overridden in `.env`. The model and 8192-token context are unchanged.

## Local observations

One direct model-path sample per version, using `qwen3.5:4b`, the application's system instructions and full tool registry, with the prompt `Hello, what can you do?`:

| Path | First visible text | Total | Answer characters |
| --- | ---: | ---: | ---: |
| Before: buffered planner followed by streamed answer | 13.518 s | 20.265 s | 1173 |
| After: one streamed tool-capable response | 1.157 s | 6.870 s | 961 |

These sequential samples are diagnostic observations, not a controlled benchmark or a guaranteed speedup. Cache/model residency and differing generated answers affect timings. Measurements exclude HTTP authentication, PostgreSQL conversation persistence and semantic scope classification. The new system instructions include the final-answer grounding guidance that previously applied only to the second generation.

A live read-only `Calculate Saudization` round trip selected the correct tool in 0.953 s and completed the tool/result/answer path in 5.767 s. An earlier wording (`Calculate our current workforce Saudization using the stored employee records.`) returned no tool call, so model tool-selection reliability remains a limitation. No email or employee mutation was performed by these checks.

## Verification

- 87 backend tests passed against the isolated PostgreSQL test database, including streamed first-token timing/order, single generation, failed/incomplete/truncated stream rejection and pending-tool nonexecution on interruption.
- Backend Ruff and Alembic schema checks passed.
- Frontend lint, 3 tests and production build passed.

PDF extraction and requests requiring several tools or scope classification still need additional model work. Cold requests can still incur model loading time.
