# GigaPlatform AI Studio

- Issue a key in [AI Studio](https://aistudio.giga.chat/api-keys); use it directly as Bearer auth. This is not the classic GigaChat OAuth flow.
- OpenAI SDK base URL: `https://api.aistudio.giga.chat/v1`. HTTP chat URL: `https://api.aistudio.giga.chat/v1/chat/completions`.
- Use the model ID from the selected model's UI/example or model list for your key. Examples from November 2026: `GigaChat-4-708B-A41B`, `GigaChat-4-37B-A4B`. A build suffix returned in a response is not necessarily part of the request ID.
- [Provider API documentation](https://aistudio.giga.chat/docs/api) and [provider release announcement](https://t.me/s/gigadev_channel). Use the available API documentation and current model listing for a new capability check.

November 26, 2026 observation on 708B: Chat Completions returned structured tool
calls, including SSE tool deltas. Direct probes of `/v1/responses` and
`/v1/messages` returned 404. This is evidence for those tested routes, not a
provider-wide guarantee. For files and quota/balance checks, verify
the particular endpoint and account; do not reuse classic GigaChat methods by analogy.

## Text embeddings

Use the same AI Studio Bearer key with `POST https://api.aistudio.giga.chat/v1/embeddings`.
Send `{"model": "<embedding ID>", "input": ["text 1", "text 2"]}`; read the
vectors from `data[].embedding`. On November 28, 2026, `GET /v1/models` listed
only chat models for the tested key, but the following exact IDs worked:

| Request ID | Default vector dimension |
|---|---:|
| `Embeddings` | 1024 |
| `GigaEmbeddings-3B-2025-09` | 2048 |
| `EmbeddingsGigaR` | 2560 |

Each returned two distinct numeric vectors for two inputs. `Embeddings-2`
returned `403 model_forbidden` with that key; access can vary. These results
do not establish retrieval quality or support for a custom `dimensions` value.

```python
import os
from openai import OpenAI

with OpenAI(
    base_url="https://api.aistudio.giga.chat/v1",
    api_key=os.environ["GIGACHAT_AISTUDIO_API_KEY"],
    timeout=30.0,
    max_retries=0,
) as client:
    result = client.embeddings.create(
        model="GigaEmbeddings-3B-2025-09",
        input=["Короткое предложение", "A second sentence"],
        encoding_format="float",
    )
    print([len(item.embedding) for item in result.data])
```

Configure the vector index for the selected embedding model; re-embed the
corpus when changing that model rather than mixing vectors from different models.
