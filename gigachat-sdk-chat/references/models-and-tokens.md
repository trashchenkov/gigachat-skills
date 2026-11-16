# Models And Tokens

Use this file for model choice, token counting, retries, and prompt-size decisions.

## Confidence

- `smoke-covered`: covered by a lightweight verification script where practical
- `source-backed`: supported by upstream docs, package metadata, or source
- `inference`: heuristic, not a guaranteed platform rule

## Model selection

Call `get_models()` under the actual account and choose an available generation model.
The older examples use GigaChat-2; GigaChat-3-Ultra is a separate model choice, not an API version.
Do not assume identical context limits, modalities, tools, or concurrency across models/accounts.
Use the selected model's published limits and `tokens_count(...)` near the context boundary.

`get_models()` returns a `Models` response object, not a list. Read its `.data` field:

```python
with GigaChat() as client:
    available = client.get_models().data
    model_ids = [model.id_ for model in available]
    print(model_ids)
```

Select a generation model explicitly; the first returned model is not guaranteed to be a
chat model. Do not iterate the Pydantic response object itself or index it as a list.

## Token counting

```python
from gigachat import GigaChat

with GigaChat(model="GigaChat-2-Max") as client:
    counts = client.tokens_count(["Hello", "World"], model="GigaChat-2-Max")
    print(counts)
```

Status: `source-backed`

## Session caching

You can reuse cached prompt context via `X-Session-ID`.

```python
import gigachat.context
from gigachat import GigaChat

with GigaChat() as client:
    token = gigachat.context.session_id_cvar.set("session-1")
    try:
        response = client.chat("Explain insurance pricing factors.")
    finally:
        gigachat.context.session_id_cvar.reset(token)
```

Useful response field:

- `precached_prompt_tokens`

Status: `source-backed`

## Retries

SDK supports retry settings such as:

- `max_retries`
- `retry_backoff_factor`
- `retry_on_status_codes`

Default rule:

- enable retries for raw SDK usage
- disable SDK retries when a higher-level framework already retries
- retry 429 and 5xx with backoff
- do not retry malformed schemas or bad auth

Status: `source-backed`

## Throughput and batching heuristics

- call `tokens_count(...)` before large prompts or batch prompt generation
- reuse `X-Session-ID` for repeated long prefixes
- account type matters for concurrency

Status: `inference`

## Common exceptions

- `AuthenticationError`
- `RateLimitError`
- `BadRequestError`
- `ForbiddenError`
- `NotFoundError`
- `ServerError`

Status: `source-backed`

Version baseline: 2026-11-16. [SDK 0.2.4](https://pypi.org/project/gigachat/0.2.4/).
