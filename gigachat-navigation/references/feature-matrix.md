# Feature matrix: capability and evidence are separate

Version baseline: 2026-11-16. Stable SDK `0.2.4`, adapter `0.5.1`, proxy `0.3.2`,
profile `0.0.4`. Preview adapter `0.5.3a1` + SDK `0.3.0a1`; preview proxy `0.3.3a1`.
June live results remain historical evidence for their recorded versions.

## Evidence labels

- `smoke-covered`: the named script checks the exact outcome described in the last column.
  It does not imply the script ran successfully on every current model/version.
- `source-backed`: a dated, version-specific upstream source supports the claim.
- `caution`: an integration risk or conservative recommendation, not proof of a platform prohibition.
- `inference`: a recommendation inferred from evidence rather than a protocol guarantee.
- `observed`: a dated live result for the tested host, route and model; not a provider contract.
- `blocked`: no meaningful compatibility result because access or billing prevented the request.

| Feature | Integration path | Actual bundled check | Evidence boundary |
|---|---|---|---|
| Native v1 text | SDK | `verification/gigachat_chat.py` | nonempty text, not answer quality |
| Native v1 streaming | SDK | `verification/gigachat_stream.py` | nonempty deltas |
| Native v2 text/tools | SDK 0.2.4 | source-backed; `verification/agent_tasks.json` supplies end-to-end agent tasks | separate from the legacy v1 scripts |
| LangChain chat and streaming | adapter | `verification/langchain_chat.py`, `verification/langchain_stream.py` | nonempty text/deltas |
| Embeddings | SDK, adapter, proxy | `verification/gigachat_embeddings.py`, `verification/langchain_embeddings.py`, `verification/gpt2giga_embeddings_http.py` | vectors returned; not retrieval quality |
| Tool selection | SDK, adapter, proxy | `verification/gigachat_functions.py`, `verification/langchain_tools.py`, `verification/gpt2giga_tools_http.py` | native v1 script completes two requests and checks the local value; adapter/proxy scripts check selection only |
| Proxy chat | GPT2GIGA | `verification/gpt2giga_openai_http.py`, `verification/gpt2giga_anthropic_http.py` | non-streaming responses; these scripts do not prove SSE |
| Structured output | adapter | `verification/langchain_structured_output.py` | default extraction method and Pydantic result, not necessarily native JSON Schema |
| File upload | SDK; adapter uses underlying SDK | `verification/gigachat_files.py` and file-context scripts | nonempty file ID only |
| File understanding or image comparison | model plus attached files | existing `*_file_context_single.py` / `*_compare_images.py` do not test semantics | upload prerequisites only; semantic task needs a real generation request and fact assertions |
| Mixed modalities | model/API-specific | existing mixed-context scripts only upload fixtures | do not infer success or unreliability of generation from these uploads |
| Responses history/branches | GPT2GIGA | no legacy script covers it; independent agent tasks exercise the modes | native continuation and preview gateway snapshots differ |
| Deep Agents profile | deepagents-gigachat 0.0.4 | source-backed; independent agent task exercises workspace output | profile discovery, filesystem mode, and task success are separate claims |

## Direct hosted APIs

These are separate API surfaces. Model IDs, credentials, and supported methods
are not interchangeable. Provider-specific sources and observations are in
`gigachat-compatible-api/references/`.

| Capability | AI Studio | Cloud.ru Foundation Models |
|---|---|---|
| Chat Completions text, tool roundtrip, text SSE | `smoke-covered` by `verification/gigachat_direct_http.py`; exact model matters | `source-backed` for the chat route; `smoke-covered` for the same checks using the Cloud.ru key and model ID |
| Text embeddings | `observed` on 2026-11-28: `Embeddings` (1024), `GigaEmbeddings-3B-2025-09` (2048), and `EmbeddingsGigaR` (2560), although the tested model list contained only chat entries | Not checked in the AI Studio embeddings run |
| Anthropic Messages | `observed` 404 at `/v1/messages` on 2026-11-26 | `observed` named tool roundtrip on 708B on 2026-11-26; not in the public spec |
| OpenAI Responses | `observed` 404 at `/v1/responses` on 2026-11-26 | `observed` 404 at `/v1/responses` on 2026-11-26 |
| GigaChat 4 37B direct compatibility | Verify the requested method on the 37B model | `blocked`: generation returned 402 on the tested account on 2026-11-26; feature support was not determined |

## Routing rules

Choose the provider and protocol first: native SDK or adapter for classic GigaChat;
standard HTTP/OpenAI client for direct AI Studio or Cloud.ru Chat Completions;
proxy for required translation; profile for Deep Agents harness behavior. A historical smoke result is not a reason
to choose a less suitable integration layer. The application/agent runtime executes custom
tools in every path; the SDK does not execute arbitrary Python functions automatically.

## Sources

- [SDK 0.2.4](https://pypi.org/project/gigachat/0.2.4/)
- [Stable adapter](https://pypi.org/project/langchain-gigachat/0.5.1/) and [preview](https://pypi.org/project/langchain-gigachat/0.5.3a1/)
- [Stable proxy](https://pypi.org/project/gpt2giga/0.3.2/) and [preview](https://pypi.org/project/gpt2giga/0.3.3a1/)
- [Profile 0.0.4](https://pypi.org/project/deepagents-gigachat/0.0.4/)
