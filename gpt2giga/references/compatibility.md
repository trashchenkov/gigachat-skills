# Compatibility

Use this file when preserving an OpenAI-style or Anthropic-style client matters more than native GigaChat control.

## Default rule

Treat `gpt2giga` as a compatibility layer, not as a byte-for-byte replacement for OpenAI or Anthropic behavior.

Status: `source-backed`

## Versions and conversation storage

Baseline: 2026-11-16, stable `gpt2giga==0.3.2`; preview `0.3.3a1` adds gateway storage.
With GigaChat v2, `store=True` plus `previous_response_id` continues a conversation.
In native mode a Response ID identifies a mutable GigaChat thread, can repeat, and does not
select an immutable earlier conversation state. An old ID continues the already-extended thread.

For branches, preview `0.3.3a1` supports `GPT2GIGA_RESPONSES_STORAGE_MODE=gateway`.
The proxy stores an immutable context snapshot for each unique `resp_g2g_...` ID.
If an initial answer R1 says the destination is Kazan, create train and flight requests
with `previous_response_id=R1`; the flight branch does not include the train discussion.
The application creates the branches by choosing the parent ID.

Do not configure gateway storage on stable `0.3.2`: that setting is absent there.
For stable `0.3.2`, v1 requests with `store=True` are rejected with HTTP 400.
For the older `0.3.0` examples, pass the entire conversation explicitly; do not infer history
support from an accepted field alone.

The gateway mode supports a defined subset of Responses items, not the entire OpenAI protocol.
Use the installed release's compatibility documentation before enabling multimodal or hosted tools.

## Stable API families

Current stable documentation describes support for:

- OpenAI-compatible `GET /models`
- OpenAI-compatible `POST /chat/completions`
- OpenAI-compatible `POST /responses`
- OpenAI-compatible `POST /embeddings`
- Anthropic-compatible `POST /messages`
- Anthropic-compatible `POST /messages/count_tokens`
- LiteLLM-compatible `GET /model/info`
- system endpoints such as `/health` and `/ping`

Status: `source-backed`

## Disabled or out-of-scope APIs

Stable docs describe Files and Batches routes as disabled until the required GigaChat SDK/backend support is available end-to-end.

Not a project goal:

- full OpenAI parity for audio, image generation/editing, fine-tuning, assistants, threads, runs, vector stores, uploads, moderations, or realtime
- full Anthropic parity for Files beta, Skills beta, Agents beta, Sessions, Environments, or Admin API

Status: `source-backed caution`

## Important mapping behavior

- client payloads are transformed into normalized internal messages and then into GigaChat requests
- tool/function schemas are mapped into GigaChat-compatible structures
- structured output is supported where it can be mapped safely
- reasoning flags and unsupported optional parameters may be accepted, mapped, or safely ignored depending on route/support
- transport headers, client API keys, cookies, and unsafe metadata are filtered before upstream calls

Status: `source-backed`

## Model handling

When model pass-through is enabled or defaulted by the deployed config, client model names can affect GigaChat model selection. Otherwise, proxy configuration decides the upstream model. Always check the proxy configuration before assuming the client-side `model` field wins.

Status: `source-backed`

## Typical OpenAI client example

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8090/v1", api_key="<GPT2GIGA_API_KEY>")

response = client.chat.completions.create(
    model="GigaChat-2-Max",
    messages=[{"role": "user", "content": "Привет"}],
)
print(response.choices[0].message.content)
```

Status: `source-backed`

## Typical Anthropic client example

```python
from anthropic import Anthropic

client = Anthropic(base_url="http://localhost:8090", api_key="<GPT2GIGA_API_KEY>")

response = client.messages.create(
    model="GigaChat-2-Max",
    max_tokens=256,
    messages=[{"role": "user", "content": "Привет"}],
)
print(response.content[0].text)
```

Status: `source-backed`

## Usage and caching

Stable `0.3.2` passes Anthropic `cache_read_input_tokens` separately from uncached
`input_tokens`. Their sum is the full input size for that response. Do not assume a cached
prefix has a fixed size, or infer the complete input size from uncached tokens alone.

## Sources

- [Stable package 0.3.2](https://pypi.org/project/gpt2giga/0.3.2/)
- [Preview package 0.3.3a1](https://pypi.org/project/gpt2giga/0.3.3a1/)
- [Response storage](https://ai-forever.github.io/gpt2giga/response-storage/)
- [Compatibility](https://ai-forever.github.io/gpt2giga/api-compatibility/)

Online docs may track code newer than PyPI. Package version and route must accompany a claim.

## Practical rules

- use `gpt2giga` only when preserving client compatibility is a real requirement
- explain mapping gaps instead of hiding them
- do not route native GigaChat apps through the proxy by default
- do not use `gpt2giga` for Deep Agents harness profiles; use `deepagents-gigachat`

Status: `source-backed`
