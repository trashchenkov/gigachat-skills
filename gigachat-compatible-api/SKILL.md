---
name: gigachat-compatible-api
description: >-
  Uses GigaChat directly through AI Studio or Cloud.ru Foundation Models with
  their API keys and Chat Completions. Use for direct OpenAI SDK, HTTP, or
  LangChain requests, tool calls, streaming, embeddings, and compatibility checks;
  not for classic GigaChat OAuth setup or an existing gpt2giga proxy.
---

# GigaChat Direct Compatible API

1. Identify the provider from the base URL or key issuer. Read [AI Studio](references/ai-studio.md) or [Cloud.ru](references/cloud-ru.md). Use that provider's own key and exact model ID, not a classic OAuth authorization key. Keep normal TLS verification.
2. For basic chat use `POST /v1/chat/completions` or the OpenAI SDK example below. For LangChain, start with [`langchain_openai.ChatOpenAI`](https://reference.langchain.com/python/langchain-openai/chat_models/base/ChatOpenAI) with the same URL, key and model, keeping it on Chat Completions (`use_responses_api=False` where supported). Verify the wrapper actually sends the expected route and payload for tools or structured output.
3. For tools, validate structured `message.tool_calls`, allowlist tool names and validate arguments, execute locally, then append the assistant tool-call message and a tool message for each call using its exact `tool_call_id`. Verify the final answer uses the result. A textual imitation of a call is not a call. For streaming, assemble `delta.tool_calls` by index before parsing arguments.
4. Treat Responses, Messages, files, multimodal input, embeddings, token balances, strict JSON Schema, and parallel tools as separate capabilities. Do not infer them from a successful chat or change the provider/protocol without asking. A model list or HTTP 200 alone does not prove the required behavior; check the target model, response structure and finish reason.

For AI Studio text embeddings, use the separate [Embeddings section](references/ai-studio.md#text-embeddings). The Studio model list may omit working embedding IDs.

## Shared example

Set `GIGACHAT_DIRECT_BASE_URL`, `GIGACHAT_DIRECT_API_KEY`, and
`GIGACHAT_DIRECT_MODEL` to the matching provider's values locally. Do not print
the key or put it in generated source. The SDK base URL includes `/v1`, not
`/chat/completions`.

```python
import os
from openai import OpenAI

with OpenAI(
    api_key=os.environ["GIGACHAT_DIRECT_API_KEY"],
    base_url=os.environ["GIGACHAT_DIRECT_BASE_URL"],
    timeout=60.0,
    max_retries=0,
) as client:
    response = client.chat.completions.create(
        model=os.environ["GIGACHAT_DIRECT_MODEL"],
        messages=[{"role": "user", "content": "Say hello in one sentence."}],
    )
    print(response.choices[0].message.content)
```

For raw HTTP use the same model/messages JSON and an `Authorization: Bearer`
header on `{base_url}/chat/completions`. In this repository,
`verification/gigachat_direct_http.py` checks text, an end-to-end tool roundtrip,
and text SSE with `--live`. Statuses such as 401/403 (auth or access) and 402
(billing/access) are not a compatibility verdict; a 404 applies to the tested
route/model, not to every route at the provider.
