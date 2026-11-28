# Cloud.ru Foundation Models

- Create a Cloud.ru Foundation Models API key for the intended project, and check its expiration and access to the target model. Send it as a Bearer token for Chat Completions. See the [provider quickstart](https://cloud.ru/docs/foundation-models/ug/topics/quickstart).
- OpenAI SDK base URL: `https://foundation-models.api.cloud.ru/v1`. HTTP chat URL: `https://foundation-models.api.cloud.ru/v1/chat/completions`. Use this documented URL, not a presumed `/openai/v1` prefix.
- Copy the exact model ID from the provider's catalog/example. The November 2026 708B check used `GigaChat/GigaChat-4-708B-A41`; do not copy the AI Studio ID or the build suffix from the response.
- The [public API specification](https://cloud.ru/docs/foundation-models/ug/topics/api-ref__specs) lists models and Chat Completions. A model's presence in the catalog does not guarantee the project's access to generation.

November 26, 2026 observation: on 708B, the OpenAI Chat Completions tool
roundtrip passed using `tools`, structured `tool_calls`, and a tool result.
The same model also completed an Anthropic tool roundtrip at `POST /v1/messages`
with `tool_use` and `tool_result`, using the Cloud.ru Bearer key and
`anthropic-version: 2023-06-01`. That route is not in the public spec; do not
use it by default. When the user specifically needs Messages, recheck the exact
client version, authentication and model, and label the result as observed,
not a support guarantee. The tested `/v1/responses` returned 404; the 37B
generation attempt returned 402 and did not establish feature support.
